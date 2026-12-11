# Copyright 2026 CareOps contributors. SPDX-License-Identifier: Apache-2.0
"""Capture the public ARCR page into a private, reviewable refresh bundle.

The command performs one bounded public GET and local comparisons only. It
does not contact SharePoint, send messages or apply any proposed change.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timedelta, timezone
from hashlib import sha256
import hmac
import http.client
import json
import os
from pathlib import Path
import re
import stat
import sys
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener
from urllib.error import URLError

sys.path.insert(0, str(Path(__file__).resolve().parent))
import registry_arcr_capture as capture
import registry_arcr_preview as preview
import registry_arcr_proposal as proposal

MAX_TARGET_AGE = timedelta(hours=24)
MAX_TARGET_BYTES = 25 * 1024 * 1024


def _same_source(url):
    expected, actual = urlsplit(preview.SOURCE_URL), urlsplit(url)
    return (actual.scheme == 'https' and actual.netloc.lower() == expected.netloc.lower()
            and actual.path.rstrip('/') == expected.path.rstrip('/')
            and not actual.query and not actual.fragment and not actual.username and not actual.password)


class _SourceRedirect(HTTPRedirectHandler):
    def redirect_request(self, request, fp, code, message, headers, new_url):
        if not _same_source(new_url):
            raise ValueError('ARCR redirect leaves the selected source')
        return super().redirect_request(request, fp, code, message, headers, new_url)


def fetch_arcr(*, opener=None):
    """Fetch the selected source with bounded size and strict response checks."""
    opener = opener or build_opener(_SourceRedirect())
    request = Request(preview.SOURCE_URL, headers={
        'Accept': 'text/html', 'Accept-Encoding': 'identity',
        'User-Agent': 'CareOps-ClinicalRegistry-Staging/1.0',
    }, method='GET')
    with opener.open(request, timeout=30) as response:
        if response.status != 200 or not _same_source(response.geturl()):
            raise ValueError('Unexpected ARCR response or final URL')
        if response.headers.get_content_type().lower() != 'text/html':
            raise ValueError('ARCR response is not HTML')
        if response.headers.get('Content-Encoding', 'identity').lower() != 'identity':
            raise ValueError('Encoded ARCR responses are not accepted')
        declared = response.headers.get('Content-Length')
        if declared is not None:
            if not re.fullmatch(r'\d+', declared) or int(declared) > capture.MAX_HTML_BYTES:
                raise ValueError('Invalid or oversized ARCR response length')
            declared = int(declared)
        chunks, size = [], 0
        while True:
            chunk = response.read(min(65536, capture.MAX_HTML_BYTES + 1 - size))
            if not chunk:
                break
            size += len(chunk)
            if size > capture.MAX_HTML_BYTES:
                raise ValueError('ARCR response exceeds the size limit')
            chunks.append(chunk)
        if not size or (declared is not None and size != declared):
            raise ValueError('ARCR response is empty or incomplete')
        return b''.join(chunks)


def _timestamp(value):
    if not isinstance(value, datetime) or value.utcoffset() is None:
        raise ValueError('A timezone-aware clock is required')
    return value.astimezone(timezone.utc)


def _json_bytes(value):
    return (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode('utf-8')


def _write_new(path, data):
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, 'O_NOFOLLOW', 0), 0o600)
    with os.fdopen(fd, 'wb') as stream:
        stream.write(data)
        stream.flush()
        os.fsync(stream.fileno())


def _read_regular(path, limit):
    try:
        fd = os.open(path, os.O_RDONLY | getattr(os, 'O_NOFOLLOW', 0))
    except OSError as exc:
        raise ValueError('A staged artifact is missing or is a link') from exc
    with os.fdopen(fd, 'rb') as stream:
        info = os.fstat(stream.fileno())
        if not stat.S_ISREG(info.st_mode) or info.st_size > limit or info.st_mode & 0o077:
            raise ValueError('A staged artifact is oversized, non-regular or not private')
        data = stream.read(limit + 1)
    if len(data) > limit:
        raise ValueError('A staged artifact exceeds its size limit')
    return data


def target_from_receipt(target_bytes, receipt_bytes, receipt_sha256):
    """Resolve a snapshot hash, observation time and count from a pinned receipt."""
    if (not isinstance(receipt_bytes, bytes) or not isinstance(receipt_sha256, str)
            or not re.fullmatch(r'[0-9a-f]{64}', receipt_sha256)
            or not hmac.compare_digest(sha256(receipt_bytes).hexdigest(), receipt_sha256)):
        raise ValueError('Normalization receipt does not match its independent pin')
    receipt = preview._json(receipt_bytes)
    if (not isinstance(receipt, dict) or receipt.get('schemaVersion') != 1
            or receipt.get('status') != 'normalized' or receipt.get('nativeWrite') is not False
            or type(receipt.get('itemCount')) is not int or receipt['itemCount'] <= 0
            or not isinstance(receipt.get('listId'), str)
            or not re.fullmatch(r'[a-f0-9]{8}(?:-[a-f0-9]{4}){3}-[a-f0-9]{12}', receipt['listId'])
            or not isinstance(receipt.get('listTitle'), str) or not receipt['listTitle']
            or not isinstance(receipt.get('inspectionSha256'), str)
            or not re.fullmatch(r'[0-9a-f]{64}', receipt['inspectionSha256'])):
        raise ValueError('Invalid normalization receipt')
    target_hash = receipt.get('targetSha256')
    if (not isinstance(target_hash, str) or not re.fullmatch(r'[0-9a-f]{64}', target_hash)
            or not hmac.compare_digest(sha256(target_bytes).hexdigest(), target_hash)):
        raise ValueError('Target differs from its normalization receipt')
    rows = preview._target_rows(preview._json(target_bytes))
    if len(rows) != receipt['itemCount']:
        raise ValueError('Target count differs from its normalization receipt')
    preview._time(receipt.get('observedAtUtc'))
    return target_hash, receipt['observedAtUtc'], receipt['itemCount']


def prepare(target_bytes, target_sha256, target_observed_at, output_dir, *, expected_count, fetch=fetch_arcr,
            clock=lambda: datetime.now(timezone.utc)):
    """Build one hash-bound staging bundle after validating a recent target."""
    if (not isinstance(target_bytes, bytes) or not target_bytes or len(target_bytes) > MAX_TARGET_BYTES
            or not isinstance(target_sha256, str) or not re.fullmatch(r'[0-9a-f]{64}', target_sha256)
            or not hmac.compare_digest(sha256(target_bytes).hexdigest(), target_sha256)):
        raise ValueError('Target snapshot or independent hash is invalid')
    target = preview._json(target_bytes)
    rows = preview._target_rows(target)
    if type(expected_count) is not int or expected_count <= 0 or len(rows) != expected_count:
        raise ValueError('Target snapshot count differs from the native List count')
    observed = preview._time(target_observed_at).astimezone(timezone.utc)
    before = _timestamp(clock())
    if observed > before or before - observed > MAX_TARGET_AGE:
        raise ValueError('Target snapshot is future-dated or older than 24 hours')
    destination = preview._private_output(output_dir)
    if destination.exists() or destination.is_symlink():
        raise FileExistsError('Staging bundle already exists')
    html = fetch()
    if not isinstance(html, bytes) or not html or len(html) > capture.MAX_HTML_BYTES:
        raise ValueError('ARCR capture is empty or oversized')
    captured = _timestamp(clock())
    if captured < before or captured - observed > MAX_TARGET_AGE:
        raise ValueError('Capture time or target snapshot freshness is invalid')
    source_time = captured.isoformat().replace('+00:00', 'Z')
    source = capture.extract(html, target, source_time)
    comparison = preview.compare(source, target)
    proposed = proposal.propose(source, target)
    source_bytes = _json_bytes(source)
    proposed.update(source_sha256=sha256(source_bytes).hexdigest(), target_sha256=target_sha256,
                    target_observed_at=target_observed_at)
    comparison.update(source_sha256=sha256(source_bytes).hexdigest(), target_sha256=target_sha256,
                      source_observed_at=source_time, target_observed_at=target_observed_at)
    files = {'source.html': html, 'target.json': target_bytes, 'source.json': source_bytes,
             'comparison.json': _json_bytes(comparison), 'proposal.json': _json_bytes(proposed)}
    counts = {key: sum(group['disposition'] == key for group in comparison['groups'])
              for key in ('unchanged', 'changed', 'hold')}
    manifest = {
        'schemaVersion': 2, 'status': 'ready', 'sourceUrl': preview.SOURCE_URL,
        'sourceObservedAtUtc': source_time, 'targetObservedAt': target_observed_at,
        'selectedRegistries': len({row['RegistrySourceID'].lower() for row in rows}),
        'capturedRegistries': len(source['registries']), 'targetRows': len(rows), 'nativeItemCount': expected_count,
        'dispositions': counts, 'proposedUpdates': len(proposed['proposed_updates']),
        'heldRegistries': len(proposed['held_registries']),
        'files': {name: sha256(data).hexdigest() for name, data in files.items()},
        'nativeWrite': False, 'emailSent': False,
    }
    os.mkdir(destination, 0o700)
    for name, data in files.items():
        _write_new(destination / name, data)
    _write_new(destination / 'ready.json', _json_bytes(manifest))
    return manifest


def verify_bundle(bundle_dir, ready_sha256, *, clock=lambda: datetime.now(timezone.utc)):
    """Recheck pinned bytes and recompute the proposed changes without writes."""
    if not isinstance(ready_sha256, str) or not re.fullmatch(r'[0-9a-f]{64}', ready_sha256):
        raise ValueError('An independent ready-manifest SHA-256 is required')
    directory = preview._private_output(bundle_dir)
    if directory.is_symlink() or not directory.is_dir():
        raise ValueError('The staging bundle must be an ignored directory')
    ready_bytes = _read_regular(directory / 'ready.json', 65536)
    if not hmac.compare_digest(sha256(ready_bytes).hexdigest(), ready_sha256):
        raise ValueError('The ready manifest does not match its independent pin')
    manifest = preview._json(ready_bytes)
    expected_names = {'source.html', 'target.json', 'source.json', 'comparison.json', 'proposal.json'}
    if (not isinstance(manifest, dict) or manifest.get('schemaVersion') != 2
            or manifest.get('status') != 'ready' or manifest.get('sourceUrl') != preview.SOURCE_URL
            or manifest.get('nativeWrite') is not False or manifest.get('emailSent') is not False
            or not isinstance(manifest.get('files'), dict) or set(manifest['files']) != expected_names):
        raise ValueError('Invalid staging manifest')
    content = {}
    for name in expected_names:
        limit = capture.MAX_HTML_BYTES if name == 'source.html' else MAX_TARGET_BYTES
        data = _read_regular(directory / name, limit)
        pin = manifest['files'][name]
        if not isinstance(pin, str) or not re.fullmatch(r'[0-9a-f]{64}', pin) or not hmac.compare_digest(sha256(data).hexdigest(), pin):
            raise ValueError('A staged artifact differs from its manifest')
        content[name] = data
    source_time = manifest.get('sourceObservedAtUtc')
    target_time = manifest.get('targetObservedAt')
    captured = preview._time(source_time).astimezone(timezone.utc)
    observed = preview._time(target_time).astimezone(timezone.utc)
    now = _timestamp(clock())
    if (observed > captured or captured > now or now - captured > MAX_TARGET_AGE
            or now - observed > MAX_TARGET_AGE or captured - observed > MAX_TARGET_AGE):
        raise ValueError('Staged source or target observations are stale or future-dated')
    target = preview._json(content['target.json'])
    rows = preview._target_rows(target)
    if type(manifest.get('nativeItemCount')) is not int or manifest['nativeItemCount'] != len(rows):
        raise ValueError('Staged target does not match the native List count')
    source = capture.extract(content['source.html'], target, source_time)
    if source != preview._json(content['source.json']):
        raise ValueError('Captured source does not reproduce from the staged page')
    source_hash = sha256(content['source.json']).hexdigest()
    target_hash = sha256(content['target.json']).hexdigest()
    comparison = preview.compare(source, target)
    comparison.update(source_sha256=source_hash, target_sha256=target_hash,
                      source_observed_at=source_time, target_observed_at=target_time)
    proposed = proposal.propose(source, target)
    proposed.update(source_sha256=source_hash, target_sha256=target_hash, target_observed_at=target_time)
    if comparison != preview._json(content['comparison.json']) or proposed != preview._json(content['proposal.json']):
        raise ValueError('Staged comparison or proposal does not reproduce')
    counts = {key: sum(group['disposition'] == key for group in comparison['groups'])
              for key in ('unchanged', 'changed', 'hold')}
    summary = {'selectedRegistries': len({row['RegistrySourceID'].lower() for row in rows}),
               'capturedRegistries': len(source['registries']), 'targetRows': len(rows),
               'dispositions': counts, 'proposedUpdates': len(proposed['proposed_updates']),
               'heldRegistries': len(proposed['held_registries'])}
    if any(manifest.get(key) != value for key, value in summary.items()):
        raise ValueError('Staging manifest counts do not reproduce')
    return {'status': 'verified', **summary, 'nativeWrite': False, 'emailSent': False}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--target', type=Path, help='Private, complete SharePoint item snapshot')
    parser.add_argument('--target-sha256', help='Independently recorded snapshot SHA-256')
    parser.add_argument('--target-observed-at', help='Actual snapshot time with timezone')
    parser.add_argument('--target-count', type=int, help='Item count from the same native List read')
    parser.add_argument('--target-receipt', type=Path, help='Private normalized snapshot receipt below .local')
    parser.add_argument('--target-receipt-sha256', help='Independently recorded receipt SHA-256')
    parser.add_argument('--output-dir', type=Path, help='New ignored directory below .local')
    parser.add_argument('--verify-dir', type=Path, help='Previously created ignored staging directory')
    parser.add_argument('--ready-sha256', help='Independently recorded ready-manifest SHA-256')
    args = parser.parse_args(argv)
    if args.verify_dir:
        if not args.ready_sha256 or any((args.target, args.target_sha256, args.target_observed_at, args.target_count,
                                         args.target_receipt, args.target_receipt_sha256, args.output_dir)):
            parser.error('Verify requires only --verify-dir and --ready-sha256')
        print(json.dumps(verify_bundle(args.verify_dir, args.ready_sha256)))
        return 0
    if not args.target or not args.output_dir or args.ready_sha256:
        parser.error('Capture requires --target and --output-dir')
    target_bytes = args.target.read_bytes()
    if args.target_receipt or args.target_receipt_sha256:
        if (not args.target_receipt or not args.target_receipt_sha256
                or any((args.target_sha256, args.target_observed_at, args.target_count))):
            parser.error('Use a pinned target receipt or explicit target hash, time and count')
        receipt_path = preview._private_output(args.target_receipt)
        receipt_bytes = _read_regular(receipt_path, 65536)
        target_hash, observed_at, count = target_from_receipt(target_bytes, receipt_bytes, args.target_receipt_sha256)
    else:
        if not all((args.target_sha256, args.target_observed_at, args.target_count)):
            parser.error('Capture requires a pinned target receipt or explicit target hash, time and count')
        target_hash, observed_at, count = args.target_sha256, args.target_observed_at, args.target_count
    result = prepare(target_bytes, target_hash, observed_at, args.output_dir, expected_count=count)
    print(json.dumps({key: result[key] for key in ('status', 'selectedRegistries', 'capturedRegistries',
          'targetRows', 'dispositions', 'proposedUpdates', 'heldRegistries', 'nativeWrite', 'emailSent')}))
    return 0


if __name__ == '__main__':
    try:
        raise SystemExit(main())
    except (OSError, ValueError, URLError, http.client.HTTPException) as exc:
        print(f'ARCR staging refused: {exc}', file=sys.stderr)
        raise SystemExit(2) from exc

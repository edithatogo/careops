"""Lossless per-resource Services Australia CSV acquisition; no release union.

SPDX-License-Identifier: Apache-2.0
Native delivery is separate; prepared_local never means hosted completion.
"""
import argparse
from collections import Counter
import csv
from datetime import datetime, timezone
import hashlib
import io
import json
import os
from pathlib import Path
import re
import shutil
import tempfile
import uuid
from urllib.error import HTTPError
from urllib.parse import unquote, urlparse
from urllib.request import HTTPRedirectHandler, Request, build_opener

import polars as pl

PACKAGE = 'c8cee0b0-7b3a-4555-9bbb-f2acc0e4182b'
HEADERS = {
    'mbs_item_monthly': ['Year', 'Month of Processing', 'Group', 'Sub-Group', 'Item Number', 'State', 'Services', 'Benefit'],
    'pbs_item_monthly': ['Year', 'Item Number', 'State', 'Scheme', 'Month of Processing', 'Patient Category', 'Services', 'Benefit'],
}


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=False, allow_nan=False)


def digest(body):
    return hashlib.sha256(body).hexdigest()


def file_sha(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()


def immutable(path, body):
    path = Path(path); path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        if path.read_bytes() != body:
            raise ValueError('Immutable file drift: ' + str(path))
    else:
        with path.open('xb') as f:
            os.chmod(path, 0o600); f.write(body); f.flush(); os.fsync(f.fileno())


def validate_contract(contract):
    dataset = contract['dataset_id']
    if dataset not in HEADERS or contract['headers'] != HEADERS[dataset] or contract['flow_name'] != 'bronze_' + dataset + '_intake':
        raise ValueError('Wrong independent utilisation contract')
    return dataset


def resource_descriptor(contract, resource):
    dataset = validate_contract(contract)
    r = {key: resource[key] for key in ('id', 'name', 'url', 'format')}
    product = 'MBS' if dataset == 'mbs_item_monthly' else 'PBS'
    if not re.fullmatch(r'[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}', r['id']):
        raise ValueError('Invalid resource identity')
    if r['format'].upper() != 'CSV' or not re.fullmatch(r'.+ - ' + product + r' Item Data\s*', r['name']):
        raise ValueError('Wrong item-data product')
    u = urlparse(r['url'])
    prefix = '/data/dataset/' + PACKAGE + '/resource/' + r['id'] + '/download/'
    if u.scheme != 'https' or u.netloc != 'data.gov.au' or not u.path.startswith(prefix) or u.query or u.fragment:
        raise ValueError('Unqualified source URL')
    filename = unquote(u.path[len(prefix):])
    if not filename.lower().endswith('.csv') or '/' in filename or '\\' in filename or not filename:
        raise ValueError('Unqualified original filename')
    return r, filename


def select_resources(contract, body, retained=()):
    """New matching releases plus every registered/previously observed resource.

    An absent resource stays selected at its last qualified public URL; it is not
    deleted. A changed descriptor must still qualify as this exact product.
    """
    validate_contract(contract)
    package = json.loads(body)
    if package.get('success') is not True or package['result']['id'] != PACKAGE:
        raise ValueError('Wrong CKAN package')
    if (package['result'].get('license_id') != 'cc-by'
            or package['result'].get('license_title') != contract['licence']['title']
            or package['result'].get('license_url') != contract['licence']['url']):
        raise ValueError('Publisher licence changed or missing; retain metadata and hold intake')
    current = package['result']['resources']; by_id = {}
    for resource in current:
        if resource['id'] in by_id:
            raise ValueError('Duplicate CKAN resource identity')
        by_id[resource['id']] = resource
    selected = {r['id']: resource_descriptor(contract, r)[0] for r in [*contract['resources'], *retained]}
    product = 'MBS' if contract['dataset_id'] == 'mbs_item_monthly' else 'PBS'
    for resource in current:
        if resource['id'] in selected or re.fullmatch(r'.+ - ' + product + r' Item Data\s*', resource.get('name', '')):
            selected[resource['id']] = resource_descriptor(contract, resource)[0]
    return list(selected.values())


def _frame_digest(frame, h):
    for row in frame.iter_rows():
        h.update(canonical(row).encode() + b'\n')


def _parquet_account(path):
    h = hashlib.sha256(); rows = 0
    for frame in pl.scan_parquet(path).collect_batches(chunk_size=10000):
        _frame_digest(frame, h); rows += frame.height
    return rows, h.hexdigest()


def prepare(contract, body, resource, output):
    """One complete resource revision, exact strings; original retained on error."""
    dataset = validate_contract(contract); descriptor, filename = resource_descriptor(contract, resource)
    root = Path(output).resolve(); root.mkdir(parents=True, exist_ok=True)
    source_sha = digest(body)
    original = root / 'originals' / source_sha / filename
    immutable(original, body)
    if len(body) > contract['acquisition_max_bytes']:
        raise ValueError('CSV exceeds qualified acquisition bound; original retained')
    contract_sha = digest(canonical(contract).encode())
    batch = digest(canonical([contract_sha, descriptor, source_sha]).encode())
    target = root / 'batches' / batch; target.parent.mkdir(exist_ok=True)
    expected = {'dataset_id': dataset, 'batch_id': batch, 'schema_version': contract['schema_version'],
        'contract_sha256': contract_sha, 'resource': descriptor, 'source_sha256': source_sha,
        'source_url': descriptor['url'], 'source_filename': filename,
        'original_path': str(original.resolve()), 'status': 'prepared_local', 'native_verified': False}
    if target.exists():
        manifest = json.loads((target / 'manifest.json').read_text())
        if any(manifest.get(k) != v for k, v in expected.items()):
            raise ValueError('Cached resource revision mismatch')
        if set(manifest['artifacts']) != {'records.parquet', 'context.parquet', 'csv-context.json'}:
            raise ValueError('Cached artifact set mismatch')
        for name, sha in manifest['artifacts'].items():
            if file_sha(target / name) != sha:
                raise ValueError('Cached artifact drift')
        for name, count in [('records', 'row_count'), ('context', 'context_records')]:
            n, sha = _parquet_account(target / (name + '.parquet'))
            if n != manifest[count] or sha != manifest[name + '_content_sha256']:
                raise ValueError('Cached row/accounting drift')
        return {'manifest': str(target / 'manifest.json'), 'original': str(original), 'batch_id': batch,
            'row_count': manifest['row_count'], 'replayed': True, 'source_url': descriptor['url']}
    stage = Path(tempfile.mkdtemp(prefix='.prepare-', dir=target.parent))
    try:
        # newline='' preserves embedded CR/LF inside quoted fields. No inference.
        reader = csv.reader(io.StringIO(body.decode('utf-8-sig'), newline=''), strict=True)
        headers = contract['headers']; found = False; support = []; rows = []; count = 0
        occurrences = Counter(); source_content = hashlib.sha256(); fragments = []
        schema = {'DatasetId': pl.String, 'ResourceId': pl.String, 'SourceKey': pl.String,
            'SourceRecord': pl.Int64, 'DuplicateOccurrence': pl.Int64,
            **{header: pl.String for header in headers}, 'SourceRecordJson': pl.String}

        def flush():
            if rows:
                frame = pl.DataFrame(rows, schema=schema)
                if frame.to_dicts() != rows:
                    raise ValueError('CSV string construction drift')
                _frame_digest(frame, source_content)
                fragment = stage / ('part-' + str(len(fragments)).zfill(6) + '.parquet')
                frame.write_parquet(fragment); fragments.append(fragment); rows.clear()

        for logical_record, values in enumerate(reader, 1):
            if not found:
                support.append({'SourceRecord': logical_record, 'Kind': 'header' if values == headers else 'preamble', 'SourceRecordJson': canonical(values)})
                if values == headers:
                    found = True
                elif logical_record >= 20:
                    raise ValueError('Expected CSV header not found in preamble')
                continue
            if not values or all(v.strip() == '' for v in values):
                support.append({'SourceRecord': logical_record, 'Kind': 'blank', 'SourceRecordJson': canonical(values)})
                continue
            measure_only = (len(values) == len(headers) and values[:6] == [''] * 6
                and all(re.fullmatch(r'[+-]?\$?[0-9][0-9,]*(?:\.[0-9]+)?', v) for v in values[6:]))
            if len(values) != len(headers) or (not re.fullmatch(r'[0-9]{4}', values[0]) and not measure_only):
                raise ValueError('Unknown CSV row width/footer or data schema')
            if measure_only:
                # These are source-published unlabelled measure cells. Preserve
                # their exact row; do not invent an item/year or infer a total.
                support.append({'SourceRecord': logical_record, 'Kind': 'unlabelled_measure_row', 'SourceRecordJson': canonical(values)})
            fingerprint = digest(canonical(values).encode())
            ordinal = occurrences[fingerprint]; occurrences[fingerprint] += 1
            key = digest(canonical([dataset, descriptor['id'], source_sha, fingerprint, ordinal]).encode())
            rows.append({'DatasetId': dataset, 'ResourceId': descriptor['id'], 'SourceKey': key,
                'SourceRecord': logical_record, 'DuplicateOccurrence': ordinal,
                **dict(zip(headers, values)), 'SourceRecordJson': canonical(values)})
            count += 1
            if len(rows) >= 10000:
                flush()
        if not found or not count:
            raise ValueError('CSV header/data missing')
        flush()
        pl.scan_parquet(fragments).sink_parquet(stage / 'records.parquet', maintain_order=True)
        actual_count, actual_content = _parquet_account(stage / 'records.parquet')
        if actual_count != count or actual_content != source_content.hexdigest():
            raise ValueError('Full CSV/Parquet string roundtrip drift')
        support_frame = pl.DataFrame(support, schema={'SourceRecord': pl.Int64, 'Kind': pl.String, 'SourceRecordJson': pl.String})
        support_frame.write_parquet(stage / 'context.parquet')
        if not support_frame.equals(pl.read_parquet(stage / 'context.parquet')):
            raise ValueError('CSV context roundtrip drift')
        context_count, context_sha = _parquet_account(stage / 'context.parquet')
        context = {'encoding': 'UTF-8 with optional BOM', 'csv_dialect': 'excel', 'headers': headers,
            'resource': descriptor, 'header_record': next(r['SourceRecord'] for r in support if r['Kind'] == 'header'),
            'value_policy': 'Every published cell is an exact string, including empty strings, leading zeros, currency and suppression. No inferred numeric/null values.',
            'coverage_policy': 'This resource revision only. Overlapping releases are separate, never unioned or deduplicated.'}
        (stage / 'csv-context.json').write_text(canonical(context) + '\n')
        for fragment in fragments:
            fragment.unlink()
        artifacts = {name: file_sha(stage / name) for name in ('records.parquet', 'context.parquet', 'csv-context.json')}
        manifest = {**expected, 'original_path': str(original.resolve()), 'row_count': count,
            'context_records': context_count, 'records_content_sha256': actual_content,
            'context_content_sha256': context_sha, 'duplicate_occurrences': sum(v - 1 for v in occurrences.values()),
            'artifacts': artifacts, 'licence': contract['licence'], 'attribution': contract['attribution'],
            'status': 'prepared_local', 'native_verified': False}
        (stage / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
        os.rename(stage, target)
    finally:
        if stage.exists():
            shutil.rmtree(stage)
    return {'manifest': str(target / 'manifest.json'), 'original': str(original), 'batch_id': batch,
        'row_count': count, 'replayed': False, 'source_url': descriptor['url']}


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def open_no_redirect(request, *, timeout=60):
    """Reject redirects before a second request and preserve other HTTP errors."""
    try:
        return build_opener(NoRedirect).open(request, timeout=timeout)
    except HTTPError as error:
        if error.code in (301, 302, 303, 307, 308):
            error.close()
            raise ValueError('Unexpected response or redirect') from error
        raise


def fetch(url, maximum, validators=None):
    headers = {'User-Agent': 'PPG-Bronze-Intake/0.1', 'Accept': '*/*', 'Accept-Encoding': 'identity'}
    headers.update(validators or {})
    try:
        response = build_opener(NoRedirect).open(Request(url, headers=headers), timeout=60)
    except HTTPError as error:
        if error.code == 304 and validators:
            return None, {'status': 304, 'retrieved_at': datetime.now(timezone.utc).isoformat()}
        raise
    with response:
        if response.status != 200 or response.url != url:
            raise ValueError('Unexpected public source response')
        if response.headers.get('Content-Encoding', 'identity') != 'identity':
            raise ValueError('Unexpected encoded source body')
        declared = response.headers.get('Content-Length')
        if declared and int(declared) > maximum:
            raise ValueError('Source exceeds qualified transport bound')
        body = response.read(maximum + 1)
        if len(body) > maximum or (declared is not None and len(body) != int(declared)):
            raise ValueError('Incomplete/oversized source response')
        receipt = {'status': 200, 'retrieved_at': datetime.now(timezone.utc).isoformat(),
            'url': url, 'bytes': len(body), 'sha256': digest(body),
            'etag': response.headers.get('ETag'), 'last_modified': response.headers.get('Last-Modified'),
            'content_type': response.headers.get('Content-Type'), 'content_length': declared}
        return body, receipt


def acquire(contract, output, metadata_body=None):
    """Separate product inventory, resource watermarks and immutable receipts.

    A resource checkpoint advances only after its local full roundtrip. This is
    not the native delivery checkpoint. Failed/incomplete resources remain open.
    """
    validate_contract(contract); root = Path(output).resolve(); root.mkdir(parents=True, exist_ok=True)
    state_dir = root / 'state'; state_dir.mkdir(exist_ok=True)
    state_path = state_dir / 'acquisition.json'
    state = json.loads(state_path.read_text()) if state_path.exists() else {'dataset_id': contract['dataset_id'], 'resources': {}}
    if state['dataset_id'] != contract['dataset_id']:
        raise ValueError('Wrong product state')
    # One owner per product. Never remove a lock owned by another invocation.
    lock = state_dir / 'acquisition.lock'
    lock_token = str(uuid.uuid4()) + ':' + str(os.getpid())
    with lock.open('x') as f:
        os.chmod(lock, 0o600); f.write(lock_token)
    try:
        def save_state():
            temporary = state_path.with_suffix('.tmp')
            with temporary.open('w') as stream:
                os.chmod(temporary, 0o600)
                stream.write(json.dumps(state, indent=2) + '\n')
                stream.flush(); os.fsync(stream.fileno())
            os.replace(temporary, state_path)

        state['refresh_pending'] = {'attempted_at': datetime.now(timezone.utc).isoformat()}
        save_state()
        metadata_receipt = None
        if metadata_body is None:
            metadata_body, metadata_receipt = fetch(contract['metadata_url'], 4000000)
        metadata_sha = digest(metadata_body)
        immutable(root / 'metadata' / (metadata_sha + '.json'), metadata_body)
        retained = [*state.get('selected_resources', {}).values(),
            *[value['resource'] for value in state['resources'].values()]]
        resources = select_resources(contract, metadata_body, retained)

        # Discovery is durable even when a newly discovered file fails before
        # preparation. Its later absence must not silently shrink the inventory.
        state['selected_resources'] = {r['id']: r for r in resources}
        save_state()
        results = []
        for resource in resources:
            descriptor, _ = resource_descriptor(contract, resource)
            # A failed refresh must not make the previous good revision look
            # current again during the next delivery-only invocation.
            state.setdefault('pending_resources', {})[resource['id']] = {
                'resource': descriptor, 'metadata_sha256': metadata_sha,
                'attempted_at': datetime.now(timezone.utc).isoformat()}
            save_state()
            prior = state['resources'].get(resource['id']); validators = {}
            if prior and prior['resource'] == descriptor:
                original = Path(prior['prepared']['original'])
                if not original.is_relative_to(root.resolve()) or file_sha(original) != prior['http']['sha256']:
                    raise ValueError('Prior original missing or drifted; no conditional reuse')
                if prior['http'].get('etag'):
                    validators['If-None-Match'] = prior['http']['etag']
                elif prior['http'].get('last_modified'):
                    validators['If-Modified-Since'] = prior['http']['last_modified']
            body, http = fetch(resource['url'], contract['acquisition_max_bytes'], validators)
            if body is None:
                if not prior or not validators:
                    raise ValueError('Unbound not-modified response')
                body = Path(prior['prepared']['original']).read_bytes()
                # Keep 200 body's identity/validators, retain the actual 304 separately.
                current_http = {**prior['http'], 'revalidation': http}
            else:
                current_http = http
            prepared = prepare(contract, body, resource, root)
            capture = {'resource': descriptor, 'http': current_http, 'metadata_sha256': metadata_sha,
                'metadata_http': metadata_receipt, 'prepared': prepared}
            capture_body = (canonical(capture) + '\n').encode()
            immutable(root / 'captures' / (digest(capture_body) + '.json'), capture_body)
            state['resources'][resource['id']] = capture
            state['pending_resources'].pop(resource['id'])
            save_state()
            result = {'resource_id': resource['id'], 'batch_id': prepared['batch_id'], 'row_count': prepared['row_count'], 'replayed': prepared['replayed']}
            print(json.dumps(result), flush=True); results.append(result)
        inventory = {'dataset_id': contract['dataset_id'], 'metadata_sha256': metadata_sha,
            'selected_resources': len(resources), 'resources': results,
            'status': 'all_selected_resources_prepared_local', 'native_verified': False}
        inventory_body = (canonical(inventory) + '\n').encode()
        immutable(root / 'inventories' / (digest(inventory_body) + '.json'), inventory_body)
        state.pop('refresh_pending')
        save_state()
        return inventory
    finally:
        if lock.read_text() == lock_token:
            lock.unlink()
        else:
            raise ValueError('Acquisition lock ownership changed; preserve lock')


def run_cli(dataset):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--metadata-capture', type=Path)
    parser.add_argument('--capture', type=Path)
    parser.add_argument('--resource', type=Path)
    args = parser.parse_args()
    contract = json.loads(Path('config/bronze/' + dataset + '.json').read_text())
    if args.capture or args.resource:
        if not args.capture or not args.resource or args.metadata_capture:
            parser.error('Offline original and exact resource descriptor must be supplied together')
        result = prepare(contract, args.capture.read_bytes(), json.loads(args.resource.read_text()), args.output.resolve())
    else:
        result = acquire(contract, args.output.resolve(), args.metadata_capture.read_bytes() if args.metadata_capture else None)
    print(json.dumps(result))

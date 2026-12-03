"""Prepare and publish exact public GrantConnect RSS captures, without mailbox access.

SPDX-License-Identifier: Apache-2.0
"""
from __future__ import annotations
import argparse
import hashlib
import json
import re
from datetime import datetime
from pathlib import Path
from urllib.parse import urlsplit
from xml.etree import ElementTree as ET
if __package__:
    from .xml_security import fromstring as secure_xml_fromstring
else:
    from xml_security import fromstring as secure_xml_fromstring


SOURCE = 'https://www.grants.gov.au/public_data/rss/rss.xml'
MAX_BYTES = 20_000_000


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def prepare(raw, observed_utc, rights_reference):
    if not raw or len(raw) > MAX_BYTES or b'<!DOCTYPE' in raw.upper() or b'<!ENTITY' in raw.upper():
        raise ValueError('Bounded original RSS XML required; declarations refused')
    if not observed_utc.endswith('Z') or datetime.fromisoformat(observed_utc).utcoffset().total_seconds() != 0:
        raise ValueError('Actual capture timestamp in UTC required')
    if not rights_reference.startswith('https://'):
        raise ValueError('Public redistribution rights reference required')
    root = secure_xml_fromstring(raw, forbid_dtd=True)
    if root.tag != 'rss' or len(root.findall('channel')) != 1:
        raise ValueError('Original RSS channel required')
    items = root.findall('./channel/item')
    keys = []
    for item in items:
        key = (item.findtext('guid') or '').strip()
        link = urlsplit((item.findtext('link') or '').strip())
        if not key or not (item.findtext('title') or '').strip() or link.scheme != 'https' or link.hostname not in ('www.grants.gov.au', 'grants.gov.au') or link.username or link.password or link.port:
            raise ValueError('Complete official RSS identity/title/link required')
        keys.append(key)
    if not keys or len(keys) != len(set(keys)):
        raise ValueError('Non-empty unique RSS identities required')
    manifest = dict(format='grantconnect-public-rss-archive-v1', source_url=SOURCE,
                    observed_utc=observed_utc, source_sha256=sha(raw), source_bytes=len(raw),
                    item_count=len(keys), keyset_sha256=sha(json.dumps(sorted(keys), ensure_ascii=False).encode()),
                    rights_reference=rights_reference, coverage='returned_feed_only',
                    absence_means_withdrawn=False, canonical_admission=False)
    return manifest


def bundle(raw, manifest):
    generation = sha(json.dumps(manifest, sort_keys=True, separators=(',', ':')).encode())
    prefix = 'captures/' + generation
    return generation, {prefix + '/source.xml': raw,
                        prefix + '/complete.json': (json.dumps(manifest, sort_keys=True, indent=2) + '\n').encode()}


def publish(api, repo, collection, files):
    """Existing exact dataset/collection only; one atomic commit, then byte readback.

    Caller supplies authenticated official HfApi; no creation, credential renewal,
    deletion, latest-pointer update or automatic mutation retries.
    """
    from huggingface_hub import CommitOperationAdd, hf_hub_download
    if not re.fullmatch(r'[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+', repo):
        raise ValueError('Exact dataset repository required')
    info = api.repo_info(repo_id=repo, repo_type='dataset')
    target = api.get_collection(collection)
    if not any(i.item_id == repo and i.item_type == 'dataset' for i in target.items):
        raise ValueError('Dataset must already belong to the selected collection')
    existing = set(api.list_repo_files(repo_id=repo, repo_type='dataset', revision=info.sha))
    present = existing.intersection(files)
    if present and present != set(files):
        raise ValueError('Partial existing generation requires reconciliation')
    def verify(revision):
        for path, raw in files.items():
            downloaded = hf_hub_download(repo_id=repo, filename=path, repo_type='dataset', revision=revision, token=api.token)
            if Path(downloaded).read_bytes() != raw:
                raise ValueError('Immutable archive readback mismatch')
    if present:
        verify(info.sha)
        return dict(disposition='verified_duplicate', revision=info.sha)
    result = api.create_commit(repo_id=repo, repo_type='dataset', parent_commit=info.sha,
                               commit_message='Archive captured GrantConnect RSS generation',
                               operations=[CommitOperationAdd(path_in_repo=p, path_or_fileobj=b) for p, b in files.items()])
    verify(result.oid)
    return dict(disposition='uploaded_verified', revision=result.oid)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('source', type=Path)
    p.add_argument('--observed-utc', required=True)
    p.add_argument('--rights-reference', required=True)
    p.add_argument('--output', type=Path, required=True)
    p.add_argument('--dataset')
    p.add_argument('--collection')
    p.add_argument('--publish', action='store_true')
    a = p.parse_args()
    raw = a.source.read_bytes()
    generation, files = bundle(raw, prepare(raw, a.observed_utc, a.rights_reference))
    for name, content in files.items():
        dest = a.output / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        if dest.exists():
            if dest.read_bytes() != content:
                raise ValueError('Local generation conflict')
        else:
            with dest.open('xb') as f:
                f.write(content)
    receipt = dict(generation=generation, disposition='prepared_only', native_verified=False)
    if a.publish:
        if not a.dataset or not a.collection:
            p.error('--dataset and --collection required for publication')
        from huggingface_hub import HfApi
        import os
        if not os.environ.get('HF_TOKEN'):
            raise ValueError('Explicit scoped HF_TOKEN required; no automatic login')
        receipt.update(publish(HfApi(token=os.environ['HF_TOKEN']), a.dataset, a.collection, files))
        receipt['native_verified'] = True
    print(json.dumps(receipt, sort_keys=True))


if __name__ == '__main__':
    main()

"""Prepare a private, proposed EC-04 native payload; perform no network writes."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path

from scripts.ppg_external_catalogue import (payloads, prepare_exact_candidate_records,
    prepare_reference_records, validate)


def digest(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def read(path: Path):
    raw = path.read_bytes()
    if len(raw) > 128 * 1024 * 1024:
        raise ValueError('Private input exceeds size bound')
    return raw, json.loads(raw)


def write_private(path: Path, raw: bytes):
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, 'wb') as handle:
        handle.write(raw)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--native-snapshot', type=Path, required=True)
    parser.add_argument('--local-references', type=Path, required=True)
    parser.add_argument('--exact-candidates', type=Path, required=True)
    parser.add_argument('--local-catalogue', type=Path, required=True)
    parser.add_argument('--local-catalogue-list-id', required=True)
    parser.add_argument('--local-catalogue-url', required=True)
    parser.add_argument('--external-catalogue-url', required=True)
    parser.add_argument('--output-dir', type=Path, required=True)
    args = parser.parse_args(argv)
    if args.output_dir.exists():
        raise ValueError('New private output directory required')

    snapshot_raw, snapshot = read(args.native_snapshot)
    references_raw, references = read(args.local_references)
    exact_raw, exact = read(args.exact_candidates)
    catalogue_raw, catalogue = read(args.local_catalogue)
    if snapshot.get('exportVersion') != 1 or 'bundle' not in snapshot:
        raise ValueError('Qualified native snapshot contract required')
    if references.get('nativeWrites') != 0 or references.get('clinicalApplicabilityAccepted') is not False:
        raise ValueError('Read-only local reference ledger required')
    if (exact.get('summary', {}).get('nativeWrites') != 0
            or exact.get('summary', {}).get('clinicalApplicabilityAccepted') is not False):
        raise ValueError('Read-only exact-candidate ledger required')
    if catalogue.get('meta', {}).get('Id', '').lower() != args.local_catalogue_list_id.lower():
        raise ValueError('Exact native local-catalogue binding differs from source snapshot')
    if catalogue.get('meta', {}).get('EnableVersioning') is not True:
        raise ValueError('Native local catalogue versioning must be enabled')

    bundle = snapshot['bundle']
    additions = prepare_reference_records(references, catalogue.get('rows', []),
        observed_at=bundle['observedAt'], local_catalogue_url=args.local_catalogue_url,
        external_catalogue_url=args.external_catalogue_url)
    current_keys = {record['key'] for record in bundle['records']}
    if len(current_keys) != len(bundle['records']) or any(r['key'] in current_keys for r in additions['records']):
        raise ValueError('Reference keys collide with existing catalogue records')
    exact_additions = prepare_exact_candidate_records(exact, references, catalogue.get('rows', []),
        [*bundle['records'], *additions['records']], observed_at=bundle['observedAt'],
        local_catalogue_url=args.local_catalogue_url,
        external_catalogue_url=args.external_catalogue_url)
    all_additions = [*additions['records'], *exact_additions['references'], *exact_additions['resolutions']]
    if any(r['key'] in current_keys for r in all_additions) or len({r['key'] for r in all_additions}) != len(all_additions):
        raise ValueError('Reference/resolution keys collide with existing or proposed records')
    bundle['records'].extend(all_additions)
    bundle['coverage']['referencesInspected'] = additions['summary']['occurrences'] + len(exact_additions['references'])
    bundle['coverage']['localTextGaps'] = sum(
        row.get('state') == 'no-retained-source' for row in references.get('identityLedger', []))
    known_frameworks = sorted({key for record in bundle['records'] for key in record['frameworkKeys']})
    validation = validate(bundle, known_frameworks)
    native_rows = payloads(bundle, known_frameworks)

    args.output_dir.mkdir(mode=0o700, parents=True)
    os.chmod(args.output_dir, 0o700)
    bundle_bytes = (json.dumps(bundle, ensure_ascii=False, sort_keys=True, indent=2) + '\n').encode()
    rows_bytes = (json.dumps(native_rows, ensure_ascii=False, sort_keys=True, indent=2) + '\n').encode()
    summary = {'existingRecords': len(current_keys), **additions['summary'],
        'exactCandidateResolution': exact_additions['summary'],
        'nativePayloadRows': len(native_rows), 'validation': validation,
        'inputSHA256': {'nativeSnapshot': digest(snapshot_raw),
            'localReferences': digest(references_raw), 'exactCandidates': digest(exact_raw),
            'localCatalogue': digest(catalogue_raw)},
        'nativeWrites': 0, 'humanResolutionAccepted': False,
        'editionMatchesAccepted': 0, 'clinicalApplicabilityAccepted': False}
    summary_bytes = (json.dumps(summary, ensure_ascii=False, sort_keys=True, indent=2) + '\n').encode()
    write_private(args.output_dir / 'candidate-bundle.json', bundle_bytes)
    write_private(args.output_dir / 'native-payload.json', rows_bytes)
    write_private(args.output_dir / 'summary.json', summary_bytes)
    manifest = {'candidateBundleSHA256': digest(bundle_bytes), 'nativePayloadSHA256': digest(rows_bytes),
        'summarySHA256': digest(summary_bytes), 'nativeWrites': 0}
    write_private(args.output_dir / 'manifest.json',
        (json.dumps(manifest, sort_keys=True, indent=2) + '\n').encode())
    print(json.dumps({'existingRecords': len(current_keys), **additions['summary'],
        'exactCandidateResolution': exact_additions['summary'],
        'nativePayloadRows': len(native_rows), 'nativeWrites': 0}))


if __name__ == '__main__':
    main()

"""Read-only PMAQ capture integrity and role accounting; no authority inference."""
import hashlib
from pathlib import Path
from urllib.parse import urlsplit

from scripts.ppg_accreditation_indicator_preflight import safe_capture, write_private_output

ROLES = {
    'external_pgy1_registration_standard', 'framework_national_standards',
    'framework_requirements', 'framework_training_assessment',
    'local_accreditation_policy', 'local_process_guidance',
    'local_standard_candidate_conflicted', 'pmaq_application_template',
    'pmaq_assessment_guidance', 'pmaq_change_process', 'pmaq_concern_process',
    'pmaq_condition_process', 'pmaq_conflict_process', 'pmaq_local_standard_guidance',
    'pmaq_monitoring_process', 'pmaq_review_process', 'pmaq_scope_guidance',
}


def prepare(manifest, capture_root):
    if (not isinstance(manifest, dict) or type(manifest.get('schemaVersion')) is not int
            or manifest['schemaVersion'] != 1 or manifest.get('nativeUpload') is not False):
        raise ValueError('Local version-one capture manifest required')
    rows = manifest.get('records')
    if not isinstance(rows, list) or not rows:
        raise ValueError('Capture records required')
    root = Path(capture_root).resolve(strict=True)
    seen, verified, counts = set(), [], {}
    for row in rows:
        if not isinstance(row, dict):
            raise ValueError('Capture record must be an object')
        for key in ('file', 'publisher', 'title', 'sourceRole', 'url', 'sha256'):
            if not isinstance(row.get(key), str) or not row[key].strip():
                raise ValueError('Missing capture field '+key)
        role = row['sourceRole']
        if role not in ROLES:
            raise ValueError('Unclassified source role')
        url = urlsplit(row['url'])
        if (url.scheme != 'https' or not url.netloc or url.username is not None
                or url.password is not None or url.fragment):
            raise ValueError('Exact HTTPS source URL required')
        path = safe_capture(root, row['file'])
        if path in seen:
            raise ValueError('Duplicate capture identity')
        seen.add(path)
        raw = path.read_bytes()
        if (type(row.get('bytes')) is not int or row['bytes'] <= 0
                or row.get('httpStatus') != 200 or len(raw) != row['bytes']
                or hashlib.sha256(raw).hexdigest() != row['sha256']):
            raise ValueError('Capture bytes/status/hash mismatch')
        if role == 'local_standard_candidate_conflicted':
            for field in ('publisherIndexStatus', 'documentApprovalAssertion', 'statusDisposition'):
                if not isinstance(row.get(field), str) or not row[field].strip():
                    raise ValueError('Conflicted source must retain both assertions and disposition')
        counts[role] = counts.get(role, 0) + 1
        verified.append(dict(file=row['file'], sourceRole=role, sha256=row['sha256'],
                             bytes=len(raw), normativeUseQualified=False))
    return dict(kind='pmaq_capture_integrity_preflight', capturesVerified=len(verified),
                sourceRoleCounts=counts, records=verified, nativeWrites=0,
                sourceCompletenessClaim=False, approvalCurrentnessVerified=False,
                normativeFixtureQualified=False, nativePopulationQualified=False,
                scope='PGY1 preparation; PGY2 deferred; AC-19 acceptance remains required')


def main():
    import argparse
    import json
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--manifest', type=Path, required=True)
    parser.add_argument('--capture-root', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    result = prepare(json.loads(args.manifest.read_text()), args.capture_root)
    write_private_output(args.output, result)
    print(json.dumps({k: result[k] for k in ('capturesVerified', 'sourceRoleCounts',
                                            'normativeFixtureQualified', 'nativeWrites')}))


if __name__ == '__main__':
    main()

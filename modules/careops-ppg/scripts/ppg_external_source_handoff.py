"""Bind retained NSQHS producer proofs to existing EC identities, without writes."""
import argparse
import json
from pathlib import Path

from scripts.ppg_external_catalogue import canonical, digest, validate, write_new


def consume(bundle, transport, integrity, frameworks, capture_root):
    validate(bundle, frameworks, capture_root)
    if (transport.get('fullAcquisitionQualified') is not False
            or integrity.get('fullAcquisitionQualified') is not False):
        raise ValueError('This adapter accepts only the bounded transport/hash proof contract')
    if (transport.get('state') != 'Stopped' or integrity.get('nativeState') != 'Stopped'
            or transport.get('actualOwnerAlertsOff') is not True
            or integrity.get('actualOwnerAlertsOff') is not True
            or transport.get('nativeRunStatus') != 'Succeeded'
            or transport.get('runProvenanceVerifiedThroughManagementAPIAndBoundSignedArtifacts') is not True
            or transport.get('independentByteParityVerified') is not True
            or integrity.get('nativeSHA256Computed') is not True
            or integrity.get('nativeInputEqualsIndependentlyVerifiedOriginal') is not True):
        raise ValueError('Verified terminal transport and supplied-byte integrity proofs required')
    sha = transport.get('independentSHA256')
    size = transport.get('independentStoredBytes')
    if sha != integrity.get('actualSHA256') or size != integrity.get('bytes'):
        raise ValueError('Producer proofs do not bind the same bytes')
    # This first adapter binds an existing cohort identity, never a latest-edition guess.
    matches = [r for r in bundle['records'] if r['kind'] == 'Capture'
               and r['editionKey'] == 'edition:nsqhs-2-2021'
               and r['publicationKey'] == 'acsqhc:nsqhs'
               and r['data']['sha256'] == sha and r['data']['bytes'] == size]
    if len(matches) != 1:
        raise ValueError('One existing exact-edition capture required; no identity is minted')
    capture = matches[0]
    return dict(handoffVersion=1, tranche=bundle['tranche'],
                contractSHA256=digest(canonical(bundle).encode()),
                transportProofSHA256=digest(canonical(transport).encode()),
                integrityProofSHA256=digest(canonical(integrity).encode()),
                publicationKey=capture['publicationKey'], editionKey=capture['editionKey'],
                captureKey=capture['key'], bytes=size, sha256=sha,
                disposition='Existing capture reused; independent transport and hash evidence associated',
                catalogueWrites=0, checkpointAdvanced=False, fullAcquisitionQualified=False,
                remaining=['Final URL and redirect observability', 'Durable claims and replay',
                           'Conditional persistence and producer recovery'],
                evidenceScope='Retained producer receipts plus verified retained capture bytes; no new native run')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('input', 'transport', 'integrity', 'frameworks', 'capture-root', 'output'):
        parser.add_argument('--' + name, type=Path, required=True)
    args = parser.parse_args()
    read = lambda path: json.loads(path.read_text())
    result = consume(read(args.input), read(args.transport), read(args.integrity),
                     read(args.frameworks), args.capture_root)
    write_new(args.output, result)


if __name__ == '__main__':
    main()

"""Reconcile retained EC occurrence ledgers without changing source assertions."""
from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path

from scripts.ppg_external_catalogue import canonical, digest, snapshot, validate, write_new


def audit(bundle, frameworks=(), capture_root=None, native_rows=None):
    """Evidence-scoped accounting; existence of a capture never proves completeness."""
    summary = validate(bundle, frameworks, capture_root)
    if native_rows is not None:
        if capture_root is None:
            raise ValueError('Downloaded capture root required with native readback')
        snapshot(bundle, native_rows, capture_root, frameworks)
    counts = Counter()
    seen = set()
    unresolved = []
    missing_reasons = []
    for record in bundle['records']:
        if record['kind'] != 'Collection':
            continue
        for field in ('occurrences', 'nonlinkedEntries'):
            for entry in record['data'].get(field, []):
                state = entry.get('disposition')
                if state not in {'included', 'excluded', 'unresolved'} or not entry.get('reason', '').strip():
                    # Older unlinked entries have no reason: retain this as a gap,
                    # rather than modifying their already-saved source assertions.
                    if field != 'nonlinkedEntries' or state != 'included':
                        raise ValueError('Occurrence disposition and reason required')
                    missing_reasons.append(dict(collectionKey=record['key'], label=entry.get('label')))
                source = entry.get('sourceURL')
                sha = entry.get('sourceSHA256')
                if not any(a['sourceURL'] == source and a['sourceSHA256'] == sha
                           for a in record['assertions']):
                    raise ValueError('Occurrence source differs from pinned collection')
                locator = entry.get('occurrence') if field == 'occurrences' else entry.get('label')
                if ((field == 'occurrences' and (type(locator) is not int or locator < 0))
                        or (field == 'nonlinkedEntries' and not isinstance(locator, str))):
                    raise ValueError('Stable occurrence locator required')
                identity = (source, sha, field, locator)
                if identity in seen:
                    raise ValueError('Duplicate collection occurrence')
                seen.add(identity)
                counts[state] += 1
                if state == 'unresolved':
                    unresolved.append(dict(collectionKey=record['key'], **entry))
    expected = bundle['coverage']
    if len(seen) != expected['collectionEntries'] or any(
            counts[state] != expected[state] for state in ('included', 'excluded', 'unresolved')):
        raise ValueError('Occurrence ledger and coverage summary differ')

    captures = [r for r in bundle['records'] if r['kind'] == 'Capture']
    targets = [r for r in bundle['records'] if r['requiredCapture']
               and r['kind'] in {'Publication', 'Edition'}]
    missing = []
    edition_unverified = []
    for target in targets:
        matches = [c for c in captures if c['publicationKey'] == target['publicationKey']
                   and (target['kind'] == 'Publication' or c['editionKey'] == target['key'])]
        if not matches:
            missing.append(target['key'])
        elif not any(c['editionKey'] for c in matches):
            edition_unverified.append(target['key'])
    references = sum(r['kind'] == 'Reference' for r in bundle['records'])
    return dict(
        auditVersion=1, tranche=bundle['tranche'], observedAt=bundle['observedAt'],
        contractSHA256=digest(canonical(bundle).encode()), records=summary['kinds'],
        inventory=dict(entries=len(seen), **{s: counts[s] for s in ('included', 'excluded', 'unresolved')},
                       fullCollectionComplete=expected['fullCollectionComplete']),
        captures=dict(records=len(captures), retainedBytesVerified=capture_root is not None,
                      requiredIdentityTargets=len(targets), missingIdentityTargets=missing,
                      editionUnverifiedTargets=edition_unverified,
                      representationDenominator='Not declared; identity matches do not prove required representations'),
        references=dict(inspected=expected['referencesInspected'], recorded=references,
                        localTextGaps=expected['localTextGaps'],
                        inspectionPerformed=expected['referencesInspected'] > 0),
        nativeReadbackVerified=native_rows is not None,
        unresolvedOccurrences=unresolved,
        legacyOccurrencesWithoutReasons=missing_reasons,
        milestoneAccepted=False,
        limitations=['Retained snapshot only; no live publisher completeness or operator access proof',
                     'No automatic edition, applicability, maintenance or recovery acceptance'])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', type=Path, required=True)
    parser.add_argument('--frameworks', type=Path, required=True)
    parser.add_argument('--capture-root', type=Path)
    parser.add_argument('--native-rows', type=Path)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    result = audit(json.loads(args.input.read_text()), json.loads(args.frameworks.read_text()),
                   args.capture_root,
                   json.loads(args.native_rows.read_text()) if args.native_rows else None)
    write_new(args.output, result)


if __name__ == '__main__':
    main()

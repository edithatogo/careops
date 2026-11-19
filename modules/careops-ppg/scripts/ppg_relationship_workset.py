"""Prepare a lossless private review queue; retrieval never establishes a finding.

Keeps the frozen literal leads intact and exposes both endpoints' retained edition
evidence. Operative cue passages supplement, rather than replace, full-text review.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from collections import Counter
from pathlib import Path

from scripts.ppg_catalogue_relationships import digest, unique

CUES = re.compile(r'\b(?:refer|see|must|required|in accordance|subject to|dependent|'
                  r'prior to|before|handover|handoff|transfer|escalat\w*|supporting documents)\b', re.I)


def prepare_workset(inputs, coverage, leads):
    catalogue = unique(inputs['catalogue'], 'DocumentUID')
    rows = unique(coverage['rows'], 'documentUID')
    if set(catalogue) != set(rows):
        raise ValueError('Coverage/catalogue identity mismatch')
    sources = {}
    for source in inputs['sources']:
        uid = source['documentUID']
        if uid not in catalogue:
            raise ValueError('Source identity outside catalogue')
        if source.get('text') is not None and hashlib.sha256(source['text'].encode()).hexdigest() != source['textSHA256']:
            raise ValueError('Source text hash mismatch')
        sources.setdefault(uid, []).append(source)

    def endpoint(uid):
        if uid not in catalogue:
            raise ValueError('Unknown lead endpoint')
        items = sources.get(uid, [])
        usable = [s for s in items if s.get('text') and not s.get('extractionError') and not s.get('versionConflict')]
        state = ('edition_or_extraction_hold' if items and not usable else
                 'missing_text' if not items else 'multiple_retained_sources' if len(usable) != 1 else
                 'retained_text_available')
        return dict(documentUID=uid, title=catalogue[uid]['sourceTitle'],
                    requestedIdentifier=catalogue[uid]['sourceDocumentId'], evidenceState=state,
                    citedEditionStatus='not_yet_reviewed', sources=[{k: s.get(k) for k in
                    ('originalSHA256', 'textSHA256', 'sourceVersion', 'identityState',
                     'printedVersion', 'versionConflict', 'extractionError')} for s in items])

    cases = {uid: dict(subject=endpoint(uid), coverageState=r['coverageState'],
                      assessmentKey=r['assessmentKey'], literalLeadKeys=[], operativeCues=[],
                      fullTextReviewed=False, assessmentComplete=False)
             for uid, r in rows.items() if r['coverageState'] == 'awaiting_relationship_review'}
    indexed_leads = []
    seen = set()
    for lead in leads['leads']:
        key = digest(lead)
        if key in seen:
            raise ValueError('Duplicate frozen lead')
        seen.add(key)
        uid = lead['sourceDocumentUID']
        if uid not in cases:
            raise ValueError('Lead source outside review cohort')
        matching = [s for s in sources.get(uid, []) if s['originalSHA256'] == lead['sourceSHA256']
                    and s['textSHA256'] == lead['textSHA256'] and s['sourceVersion'] == lead['sourceVersion']]
        start, end = lead['start'], lead['end']
        if (len(matching) != 1 or type(start) is not int or type(end) is not int
                or not 0 <= start < end <= len(matching[0]['text'])
                or matching[0]['text'][start:end] != lead['quote']):
            raise ValueError('Lead source pin or passage mismatch')
        if not lead['targetCandidates'] or len(set(lead['targetCandidates'])) != len(lead['targetCandidates']):
            raise ValueError('Missing or duplicate candidate identity')
        indexed_leads.append(dict(leadKey=key, frozenLead=lead,
                                 endpoints=[endpoint(uid), *[endpoint(t) for t in lead['targetCandidates']]],
                                 reviewState='Unreviewed', establishesDependency=False))
        cases[uid]['literalLeadKeys'].append(key)
    for uid, case in cases.items():
        for source in sources.get(uid, []):
            if source.get('versionConflict') or source.get('extractionError'):
                continue
            text = source.get('text') or ''
            # Every matching line, with original offsets; no top-N truncation.
            for match in re.finditer(r'[^\n\f]+', text):
                if CUES.search(match.group()):
                    case['operativeCues'].append(dict(sourceVersion=source['sourceVersion'],
                        start=match.start(), end=match.end(), quote=match.group(),
                        page=text[:match.start()].count('\f')+1, state='retrieval_cue'))
    return dict(schemaVersion=1, catalogueCount=len(catalogue), reviewCaseCount=len(cases),
                frozenLeadCount=len(indexed_leads), frozenLeadsSHA256=digest(leads['leads']),
                endpointEvidenceCounts=dict(Counter(e['evidenceState'] for lead in indexed_leads
                                                    for e in lead['endpoints'][1:])),
                cases=list(cases.values()), leads=indexed_leads,
                completedAssessments=0, reviewedLeads=0, nativeWrites=0,
                limitations=['Retained text availability does not resolve the cited edition.',
                             'Cue retrieval does not inspect implicit dependencies or prove absence.',
                             'All cases require attributable full-text review before completion.'])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('input', 'coverage', 'leads', 'output'):
        parser.add_argument('--'+name, required=True, type=Path)
    args = parser.parse_args()
    result = prepare_workset(*(json.loads(path.read_text()) for path in (args.input, args.coverage, args.leads)))
    with args.output.open('x') as stream:
        json.dump(result, stream, ensure_ascii=False, indent=2)
    print(json.dumps({k: result[k] for k in ('catalogueCount', 'reviewCaseCount', 'frozenLeadCount',
                                           'endpointEvidenceCounts', 'completedAssessments', 'nativeWrites')}))


if __name__ == '__main__':
    main()

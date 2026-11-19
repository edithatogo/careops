"""Prepare private, source-bound NSQHS action extraction candidates.

Preserves exact layout text and every page. Existing index keys are retained.
This is not normative completeness, a native importer, or a clinical judgement.
"""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import subprocess

from scripts.ppg_source_standards import digest


PATTERN = re.compile(r'(?m)^[^\n\f]{0,45}?\b([1-8]\.\d{2})[ \t]+(?=[A-Z])')


def prepare(pdf_bytes, layout_text, supplements, catalogue):
    source_sha = hashlib.sha256(pdf_bytes).hexdigest()
    if not pdf_bytes.startswith(b'%PDF-'):
        raise ValueError('Original PDF bytes required')
    records = catalogue['records']
    matches = [r for r in records if r['kind'] == 'Capture' and r['data'].get('sha256') == source_sha]
    if len(matches) != 1:
        raise ValueError('One existing EC capture binding required')
    capture = matches[0]
    edition = next((r for r in records if r['key'] == capture['editionKey'] and r['kind'] == 'Edition'), None)
    if edition is None or edition['sourceStatus'] != 'Published' or len(edition['frameworkKeys']) != 1:
        raise ValueError('Published single-framework edition binding required')
    framework = edition['frameworkKeys'][0]
    expected = {}
    for supplement in supplements:
        if supplement['sourceSha256'] != source_sha or supplement['frameworkEditionId'] != framework:
            raise ValueError('Source/index edition mismatch')
        for row in supplement['requirements']:
            if row['code'] in expected:
                raise ValueError('Duplicate index code')
            expected[row['code']] = row
    if not expected or not layout_text.strip():
        raise ValueError('Nonempty action index and layout extraction required')
    hits = list(PATTERN.finditer(layout_text))
    counts = Counter(m[1] for m in hits)
    if set(counts) != set(expected) or any(v != 1 for v in counts.values()):
        raise ValueError('Independent action scan differs from retained index')
    rows = []
    for i, hit in enumerate(hits):
        pin = expected[hit[1]]
        page = layout_text[:hit.start(1)].count('\f') + 1
        if page != pin['pdfPage']:
            raise ValueError('Action page differs from retained index')
        start = hit.start(1)
        end = hits[i+1].start() if i+1 < len(hits) else len(layout_text)
        segment = layout_text[start:end]
        # Keep whole intervening text, including table columns/headings/notes.
        # An inspector must determine normative boundaries; do not silently trim.
        clauses = [dict(localSequence=n+1, publisherLabel=m[1], offset=m.start(),
                        textLine=m[0]) for n, m in enumerate(
            re.finditer(r'(?m)^[ \t]+([a-z])\.[ \t]+[^\n]+', segment))]
        rows.append(dict(RequirementKey=pin['requirementId'], FrameworkKey=framework,
            ParentRequirementKey=pin['parentRequirementId'], publisherCode=pin['code'],
            kind='action', candidateText=segment, candidateTextSha256=hashlib.sha256(segment.encode()).hexdigest(),
            startOffset=start, endOffset=end, pdfPage=page, printedPage=pin['printedPage'],
            subclauseLeads=clauses, source=dict(PublicationKey=capture['publicationKey'],
                EditionKey=capture['editionKey'], CaptureKey=capture['key'], sha256=source_sha,
                locator='PDF page '+str(page)), extractionReviewed=False,
            normativeTextComplete=False, existingSummaryReplacement=False))
    pages = layout_text.split('\f')
    if pages[-1] == '':
        pages.pop()
    return dict(contractVersion=1, kind='nsqhs_action_extraction_candidates',
        catalogueSha256=digest(catalogue), sourceSha256=source_sha,
        layoutSha256=hashlib.sha256(layout_text.encode()).hexdigest(),
        records=rows, pages=[dict(pdfPage=n+1, text=t,
            sha256=hashlib.sha256(t.encode()).hexdigest()) for n,t in enumerate(pages)],
        summary=dict(actionCandidates=len(rows), standardCodes=len({r['publisherCode'].split('.')[0] for r in rows}),
            actionCounts=dict(sorted(Counter(r['publisherCode'].split('.')[0] for r in rows).items())),
            subclauseLeads=sum(len(r['subclauseLeads']) for r in rows), pagesPreserved=len(pages),
            criteriaEnumerated=False, independentNormativeInspection=False,
            fullRequiredCorpusComplete=False, normativeRequirementsComplete=False,
            nativeWrites=0, humanReadiness='unmeasured', accreditationDecision=None),
        holds=['All candidate boundaries, table columns, notes and qualifiers need independent inspection.',
               'Criteria and complete subclause hierarchy are not yet populated.',
               'Advisory/assessment corpus scope and exact-edition binding remain with EC/FS.',
               '151 observed action codes differ from the historical 148 reference; do not force that count.',
               'Existing native action rows and human content must remain unchanged.'])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ['pdf', 'catalogue', 'output']:
        parser.add_argument('--'+name, type=Path, required=True)
    parser.add_argument('--index-dir', type=Path, default=Path('config/review-intelligence'))
    args = parser.parse_args()
    if args.output.exists():
        raise ValueError('Output exists; preserve earlier inspection and human edits')
    pdf_bytes = args.pdf.read_bytes()
    q = subprocess.run(['pdftotext', '-layout', str(args.pdf), '-'], capture_output=True, check=True)
    if args.pdf.read_bytes() != pdf_bytes:
        raise ValueError('Source changed during extraction')
    text = q.stdout.decode('utf-8')
    result = prepare(pdf_bytes, text,
        [json.loads(f.read_text()) for f in sorted(args.index_dir.glob('nsqhs2-standard*-actions-v1.json'))],
        json.loads(args.catalogue.read_text()))
    args.output.mkdir(mode=0o700, parents=True, exist_ok=False)
    for name, value in [('register-candidates.json', result), ('summary.json', result['summary'])]:
        target = args.output / name
        with target.open('x') as stream:
            target.chmod(0o600)
            stream.write(json.dumps(value, ensure_ascii=False, indent=2)+'\n')
    print(json.dumps(result['summary']))


if __name__ == '__main__':
    main()

"""OpenAlex–PubMed exact-PMID public snapshot concordance, without private registries.

This audits historical *candidate discovery sets*, not employment, institutional
publication quality, or provider completeness. Conflicting DOI assertions require
further external verification; differing publication years may reflect date roles.
Pure Python stdlib, aggregate output only (never record-level rows).
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
from pathlib import Path
from .model import identifier

OPENALEX_RE = re.compile(r'https://openalex\.org/W[1-9]\d*\Z')
PMID_RE = re.compile(r'[1-9]\d*\Z')
YEAR_RE = re.compile(r'(?:19|20)\d{2}\Z')
PUBLICATION_YEAR = re.compile(r'\b(?:19|20)\d{2}\b')
PERIODS = {'2010–2017': (2010, 2017), '2018–2025': (2018, 2025)}


def _doi(raw: str) -> str | None:
    return identifier('doi', str(raw or ''))


def _period(year: int, complete_year: int) -> str | None:
    if year > complete_year:
        return f'{year} (provisional)'
    for name, (start, end) in PERIODS.items():
        if start <= year <= end:
            return name
    return None


def audit_records(pubmed_rows: list[dict], openalex_rows: list[dict], *, complete_year: int) -> dict:
    """Compare distinct candidate source records using *only exact, valid PMID*.

    Reject duplicate strong identities rather than counting them more than once.
    DOI equality is lexical after normalisation, not resolution of version aliases.
    """
    if type(complete_year) is not int or not 1900 <= complete_year <= 2100:
        raise ValueError('valid complete-year cutoff required')
    seen_pubmed: dict[str, dict] = {}
    for row in pubmed_rows:
        pmid = str(row.get('pmid', '')).strip()
        if not PMID_RE.fullmatch(pmid) or pmid in seen_pubmed:
            raise ValueError('invalid or duplicate PubMed PMID in source snapshot')
        seen_pubmed[pmid] = row
    oa_ids: set[str] = set()
    oa_pmids: set[str] = set()
    overlap = both = doi_exact = doi_conflicts = doi_unpaired = year_comparable = year_disagree = 0
    oa_without_pmid = oa_unmatched_pmid = provisional = pre_1935 = 0
    by_period: dict[str, dict[str,int]] = {}
    for row in openalex_rows:
        wid = str(row.get('openalex_id','')).strip()
        if not OPENALEX_RE.fullmatch(wid) or wid in oa_ids:
            raise ValueError('invalid or duplicate OpenAlex work ID')
        oa_ids.add(wid)
        raw_year = str(row.get('publication_year','')).strip()
        if not YEAR_RE.fullmatch(raw_year):
            raise ValueError('OpenAlex publication year not a valid integer year')
        year = int(raw_year)
        provisional += year > complete_year
        pre_1935 += year < 1935
        group = _period(year, complete_year)
        if group is not None:
            p = by_period.setdefault(group, {'candidate':0,'pubmed_exact':0})
            p['candidate'] += 1
        pmid = str(row.get('pmid','')).strip()
        if not pmid:
            oa_without_pmid += 1
            continue
        if not PMID_RE.fullmatch(pmid) or pmid in oa_pmids:
            raise ValueError('invalid or duplicate OpenAlex PMID in source snapshot')
        oa_pmids.add(pmid)
        if pmid not in seen_pubmed:
            oa_unmatched_pmid += 1
            continue
        overlap += 1
        if group is not None:by_period[group]['pubmed_exact'] += 1
        other = seen_pubmed[pmid]
        left, right = _doi(row.get('doi', '')), _doi(other.get('doi', ''))
        if left is not None and right is not None:
            both += 1
            if left == right:doi_exact += 1
            else:doi_conflicts += 1
        else:doi_unpaired += 1
        m = PUBLICATION_YEAR.search(str(other.get('pubdate','')))
        if m:
            year_comparable += 1
            year_disagree += int(year != int(m.group(0)))
    return {
        'schema':'careops.public-snapshot-concordance/1',
        'cohort_status':'discovery_candidates_unadjudicated',
        'source_pair':['PubMed affiliation search','OpenAlex union discovery'],
        'pubmed_source_records':len(seen_pubmed),
        'openalex_candidate_records':len(oa_ids),
        'openalex_with_pmid':len(oa_pmids),
        'exact_pmid_overlap':overlap,
        'pubmed_without_openalex_pmid_match':len(seen_pubmed)-overlap,
        'openalex_with_unmatched_pmid':oa_unmatched_pmid,
        'openalex_without_pmid':oa_without_pmid,
        'both_doi_present':both,
        'doi_exact_agreements':doi_exact,
        'doi_conflicts_needing_review':doi_conflicts,
        'doi_unpaired':doi_unpaired,
        'year_comparable':year_comparable,
        'year_disagreements':year_disagree,
        'pre_1935_candidate_records':pre_1935,
        'complete_year_cutoff':complete_year,
        'provisional_openalex_records':provisional,
        'periods':dict(sorted(by_period.items())),
        'identity_adjudication':'human_review_required_for_conflicts' if doi_conflicts else 'not_independently_adjudicated',
        'limitations':[
            'Provider record overlap is not institutional research completeness, a census, or evidence of employment.',
            'Different publication date roles (online/print/index) can disagree across providers; a year difference is not proof of an error.',
            'Different DOI strings may be alternative registered identifiers or versions; never rewrite source assertions without review.',
            'Search aliases can match unrelated historical places; all publications remain provisional candidate records.',
            '2026 and later years are provisional; provider snapshots have retrospective indexing changes.'
        ],
    }


def _csv_rows(path: Path, required: set[str]) -> list[dict]:
    with path.open(encoding='utf-8-sig',newline='') as stream:
        reader = csv.DictReader(stream)
        if not reader.fieldnames or not required.issubset(reader.fieldnames):
            raise ValueError('source CSV lacks expected named columns')
        return list(reader)


def audit_files(pubmed_path: str | Path, openalex_path: str | Path, *, output_path: str | Path,
                complete_year: int = 2025) -> dict:
    pubmed_path,openalex_path = Path(pubmed_path),Path(openalex_path)
    pubmed = _csv_rows(pubmed_path, {'pmid','doi','pubdate'})
    openalex = _csv_rows(openalex_path, {'openalex_id','pmid','doi','publication_year'})
    result = audit_records(pubmed,openalex,complete_year=complete_year)
    result['source_sha256'] = {
        'pubmed':hashlib.sha256(pubmed_path.read_bytes()).hexdigest(),
        'openalex':hashlib.sha256(openalex_path.read_bytes()).hexdigest(),
    }
    output_path = Path(output_path)
    # Exclusive create: no silent replacement of an earlier snapshot audit.
    with output_path.open('x',encoding='utf-8') as stream:
        json.dump(result,stream,ensure_ascii=False,indent=2,allow_nan=False)
        stream.write('\n')
    return result


def main() -> None:
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--pubmed-publications',required=True,type=Path)
    p.add_argument('--openalex-works',required=True,type=Path)
    p.add_argument('--output',required=True,type=Path)
    p.add_argument('--complete-through',type=int,default=2025)
    args=p.parse_args()
    result=audit_files(args.pubmed_publications,args.openalex_works,output_path=args.output,complete_year=args.complete_through)
    print(f"Audited {result['exact_pmid_overlap']} public exact-PMID overlaps; {result['doi_conflicts_needing_review']} DOI disagreement(s) held for review.")


if __name__=='__main__':main()

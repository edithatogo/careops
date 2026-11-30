"""Synthetic acceptance cases for OpenAlex–PubMed external snapshot concordance."""
from __future__ import annotations

import csv
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from research_observatory import public_snapshot_audit as audit


def pub(pmid, doi='', pubdate='2023 Nov'):
    return {'pmid':str(pmid), 'doi':doi, 'pubdate':pubdate, 'title':'Not for export'}


def oa(wid, pmid='', doi='', year='2023', sources='cairns_hospital'):
    return {'openalex_id':'https://openalex.org/W'+str(wid),'pmid':str(pmid),
            'doi':doi,'publication_year':year,'matched_sources':sources,'title':'Not for export'}


class SnapshotAuditTests(unittest.TestCase):
    def test_exact_pmid_overlap_is_not_a_verified_institutional_census(self):
        result=audit.audit_records([pub(12),pub(13)],[oa(1,12),oa(2,14),oa(3)],complete_year=2025)
        self.assertEqual(result['pubmed_source_records'],2)
        self.assertEqual(result['openalex_candidate_records'],3)
        self.assertEqual(result['exact_pmid_overlap'],1)
        self.assertEqual(result['pubmed_without_openalex_pmid_match'],1)
        self.assertEqual(result['openalex_with_unmatched_pmid'],1)
        self.assertEqual(result['openalex_without_pmid'],1)
        self.assertEqual(result['cohort_status'],'discovery_candidates_unadjudicated')
        self.assertNotIn('title',str(result))

    def test_doi_conflict_kept_distinct_not_silently_resolved(self):
        result=audit.audit_records([pub(12,'10.1234/a')],[oa(1,12,'https://doi.org/10.9999/b')],complete_year=2025)
        self.assertEqual(result['both_doi_present'],1)
        self.assertEqual(result['doi_conflicts_needing_review'],1)
        self.assertEqual(result['doi_exact_agreements'],0)
        self.assertEqual(result['identity_adjudication'],'human_review_required_for_conflicts')

    def test_missing_doi_is_not_a_conflict(self):
        result=audit.audit_records([pub(12,'')],[oa(1,12,'https://doi.org/10.1234/a')],complete_year=2025)
        self.assertEqual(result['doi_unpaired'],1)
        self.assertEqual(result['both_doi_present'],0)
        self.assertEqual(result['doi_conflicts_needing_review'],0)

    def test_doi_case_prefix_and_date_ambiguity(self):
        result=audit.audit_records([pub(12,'doi:10.1234/ABC','2022 May')],[oa(1,12,'https://doi.org/10.1234/abc','2023')],complete_year=2025)
        self.assertEqual(result['doi_exact_agreements'],1)
        self.assertEqual(result['year_comparable'],1)
        self.assertEqual(result['year_disagreements'],1)
        self.assertIn('publication date',result['limitations'][1].lower())

    def test_duplicates_fail_closed(self):
        with self.assertRaises(ValueError):audit.audit_records([pub(12),pub(12)],[oa(1)],complete_year=2025)
        with self.assertRaises(ValueError):audit.audit_records([pub(12)],[oa(1),oa(1)],complete_year=2025)
        with self.assertRaises(ValueError):audit.audit_records([pub(12)],[oa(1,12),oa(2,12)],complete_year=2025)

    def test_invalid_identifiers_and_years_fail_closed(self):
        with self.assertRaises(ValueError):audit.audit_records([pub('invalid')],[oa(1)],complete_year=2025)
        with self.assertRaises(ValueError):audit.audit_records([pub(12)],[oa(1,12,year='unknown')],complete_year=2025)
        with self.assertRaises(ValueError):audit.audit_records([pub(12)],[oa(1,12,year='2026')],complete_year=True)

    def test_provisional_period_split_and_snapshot_counts(self):
        result=audit.audit_records([pub(12),pub(13)], [oa(1,12,year='2025'),oa(2,13,year='2026'),oa(3,year='1934')],complete_year=2025)
        self.assertEqual(result['provisional_openalex_records'],1)
        self.assertEqual(result['pre_1935_candidate_records'],1)
        self.assertEqual(result['complete_year_cutoff'],2025)
        self.assertEqual(result['periods']['2026 (provisional)']['candidate'],1)

    def test_csv_roundtrip_outputs_aggregate_without_titles(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td)
            def write(filename,rows):
                path=root/filename
                with path.open('w',encoding='utf8',newline='') as handle:
                    wr=csv.DictWriter(handle,fieldnames=list(rows[0]));wr.writeheader();wr.writerows(rows)
                return path
            p=write('pub.csv',[pub(12,'10.1234/a')]);o=write('oa.csv',[oa(1,12,'10.1234/a')]);target=root/'result.json'
            res=audit.audit_files(p,o,output_path=target,complete_year=2025)
            actual=json.loads(target.read_text());self.assertEqual(actual['doi_exact_agreements'],1)
            self.assertEqual(len(actual['source_sha256']),2)
            self.assertNotIn('Not for export',target.read_text())
            with self.assertRaises(FileExistsError):audit.audit_files(p,o,output_path=target,complete_year=2025)


if __name__=='__main__':unittest.main()

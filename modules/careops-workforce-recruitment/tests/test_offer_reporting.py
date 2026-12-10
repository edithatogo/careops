# SPDX-License-Identifier: Apache-2.0
"""Fictional, detached offer, reporting and recovery scenarios."""
import copy
import csv
import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from prepare_migration import TABLES, SCHEMAS, prepare, reconcile, template
from test_migration import CANDIDATE, APPLICATION, ALLOCATION, NOTE


def key(n):
    return f'00000000-0000-4000-8000-{n:012d}'


class OutputTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name)
        self.scope = dict(Facility='fixture-site', Service='fixture-service', ClinicalYear='2027')
        self.rows = {t: [] for t in TABLES}
        self.rows['candidates'] = [dict(jmow_key=CANDIDATE, IdentityState='Verified')]
        self.rows['applications'] = [dict(jmow_key=APPLICATION, CandidateKey=CANDIDATE, **self.scope,
            RecruitmentStage='Offer drafting', Classification='fixture-grade', ContractStart='2027-01-01', ContractEnd='2027-12-31')]
        self.rows['establishment'] = [dict(jmow_key=key(5), **self.scope, TermRef='term-1',
            StartDate='2027-01-01', EndDate='2027-03-31', ApprovedFteMilli='1000', FundedFteMilli='800',
            ApprovalRef='fixture-establishment-review', EstablishmentState='Approved')]
        self.rows['allocations'] = [dict(jmow_key=ALLOCATION, ApplicationKey=APPLICATION, CandidateKey=CANDIDATE,
            EstablishmentKey=key(5), **self.scope, TermRef='term-1', StartDate='2027-01-01', EndDate='2027-03-31',
            HoursPerFN='40', FullTimeHoursPerFN='80', FteMilli='500', HoursBasisRef='fixture-rule', AllocationState='Reviewed')]
        self.rows['history'] = [dict(jmow_key=NOTE, ApplicationKey=APPLICATION, EventKind='Note',
            EventText='Fictional note\n'+'x'*3000, SourceRef='fixture-note-1')]
        self.rows['clauses'] = [self.clause(6, 'appointment', 'Appointment expenses', 'Fixture\n'+'é'*2000),
                                self.clause(7, 'refund', 'Refund expenses', 'Fixture refund\n'+'x'*1000)]
        self.request = dict(applicationKey=APPLICATION, templateRef='fixture-template', templateEdition='1',
            templateSha256='a'*64, selectionReviewRef='fixture-selection', termsReviewRef='fixture-terms',
            effectiveDate='2027-01-01', clauseKeys=[key(6), key(7)], requiredKinds=['Appointment expenses', 'Refund expenses'])

    def clause(self, n, code, kind, text):
        return dict(jmow_key=key(n), ClauseCode=code, ClauseKind=kind, Edition='1', ClauseText=text,
            EffectiveFrom='2027-01-01', ApprovalRef='fixture-clause-review', ClauseState='Approved',
            ContentDigest=hashlib.sha256(text.encode()).hexdigest())

    def prepare(self):
        manifest = {'version':2, 'scope': {'facility':'fixture-site','service':'fixture-service','year':2027},
                    'sourceVersion':'fixture-v2', 'mappingReviewRef':'fixture-mapping', 'tables':{}}
        for table, rows in self.rows.items():
            path = self.path/(table+'.csv')
            with path.open('w', encoding='utf-8', newline='') as f:
                writer = csv.DictWriter(f, fieldnames=['SourceRecordRef','Disposition','Reason',*SCHEMAS[table]])
                writer.writeheader()
                for i,row in enumerate(rows):
                    writer.writerow({'SourceRecordRef':f'fixture-{table}-{i}','Disposition':'Stage','Reason':'',**row})
            manifest['tables'][table] = {'rows':len(rows), 'sha256':hashlib.sha256(path.read_bytes()).hexdigest()}
        return prepare(self.path,manifest)

    def test_clause_migration_preserves_text_and_unknown_note_dates(self):
        p = self.prepare()
        self.assertEqual(p['status'],'Prepared')
        self.assertEqual(p['records']['clauses'][0]['ClauseText'],self.rows['clauses'][0]['ClauseText'])
        self.assertIsNone(p['records']['history'][0]['OccurredAt'])

    def test_bad_clause_digest_holds_batch(self):
        self.rows['clauses'][0]['ContentDigest']='0'*64
        self.assertEqual(self.prepare()['status'],'Hold')

    def test_overlapping_approved_editions_hold(self):
        self.rows['clauses'].append({**self.rows['clauses'][0],'jmow_key':key(8),'Edition':'2'})
        self.assertEqual(self.prepare()['status'],'Hold')

    def test_duplicate_note_source_holds(self):
        self.rows['history'].append({**self.rows['history'][0],'jmow_key':key(8)})
        self.assertEqual(self.prepare()['status'],'Hold')

    def test_offer_preserves_complete_text_and_is_review_only(self):
        from prepare_outputs import draft_offer
        p=self.prepare(); actual=copy.deepcopy(p['records'])
        result=draft_offer(p,actual,self.request,complete=True)
        self.assertEqual(result['status'],'Review required')
        row=result['offer']
        self.assertEqual(row['AppointmentExpenses'],self.rows['clauses'][0]['ClauseText'])
        self.assertEqual(row['RefundExpenses'],self.rows['clauses'][1]['ClauseText'])
        self.assertIsNone(row['ApprovedAt']); self.assertIsNone(row['IssuedAt'])
        self.assertEqual(result,draft_offer(p,actual,self.request,complete=True))
        changed=draft_offer(p,actual,{**self.request,'templateEdition':'2'},complete=True)
        self.assertNotEqual(changed['offer']['DraftDigest'],row['DraftDigest'])

    def test_offer_missing_required_or_expired_clause_holds(self):
        from prepare_outputs import draft_offer
        p=self.prepare()
        self.assertEqual(draft_offer(p,p['records'],{**self.request,'clauseKeys':[key(6)]},complete=True)['status'],'Hold')
        self.rows['clauses'][1]['EffectiveTo']='2027-01-01'
        p=self.prepare()
        self.assertEqual(draft_offer(p,p['records'],{**self.request,'effectiveDate':'2027-01-02'},complete=True)['status'],'Hold')

    def test_offer_holds_unverified_identity(self):
        from prepare_outputs import draft_offer
        self.rows['candidates'][0]['IdentityState']='Unreviewed'
        p=self.prepare()
        self.assertEqual(draft_offer(p,p['records'],self.request,complete=True)['status'],'Hold')

    def test_report_distinguishes_reviewed_and_approved_fte(self):
        from prepare_outputs import workforce_report
        p=self.prepare()
        result=workforce_report(p,p['records'],'2027-02-01','term-1',complete=True)
        self.assertEqual(result['status'],'Prepared')
        self.assertEqual(result['fteMilli'],{'approved':1000,'funded':800,'reviewedAllocation':500,'approvedLessReviewed':500})
        self.assertEqual(result['pipeline']['Offer drafting'],1)
        self.assertNotIn('actual',result['fteMilli'])
        self.assertNotIn('contracted',result['fteMilli'])

    def test_report_unknown_funding_is_not_zero(self):
        from prepare_outputs import workforce_report
        self.rows['establishment'][0]['FundedFteMilli']=''
        p=self.prepare()
        result=workforce_report(p,p['records'],'2027-02-01','term-1',complete=True)
        self.assertIsNone(result['fteMilli']['funded'])

    def test_report_holds_ambiguous_overlaps_and_unlinked_allocations(self):
        from prepare_outputs import workforce_report
        self.rows['allocations'].append({**self.rows['allocations'][0],'jmow_key':key(9)})
        p=self.prepare()
        self.assertEqual(workforce_report(p,p['records'],'2027-02-01','term-1',complete=True)['status'],'Hold')
        self.rows['allocations'].pop()
        self.rows['allocations'][0]['EstablishmentKey']=''
        p=self.prepare()
        self.assertEqual(workforce_report(p,p['records'],'2027-02-01','term-1',complete=True)['status'],'Hold')

    def test_offer_does_not_promote_draft_clauses(self):
        from prepare_outputs import draft_offer
        self.rows['clauses'][0]['ClauseState']='Draft'
        p=self.prepare()
        self.assertEqual(p['status'],'Prepared')
        self.assertEqual(draft_offer(p,p['records'],self.request,complete=True)['status'],'Hold')

    def test_required_review_and_optional_clause_absence(self):
        from prepare_outputs import draft_offer
        p=self.prepare()
        result=draft_offer(p,p['records'],{**self.request,'clauseKeys':[key(6)],
            'requiredKinds':['Appointment expenses']},complete=True)
        self.assertEqual(result['status'],'Review required')
        self.assertIsNone(result['offer']['RefundExpenses'])
        self.assertEqual(result['clauseSnapshot'][0]['text'],self.rows['clauses'][0]['ClauseText'])
        self.assertEqual(draft_offer(p,p['records'],{**self.request,'termsReviewRef':''},complete=True)['status'],'Hold')

    def test_receipt_scope_and_counts_must_match_manifest_and_ledger(self):
        from prepare_outputs import workforce_report
        p=self.prepare()
        actual=copy.deepcopy(p['records'])
        p['receipt']['scope']['service']='different-service'
        self.assertEqual(reconcile(p,actual,complete=True)['status'],'Hold')
        p=self.prepare()
        p['receipt']['tables']['allocations']['excluded']=3
        self.assertEqual(reconcile(p,actual,complete=True)['status'],'Hold')
        self.assertEqual(workforce_report(p,actual,'2027-02-01','term-1',complete=True)['status'],'Hold')

    def test_legacy_version_one_is_still_reconcilable_but_cannot_draft(self):
        from prepare_outputs import draft_offer
        from prepare_migration import LEGACY_TABLES
        p=self.prepare()
        manifest=copy.deepcopy(p['manifest']); manifest['version']=1
        del manifest['tables']['clauses']
        legacy=prepare(self.path,manifest)
        self.assertEqual(legacy['status'],'Prepared')
        self.assertEqual(set(legacy['records']),set(LEGACY_TABLES))
        # Historical v0.3 packets did not carry manifestVersion/scope/sourceVersion.
        del legacy['manifest']
        for field in ('manifestVersion','scope','sourceVersion'):
            del legacy['receipt'][field]
        self.assertEqual(reconcile(legacy,legacy['records'],complete=True)['status'],'Matched')
        self.assertEqual(draft_offer(legacy,legacy['records'],self.request,complete=True)['status'],'Hold')

    def test_partial_restore_then_exact_replay_and_tamper(self):
        from prepare_outputs import draft_offer, workforce_report
        p=self.prepare()
        # JSON round-trip is a synthetic recovery rehearsal, not a native restore.
        archive=json.loads(json.dumps(p,ensure_ascii=False))
        receiving=copy.deepcopy(archive['records'])
        receiving['history'][0]['EventText']='truncated'
        receiving['allocations']=[]
        self.assertEqual(reconcile(archive,receiving,complete=True)['status'],'Hold')
        self.assertEqual(draft_offer(archive,receiving,self.request,complete=True)['status'],'Hold')
        self.assertEqual(workforce_report(archive,receiving,'2027-02-01','term-1',complete=True)['status'],'Hold')
        receiving['history']=copy.deepcopy(archive['records']['history'])
        receiving['allocations']=copy.deepcopy(archive['records']['allocations'])
        self.assertEqual(reconcile(archive,receiving,complete=True)['status'],'Matched')
        self.assertEqual(draft_offer(archive,receiving,self.request,complete=True)['status'],'Review required')
        archive['ledger']['history'][0]['sourceRef']='modified'
        self.assertEqual(reconcile(archive,receiving,complete=True)['status'],'Hold')


if __name__=='__main__':
    unittest.main()

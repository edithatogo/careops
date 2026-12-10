"""Fictional migration staging tests; no native writes."""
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

CANDIDATE = '00000000-0000-4000-8000-000000000001'
APPLICATION = '00000000-0000-4000-8000-000000000002'
ALLOCATION = '00000000-0000-4000-8000-000000000003'
NOTE = '00000000-0000-4000-8000-000000000004'


class Migration(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name)
        self.rows = {table: [] for table in TABLES}
        self.rows['candidates'] = [dict(jmow_key=CANDIDATE, IdentityState='Unreviewed')]
        self.rows['applications'] = [dict(jmow_key=APPLICATION, CandidateKey=CANDIDATE,
            Facility='fixture-site', Service='fixture-service', ClinicalYear='2027', RecruitmentStage='New')]
        self.rows['allocations'] = [dict(jmow_key=ALLOCATION, ApplicationKey=APPLICATION,
            CandidateKey=CANDIDATE, Facility='fixture-site', Service='fixture-service', ClinicalYear='2027',
            TermRef='term-1', StartDate='2027-01-01', EndDate='2027-03-31', HoursPerFN='40',
            FullTimeHoursPerFN='80', FteMilli='500', HoursBasisRef='fixture-rule', AllocationState='Draft')]
        self.rows['history'] = [dict(jmow_key=NOTE, ApplicationKey=APPLICATION, EventKind='Note',
            EventText='Long fictional text\n' + 'x'*3000, SourceRef='fixture-note')]

    def write(self):
        manifest = {'version': 2, 'scope': {'facility':'fixture-site','service':'fixture-service','year':2027},
                    'sourceVersion': 'fixture-v1', 'mappingReviewRef': 'fixture-review', 'tables': {}}
        for table in TABLES:
            path = self.path / (table + '.csv')
            with path.open('w', encoding='utf-8', newline='') as f:
                writer = csv.DictWriter(f, fieldnames=['SourceRecordRef','Disposition','Reason'] + list(SCHEMAS[table]))
                writer.writeheader()
                for i,row in enumerate(self.rows[table]):
                    writer.writerow({'SourceRecordRef':f'fixture-{table}-{i}', 'Disposition':'Stage','Reason':'',**row})
            manifest['tables'][table] = {'rows': len(self.rows[table]), 'sha256': hashlib.sha256(path.read_bytes()).hexdigest()}
        return manifest

    def test_template_is_empty_unapproved_and_never_overwrites(self):
        dest = self.path/'blank'
        template(dest)
        manifest = json.loads((dest/'manifest.json').read_text())
        self.assertEqual(set(manifest['tables']),set(TABLES))
        self.assertEqual(prepare(dest,manifest)['status'],'Hold')
        for table in TABLES:
            raw = (dest/(table+'.csv')).read_bytes()
            self.assertEqual(hashlib.sha256(raw).hexdigest(),manifest['tables'][table]['sha256'])
            self.assertEqual(manifest['tables'][table]['rows'],0)
        with self.assertRaises(FileExistsError): template(dest)

    def test_replay_and_full_multiline_note(self):
        manifest = self.write()
        result = prepare(self.path, manifest)
        self.assertEqual(result['status'], 'Prepared')
        self.assertEqual(result, prepare(self.path, manifest))
        self.assertEqual(result['records']['history'][0]['EventText'], self.rows['history'][0]['EventText'])
        self.assertIsNone(result['records']['history'][0]['OccurredAt'])
        self.assertEqual(result['receipt']['tables']['allocations']['staged'], 1)
        self.assertEqual(reconcile(result, result['records'], complete=True)['status'], 'Matched')

    def test_fte_mismatch_holds_entire_batch(self):
        self.rows['allocations'][0]['FteMilli'] = '501'
        result = prepare(self.path, self.write())
        self.assertEqual(result['status'], 'Hold')
        self.assertEqual(result['records'], {})

    def test_wrong_candidate_reference_holds(self):
        self.rows['applications'][0]['CandidateKey'] = NOTE
        self.assertEqual(prepare(self.path, self.write())['status'], 'Hold')

    def test_hold_and_exclusion_are_accounted_not_silently_imported(self):
        self.rows['history'][0].update(Disposition='Hold', Reason='fixture-review-needed')
        result = prepare(self.path, self.write())
        self.assertEqual(result['status'], 'Hold')
        self.assertEqual(result['receipt']['tables']['history']['held'], 1)
        self.rows['history'][0].update(Disposition='Exclude', Reason='fixture-exclusion')
        result = prepare(self.path, self.write())
        self.assertEqual(result['status'], 'Prepared')
        self.assertEqual(result['receipt']['tables']['history']['excluded'], 1)
        self.assertEqual(result['records']['history'], [])

    def test_duplicate_and_modified_file_hold(self):
        self.rows['candidates'].append(self.rows['candidates'][0].copy())
        self.assertEqual(prepare(self.path, self.write())['status'], 'Hold')
        self.rows['candidates'].pop()
        manifest = self.write()
        with (self.path/'history.csv').open('a') as f:
            f.write('changed')
        self.assertEqual(prepare(self.path, manifest)['status'], 'Hold')

    def test_readback_reports_missing_extra_and_changed(self):
        result = prepare(self.path, self.write())
        actual = json.loads(json.dumps(result['records']))
        actual['history'][0]['EventText'] = 'truncated'
        actual['allocations'] = []
        actual['candidates'].append({**actual['candidates'][0], 'jmow_key': NOTE, 'Title': NOTE})
        check = reconcile(result, actual, complete=True)
        self.assertEqual(check['status'], 'Hold')
        self.assertEqual(check['tables']['history']['changed'], 1)
        self.assertEqual(check['tables']['allocations']['missing'], 1)
        self.assertEqual(check['tables']['candidates']['extra'], 1)

    def test_invalid_scope_and_inverted_dates_hold(self):
        self.rows['allocations'][0]['Service'] = 'other-service'
        self.assertEqual(prepare(self.path, self.write())['status'], 'Hold')
        self.rows['allocations'][0].update(Service='fixture-service', EndDate='2026-01-01')
        self.assertEqual(prepare(self.path, self.write())['status'], 'Hold')

    def test_readback_missing_field_cannot_match(self):
        result = prepare(self.path, self.write())
        actual = json.loads(json.dumps(result['records']))
        del actual['history'][0]['OccurredAt']
        self.assertEqual(reconcile(result, actual, complete=True)['status'], 'Hold')

    def test_incomplete_readback_cannot_match(self):
        result = prepare(self.path, self.write())
        self.assertEqual(reconcile(result, result['records'], complete=False)['status'], 'Hold')

    def test_manifest_coverage_is_explicit(self):
        manifest = self.write()
        del manifest['tables']['history']
        self.assertEqual(prepare(self.path, manifest)['status'], 'Hold')


if __name__ == '__main__':
    unittest.main()

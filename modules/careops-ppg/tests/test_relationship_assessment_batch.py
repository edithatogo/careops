import copy
import unittest
from tests.test_completed_relationship_assessment import fixture
from scripts.ppg_relationship_assessment_batch import prepare_batch
from scripts.ppg_catalogue_relationships import digest


class AssessmentBatch(unittest.TestCase):
    def inputs(self):
        f = fixture()
        catalogue, relationships = f.pop('catalogue'), f.pop('relationships')
        return catalogue, relationships, [f]

    def test_full_denominator_and_unchanged_resume_are_non_mutating(self):
        args = self.inputs()
        before = copy.deepcopy(args)
        result = prepare_batch(*args)
        self.assertEqual(result['counts'], dict(pending=1, prepared=1, blocked=0))
        self.assertEqual(result, prepare_batch(*args, previous=result))
        self.assertEqual(args, before)
        self.assertEqual(result['nativeCompletionCount'], 0)
        self.assertFalse(result['fullCoverageAchieved'])

    def test_incomplete_review_stays_blocked_and_can_resume_after_actual_review(self):
        args = self.inputs()
        valid = copy.deepcopy(args)
        args[2][0]['packet']['review']['sections'] = []
        result = prepare_batch(*args)
        self.assertEqual(result['counts']['blocked'], 1)
        self.assertEqual(prepare_batch(*valid, previous=result)['counts']['prepared'], 1)

    def test_source_human_edit_and_comparison_drift_refuse_resume(self):
        args = self.inputs()
        previous = prepare_batch(*args)
        args[2][0]['base']['Title'] = 'Human edit'
        with self.assertRaisesRegex(ValueError, 'preimage'):
            prepare_batch(*args, previous=previous)
        args = self.inputs()
        args[0][0]['sourceTitle'] = 'Changed catalogue'
        with self.assertRaisesRegex(ValueError, 'snapshot'):
            prepare_batch(*args, previous=previous)

    def test_tampered_checkpoint_or_duplicate_case_refused(self):
        args = self.inputs()
        previous = prepare_batch(*args)
        next(r for r in previous['rows'] if r['state']=='prepared')['transition']['after']['Title']='Tampered'
        with self.assertRaisesRegex(ValueError, 'integrity seal'):
            prepare_batch(*args, previous=previous)

        previous = prepare_batch(*args)
        row = next(r for r in previous['rows'] if r['state'] == 'prepared')
        row['transition']['after']['Title'] = 'Tampered and resealed'
        row['transitionSHA256'] = digest(row['transition'])
        row['checkpointSHA256'] = digest({k: v for k, v in row.items()
                                          if k != 'checkpointSHA256'})
        previous['checkpointSHA256'] = digest({k: v for k, v in previous.items()
                                               if k != 'checkpointSHA256'})
        with self.assertRaisesRegex(ValueError, 'differs from current validated inputs'):
            prepare_batch(*args, previous=previous)
        args[2].append(copy.deepcopy(args[2][0]))
        with self.assertRaisesRegex(ValueError, 'Unique'):
            prepare_batch(*args)

    def test_unselected_prepared_checkpoint_is_preserved_but_no_longer_prepared(self):
        catalogue, relationships, cases = self.inputs()
        first = prepare_batch(catalogue, relationships, cases)
        prepared = next(row for row in first['rows'] if row['state'] == 'prepared')
        second_case = copy.deepcopy(cases[0])
        second_uid = 'fictional-target'
        second_case['base']['DocumentUID'] = second_uid
        second_case['base']['AssessmentKey'] = 'fictional-completion-second'
        second_case['base']['SourceDocumentId'] = 'FIX-002'
        manifest = __import__('json').loads(second_case['base']['EvidenceManifest'])
        manifest['sources'][0]['documentUID'] = second_uid
        second_case['base']['EvidenceManifest'] = __import__('json').dumps(manifest)
        second_case['packet']['source']['documentUID'] = second_uid
        resumed = prepare_batch(catalogue, relationships, [second_case], previous=first)
        old = next(row for row in resumed['rows'] if row['documentUID'] == cases[0]['base']['DocumentUID'])
        self.assertEqual(old['state'], 'blocked')
        self.assertEqual(old['reason'], 'Prepared checkpoint requires reselection against current inputs')
        self.assertEqual(old['previousPreparedCheckpoint']['inputSHA256'], prepared['inputSHA256'])
        self.assertNotIn('prepared', [row['state'] for row in resumed['rows'] if row['documentUID'] == old['documentUID']])

    def test_unselected_prepared_input_pin_tamper_is_rejected_before_resume(self):
        catalogue, relationships, cases = self.inputs()
        first = prepare_batch(catalogue, relationships, cases)
        prepared = next(row for row in first['rows'] if row['state'] == 'prepared')
        prepared['inputSHA256'] = '0' * 64
        first['checkpointSHA256'] = digest({k: v for k, v in first.items() if k != 'checkpointSHA256'})

        second_case = copy.deepcopy(cases[0])
        second_case['base']['DocumentUID'] = 'fictional-target'
        second_case['base']['AssessmentKey'] = 'fictional-completion-second'
        second_case['base']['SourceDocumentId'] = 'FIX-002'
        manifest = __import__('json').loads(second_case['base']['EvidenceManifest'])
        manifest['sources'][0]['documentUID'] = 'fictional-target'
        second_case['base']['EvidenceManifest'] = __import__('json').dumps(manifest)
        second_case['packet']['source']['documentUID'] = 'fictional-target'
        with self.assertRaisesRegex(ValueError, 'row integrity seal'):
            prepare_batch(catalogue, relationships, [second_case], previous=first)

    def test_blocked_reselection_preserves_original_prepared_checkpoint(self):
        catalogue, relationships, cases = self.inputs()
        first = prepare_batch(catalogue, relationships, cases)
        original = next(row for row in first['rows'] if row['state'] == 'prepared')
        other = copy.deepcopy(cases[0])
        other['base']['DocumentUID'] = 'fictional-target'
        other['base']['AssessmentKey'] = 'fictional-completion-second'
        other['base']['SourceDocumentId'] = 'FIX-002'
        import json
        manifest = json.loads(other['base']['EvidenceManifest'])
        manifest['sources'][0]['documentUID'] = 'fictional-target'
        other['base']['EvidenceManifest'] = json.dumps(manifest)
        other['packet']['source']['documentUID'] = 'fictional-target'
        demoted = prepare_batch(catalogue, relationships, [other], previous=first)
        invalid = copy.deepcopy(cases)
        invalid[0]['packet']['review']['sections'] = []
        blocked = prepare_batch(catalogue, relationships, invalid, previous=demoted)
        row = next(row for row in blocked['rows'] if row['documentUID'] == cases[0]['base']['DocumentUID'])
        self.assertEqual(row['state'], 'blocked')
        self.assertEqual(row['previousPreparedCheckpoint'], original)
        repeated = prepare_batch(catalogue, relationships, invalid, previous=blocked)
        again = next(row for row in repeated['rows'] if row['documentUID'] == cases[0]['base']['DocumentUID'])
        self.assertEqual(again['previousPreparedCheckpoint'], original)

    def test_reselected_prepared_input_pin_is_compared_with_current_inputs(self):
        catalogue, relationships, cases = self.inputs()
        checkpoint = prepare_batch(catalogue, relationships, cases)
        prepared = next(row for row in checkpoint['rows'] if row['state'] == 'prepared')
        prepared['inputSHA256'] = '0' * 64
        prepared['checkpointSHA256'] = digest({k: v for k, v in prepared.items()
                                               if k != 'checkpointSHA256'})
        checkpoint['checkpointSHA256'] = digest({k: v for k, v in checkpoint.items()
                                                 if k != 'checkpointSHA256'})
        with self.assertRaisesRegex(ValueError, 'preimage/review changed'):
            prepare_batch(catalogue, relationships, cases, previous=checkpoint)

    def test_unselected_blocked_reason_and_input_pin_tamper_are_rejected(self):
        catalogue, relationships, cases = self.inputs()
        second_case = copy.deepcopy(cases[0])
        second_case['base']['DocumentUID'] = 'fictional-target'
        second_case['base']['AssessmentKey'] = 'fictional-completion-second'
        second_case['base']['SourceDocumentId'] = 'FIX-002'
        manifest = __import__('json').loads(second_case['base']['EvidenceManifest'])
        manifest['sources'][0]['documentUID'] = 'fictional-target'
        second_case['base']['EvidenceManifest'] = __import__('json').dumps(manifest)
        second_case['packet']['source']['documentUID'] = 'fictional-target'
        second_case['packet']['review']['sections'] = []
        checkpoint = prepare_batch(catalogue, relationships, [cases[0], second_case])

        for field, value in [('reason', 'tampered'), ('inputSHA256', '0' * 64)]:
            with self.subTest(field=field):
                changed = copy.deepcopy(checkpoint)
                blocked = next(row for row in changed['rows'] if row['state'] == 'blocked')
                blocked[field] = value
                changed['checkpointSHA256'] = digest({k: v for k, v in changed.items()
                                                      if k != 'checkpointSHA256'})
                with self.assertRaisesRegex(ValueError, 'row integrity seal'):
                    prepare_batch(catalogue, relationships, [cases[0]], previous=changed)

    def test_tampered_checkpoint_state_is_rejected_even_when_envelope_is_resealed(self):
        catalogue, relationships, cases = self.inputs()
        checkpoint = prepare_batch(catalogue, relationships, cases)
        prepared = next(row for row in checkpoint['rows'] if row['state'] == 'prepared')
        prepared['state'] = 'blocked'
        checkpoint['checkpointSHA256'] = digest({k: v for k, v in checkpoint.items()
                                                  if k != 'checkpointSHA256'})
        with self.assertRaisesRegex(ValueError, 'row state/shape|row integrity seal'):
            prepare_batch(catalogue, relationships, cases, previous=checkpoint)

    def test_unsealed_legacy_checkpoint_is_not_trusted(self):
        catalogue, relationships, cases = self.inputs()
        checkpoint = prepare_batch(catalogue, relationships, cases)
        checkpoint['schemaVersion'] = 1
        checkpoint.pop('checkpointSHA256')
        with self.assertRaisesRegex(ValueError, 'Unsealed legacy checkpoint'):
            prepare_batch(catalogue, relationships, cases, previous=checkpoint)


if __name__ == '__main__':
    unittest.main()

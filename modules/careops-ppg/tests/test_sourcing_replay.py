import copy
import unittest
from scripts.ppg_sourcing_replay import verify


class SourcingReplay(unittest.TestCase):
    def fixture(self):
        flow = dict(name='fictional', properties=dict(state='Stopped', flowFailureAlertSubscribed=False,
                    definition={'actions': {'fictional': {}}}, connectionReferences={}, creator={'id': 'fictional'}))
        old = dict(value=[dict(name='first', properties=dict(status='Succeeded'))])
        new = copy.deepcopy(old)
        new['value'].append(dict(name='second', properties=dict(status='Succeeded')))
        statuses = dict(Probe_stage='Succeeded', Existing_stage='Succeeded', Upload_fixed_source='Skipped',
                        Read_content='Succeeded', Metadata_before='Succeeded', Metadata_after='Succeeded',
                        Report_candidate='Succeeded')
        actions = dict(runName='second', actions=[dict(name=k, properties=dict(status=v)) for k,v in statuses.items()])
        proof = dict(bytes=10, sha256='a'*64, uniqueId='fictional', version='1.0', etag='fictional',
                     sourceEditionKey='fictional', metadataStable=True)
        return [flow, copy.deepcopy(flow), old, new, actions, proof, copy.deepcopy(proof)]

    def test_success_is_bounded_and_non_mutating(self):
        args = self.fixture()
        before = copy.deepcopy(args)
        result = verify(*args)
        self.assertTrue(result['replayVerified'])
        self.assertFalse(result['fullSourcingTrackComplete'])
        self.assertEqual(args, before)

    def test_changed_original_and_duplicate_upload_refused(self):
        args = self.fixture()
        args[-1]['version'] = '2.0'
        with self.assertRaisesRegex(ValueError, 'history changed'):
            verify(*args)
        args = self.fixture()
        args[4]['actions'][2]['properties']['status'] = 'Succeeded'
        with self.assertRaisesRegex(ValueError, 'action state'):
            verify(*args)

    def test_unstopped_flow_alerts_changed_graph_and_partial_history_refused(self):
        for field, value in [('state', 'Started'), ('flowFailureAlertSubscribed', True),
                             ('definition', {})]:
            args = self.fixture()
            args[1]['properties'][field] = value
            with self.subTest(field=field), self.assertRaises(ValueError):
                verify(*args)
        args = self.fixture()
        args[3]['nextLink'] = 'fictional'
        with self.assertRaisesRegex(ValueError, 'Complete'):
            verify(*args)


if __name__ == '__main__':
    unittest.main()

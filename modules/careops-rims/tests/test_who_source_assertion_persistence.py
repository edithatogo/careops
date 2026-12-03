# SPDX-License-Identifier: Apache-2.0
import base64
import copy
import csv
import hashlib
import io
import unittest
from scripts import who_source_assertion_persistence as who


class WHOObservationTests(unittest.TestCase):
    def proof(self):
        stream = io.StringIO(newline='')
        names = ['TrialID', 'Public title'] + ['field' + str(i) for i in range(56)]
        writer = csv.DictWriter(stream, fieldnames=names); writer.writeheader()
        for i in range(13):
            writer.writerow({**dict.fromkeys(names, 'retained value'),
                             'TrialID': 'ACTRN' + str(i).zfill(14) if i < 12 else 'NCT12345678',
                             'Public title': 'Trial ' + str(i)})
        raw = stream.getvalue().encode()
        return {'csv_base64': base64.b64encode(raw).decode(), 'sha256': hashlib.sha256(raw).hexdigest(),
                'manifest': dict(format='rims-who-ictrp-public-export-v1', query='Cairns',
                                 capture_complete=True, csv_wire_bytes_readback_verified=True,
                                 all_registry_records_complete=False, canonical_promotion=False,
                                 portal_trial_count=13, portal_registration_count=14)}

    def test_complete_source_facts_without_confirming_relationships(self):
        proof = self.proof(); facts = who.observations(proof)
        self.assertEqual(len(facts), 13)
        plan = who.prepare(proof, next(iter(facts)))
        write = who.request(plan, None)['write']
        self.assertEqual(write['body']['Title'], 'Trial 0')
        self.assertEqual(write['retries'], 0)
        self.assertEqual(plan['after']['RelatedID'], '')
        self.assertIn('"confirmed_relationship":false', plan['after']['SourceProjectionJSON'])
        self.assertEqual(who.reconcile(plan, {'fields': plan['after']})['outcome'], 'candidate_present')

    def test_replay_preserves_edits_and_refuses_adoption(self):
        proof = self.proof(); plan = who.prepare(proof, next(iter(who.observations(proof))))
        self.assertIsNone(who.request(plan, {'fields': plan['after']})['write'])
        current = copy.deepcopy(plan['after']); current['FullSummary'] = 'Human edit'
        with self.assertRaises(ValueError): who.request(plan, {'fields': current})
        plan['operation'] = 'update'
        with self.assertRaises(ValueError): who.validate(plan)

    def test_reject_hash_coverage_and_forged_field(self):
        proof = self.proof(); wrong = copy.deepcopy(proof); wrong['sha256'] = '0' * 64
        with self.assertRaises(ValueError): who.observations(wrong)
        wrong = copy.deepcopy(proof); wrong['manifest']['all_registry_records_complete'] = True
        with self.assertRaises(ValueError): who.observations(wrong)
        plan = who.prepare(proof, next(iter(who.observations(proof))))
        plan['after']['RelatedID'] = 'confirmed:invented'
        with self.assertRaises(ValueError): who.validate(plan)

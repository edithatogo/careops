import copy
import unittest

from scripts.ppg_rss_recovery_record import make_record, validate_record, MAX_PAYLOAD_BYTES


class RSSRecoveryRecordTests(unittest.TestCase):
    def setUp(self):
        self.payload = '{"items":[{"title":"café"}],"method":"native-FeedItem-canonical-JSON-v1","sourceURL":"https://www.safetyandquality.gov.au/rss.xml"}'
        self.record = make_record(self.payload, 'run_123-CU')

    def test_payload_and_utf8_length_are_bound_to_owner_and_key(self):
        self.assertEqual(self.record['payloadBytes'], len(self.payload.encode('utf-8')))
        self.assertEqual(validate_record(self.record, self.record['snapshotKey'], 'run_123-CU'), self.payload)
        with self.assertRaises(ValueError): validate_record(self.record, self.record['snapshotKey'], 'other')
        with self.assertRaises(ValueError): validate_record(self.record, '0'*64, 'run_123-CU')

    def test_alteration_or_extra_fields_hold(self):
        for field, value in [('contentJSON', self.payload.replace('café', 'other')),
                             ('payloadBytes', 1), ('sourceURL', 'https://other.example'),
                             ('kind', 'other'), ('originRunId', 'other'), ('extra', True)]:
            record = copy.deepcopy(self.record); record[field] = value
            with self.subTest(field=field), self.assertRaises(ValueError):
                validate_record(record, self.record['snapshotKey'], 'run_123-CU')

    def test_scope_and_input_limits_hold(self):
        for content, origin in [('', 'run'), (self.payload, "run'bad"),
                                (self.payload, 'x'*81), ('x'*(MAX_PAYLOAD_BYTES+1), 'run'),
                                (self.payload.replace('rss.xml', 'other.xml'), 'run'),
                                ('[]', 'run'), ('\ud800', 'run')]:
            with self.subTest(origin=origin[:10]), self.assertRaises(ValueError): make_record(content, origin)
        for key in ('A'*64, '../bad', '', 'f'*63):
            with self.subTest(key=key), self.assertRaises(ValueError): validate_record(self.record, key, 'run_123-CU')


if __name__ == '__main__': unittest.main()

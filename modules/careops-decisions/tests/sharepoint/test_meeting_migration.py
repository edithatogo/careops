"""Fictional record migration and default connector boundaries; no tenant calls."""
from copy import deepcopy
import json
from pathlib import Path
import tempfile
import unittest

from scripts.sharepoint_meetings import PROFILE, plan_records, record_key, validate_profile


class MeetingMigrationTests(unittest.TestCase):
    def setUp(self):
        self.schema = {'entities': [{'entity': 'Meeting', 'columns': [
            {'name': 'Title', 'type': 'Text', 'required': True},
            {'name': 'Series', 'type': 'Text', 'references': 'Series'},
            {'name': 'Ready', 'type': 'Boolean'},
            {'name': 'Status', 'type': 'Choice', 'choices': ['Draft', 'Held']}],
            'businessKeys': [{'name': 'meeting_title', 'columns': ['Title']}]},
            {'entity': 'Series', 'columns': [{'name': 'Title', 'type': 'Text'}], 'businessKeys': []}]}
        self.row = {'entity': 'Meeting', 'source': 'old-meeting-store', 'id': 'opaque-ID', 'fields': {'Title': 'Fictional meeting'}}

    def test_default_profile_is_complete_and_standard_only(self):
        profile, schema = validate_profile()
        self.assertEqual(len(profile['flows']), 7)
        self.assertEqual(len(schema['entities']), 22)
        self.assertFalse(profile['nativeQualification'])

    def test_premium_connector_cannot_be_added_to_default(self):
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder)
            for source in PROFILE.glob('*.json'):
                (target / source.name).write_bytes(source.read_bytes())
            path = target / 'planner-sync.json'
            data = json.loads(path.read_text())
            data['flow']['connectorCalls'][0]['connector'] = 'Dataverse'
            path.write_text(json.dumps(data))
            with self.assertRaisesRegex(ValueError, 'Premium'):
                validate_profile(target)

    def test_identity_is_source_and_entity_qualified_and_case_preserving(self):
        key = record_key('one', 'Meeting', 'ID')
        self.assertEqual(key, record_key('one', 'Meeting', 'ID'))
        self.assertNotEqual(key, record_key('two', 'Meeting', 'ID'))
        self.assertNotEqual(key, record_key('one', 'Series', 'ID'))
        self.assertNotEqual(key, record_key('one', 'Meeting', 'id'))

    def test_create_plan_preserves_original_id_and_has_no_writes(self):
        result = plan_records(self.schema, [self.row], [])
        self.assertFalse(result['nativeWrites'])
        self.assertEqual(result['records'][0]['SourceRecordId'], 'opaque-ID')
        self.assertEqual(result['records'][0]['operation'], 'create')

    def target(self):
        return {'entity': 'Meeting', 'RecordKey': record_key(self.row['source'], 'Meeting', self.row['id']),
                'ID': 42, 'ETag': '"3"', 'fields': deepcopy(self.row['fields'])}

    def test_exact_replay_reuses_numeric_destination_and_etag(self):
        result = plan_records(self.schema, [self.row], [self.target()])['records'][0]
        self.assertEqual(result['operation'], 'reuse')
        self.assertEqual(result['destination'], {'ID': 42, 'ETag': '"3"'})

    def test_human_edit_requires_reconciliation_and_is_preserved(self):
        target = self.target()
        target['fields']['Title'] = 'Human correction'
        original = deepcopy(target)
        result = plan_records(self.schema, [self.row], [target])
        self.assertEqual(result['records'][0]['operation'], 'needs-reconciliation')
        self.assertEqual(target, original)

    def test_missing_and_wrong_entity_references_are_refused(self):
        self.row['fields']['Series'] = {'source': 'old', 'entity': 'Series', 'id': 'series-1'}
        with self.assertRaisesRegex(ValueError, 'Unresolved'):
            plan_records(self.schema, [self.row], [])
        self.row['fields']['Series']['entity'] = 'Meeting'
        with self.assertRaisesRegex(ValueError, 'Wrong related'):
            plan_records(self.schema, [self.row], [])

    def test_lookup_resolves_independent_of_source_order(self):
        self.row['fields']['Series'] = {'source': 'old', 'entity': 'Series', 'id': 'series-1'}
        parent = {'source': 'old', 'entity': 'Series', 'id': 'series-1', 'fields': {'Title': 'Fictional series'}}
        result = plan_records(self.schema, [self.row, parent], [])
        self.assertEqual(result['records'][0]['fields']['Series'], result['records'][1]['RecordKey'])

    def test_duplicates_unknown_fields_and_missing_required_are_refused(self):
        for records in ([self.row, self.row], [{**self.row, 'fields': {'Wrong': 'value'}}],
                        [{**self.row, 'fields': {}}]):
            with self.subTest(records=records), self.assertRaises(ValueError):
                plan_records(self.schema, records, [])

    def test_business_key_collision_does_not_create_duplicate_meeting(self):
        with self.assertRaisesRegex(ValueError, 'business key'):
            plan_records(self.schema, [self.row, {**self.row, 'id': 'different-id'}], [])

    def test_wildcard_etag_and_duplicate_destination_refused(self):
        for existing in ([{**self.target(), 'ETag': '*'}], [self.target(), self.target()]):
            with self.subTest(existing=existing), self.assertRaises(ValueError):
                plan_records(self.schema, [self.row], existing)

    def test_types_and_choices_are_not_coerced(self):
        for name, value in [('Ready', 'true'), ('Status', 'Approved')]:
            with self.subTest(name=name), self.assertRaises(ValueError):
                plan_records(self.schema, [{**self.row, 'fields': {**self.row['fields'], name: value}}], [])


if __name__ == '__main__':
    unittest.main()

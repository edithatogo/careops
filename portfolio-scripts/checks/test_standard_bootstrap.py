# Copyright 2026 CareOps contributors. SPDX-License-Identifier: Apache-2.0
"""Fictional bootstrap boundary and preservation checks; no tenant access."""
import copy
import importlib.util
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from defusedxml.ElementTree import fromstring

SCRIPT = Path(__file__).resolve().parents[1] / 'standard_bootstrap.py'
SPEC = importlib.util.spec_from_file_location('standard_bootstrap', SCRIPT)
BOOT = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(BOOT)


class BootstrapTests(unittest.TestCase):
    def test_no_module_means_no_resources_or_tenant_actions(self):
        result = BOOT.compile_plan([])
        self.assertEqual(result['siteScript']['actions'], [])
        self.assertEqual(result['inventory']['resources'], [])
        self.assertEqual(result['plan']['nativeExecution'], 'not-executed')

    def test_docusign_is_an_explicit_standard_selection(self):
        result = BOOT.compile_plan(['careops-approve-docusign'])
        self.assertEqual(result, BOOT.compile_plan(['careops-approve-docusign']))
        self.assertEqual(result['plan']['profile'], 'standard-m365')
        self.assertEqual(result['plan']['nativeExecution'], 'not-executed')
        resources = {r['name']: r for r in result['inventory']['resources']}
        self.assertEqual(set(resources), {'Approve_Agreements', 'Approve_Observations',
                                         'Approve_ReconciliationRuns',
                                         'Approve_AgreementDocuments', 'Approve_RecoverySnapshots'})
        for name, key in [('Approve_Agreements', 'AgreementKey'),
                          ('Approve_Observations', 'ObservationID'),
                          ('Approve_ReconciliationRuns', 'RunKey')]:
            field = next(f for f in resources[name]['fields'] if f['name'] == key)
            self.assertTrue(field['unique'] and field['indexed'] and field['required'])
        for name in ('Approve_AgreementDocuments', 'Approve_RecoverySnapshots'):
            self.assertEqual(resources[name]['templateType'], 101)
        combined = BOOT.compile_plan(['careops-catalogue', 'careops-approve-docusign'])
        self.assertEqual(len(combined['inventory']['resources']), 8)
        self.assertEqual(BOOT.compile_plan([])['inventory']['resources'], [])

    def test_library_must_declare_its_own_module_columns(self):
        manifest = BOOT.read_json(BOOT.ROOT / BOOT.MANIFESTS['careops-approve-docusign'])
        manifest['core']['libraries'][0]['columns'].append('CAT_AssetID')
        with patch.object(BOOT, 'read_json', return_value=manifest):
            with self.assertRaisesRegex(ValueError, 'module-local site column'):
                BOOT.compile_plan(['careops-approve-docusign'])

    def test_catalogue_is_deterministic_and_complete_for_admitted_columns(self):
        first = BOOT.compile_plan(['careops-catalogue'])
        self.assertEqual(first, BOOT.compile_plan(['careops-catalogue']))
        self.assertEqual(set(first['siteScript']), {'$schema', 'actions'})
        self.assertEqual({r['name'] for r in first['inventory']['resources']},
                         {'Catalogue_Datasets', 'Catalogue_Resources', 'Catalogue_Assets'})
        ids = []
        for action in first['siteScript']['actions']:
            self.assertIn(action['verb'], {'createSiteColumnXml', 'createContentType', 'createSPList'})
            if 'schemaXml' in action:
                ids.append(fromstring(action['schemaXml']).get('ID'))
            for sub in action.get('subactions', []):
                self.assertNotIn(sub['verb'], {'deleteSPField', 'removeContentType', 'triggerFlow'})
                if 'schemaXml' in sub:
                    node = fromstring(sub['schemaXml'])
                    ids.append(node.get('ID'))
                    self.assertNotEqual(node.get('Name'), 'Title')
        self.assertEqual(len(ids), len(set(ids)))
        expected = sum(len(r['fields']) for r in first['inventory']['resources']) - 2
        self.assertEqual(len(ids), expected)

    def test_unknown_or_duplicate_module_is_refused(self):
        for modules in (['premium'], ['careops-catalogue', 'careops-catalogue']):
            with self.assertRaises(ValueError):
                BOOT.compile_plan(modules)

    def test_registry_review_storage_is_separate_and_has_replay_keys(self):
        result = BOOT.compile_plan(['careops-registry-review'])
        resources = {row['name']: row for row in result['inventory']['resources']}
        self.assertEqual(set(resources), {'ClinicalRegistryReviewRequests', 'ClinicalRegistryReviewHistory'})
        for resource, key in [('ClinicalRegistryReviewRequests', 'RequestKey'),
                              ('ClinicalRegistryReviewHistory', 'ReviewEventKey')]:
            fields = {row['name']: row for row in resources[resource]['fields']}
            self.assertTrue(fields[key]['required'] and fields[key]['unique'] and fields[key]['indexed'])
        fields = {row['name']: row for row in resources['ClinicalRegistryReviewHistory']['fields']}
        self.assertEqual(fields['ReportLink']['type'], 'URL')
        self.assertFalse(fields['CompletionDate']['required'])
        self.assertEqual(fields['CompletionDate']['dateFormat'], 'DateOnly')
        self.assertEqual(fields['ReportState']['default'], 'unknown')
        self.assertEqual(set(fields['ReviewType']['options']), {'minor', 'major'})
        actions = {row['listName']: row for row in result['siteScript']['actions']}
        views = {row['name']: row for row in actions['ClinicalRegistryReviewHistory']['subactions']
                 if row['verb'] == 'addSPView'}
        self.assertEqual(set(views), {'CareOps metadata', 'Review history', 'Outstanding responses', 'Reports to check'})
        query = fromstring(views['Outstanding responses']['query'])
        self.assertEqual([v.text for v in query.findall('.//Value')], ['pending', 'no_response'])
        self.assertEqual({x.get('Name') for x in query.findall('.//FieldRef')}, {'ResponseState'})
        self.assertEqual(result['plan']['nativeExecution'], 'not-executed')

    def test_research_links_are_a_registry_level_typed_relationship(self):
        result = BOOT.compile_plan(['careops-registry-rims-links'])
        self.assertEqual(len(result['inventory']['resources']), 1)
        resource = result['inventory']['resources'][0]
        self.assertEqual(resource['name'], 'ClinicalRegistryRIMSLinks')
        fields = {row['name']: row for row in resource['fields']}
        self.assertTrue(fields['LinkKey']['required'] and fields['LinkKey']['unique'] and fields['LinkKey']['indexed'])
        self.assertTrue(fields['RegistrySourceID']['required'] and fields['RegistrySourceID']['indexed'])
        self.assertEqual(fields['RIMSItemLink']['type'], 'URL')
        self.assertEqual(fields['SourceLink']['type'], 'URL')
        self.assertEqual(set(fields['SourceKind']['options']), {'dora', 'anzctr'})
        self.assertEqual(set(fields['RecordState']['options']), {'source_reviewed', 'withdrawn'})
        self.assertFalse(any('authoris' in name.lower() or 'approv' in name.lower() for name in fields))
        self.assertEqual(result['plan']['nativeExecution'], 'not-executed')

    def test_observed_identity_type_and_choice_drift_are_refused(self):
        inventory = BOOT.compile_plan(['careops-catalogue'])['inventory']
        BOOT.compile_plan(['careops-catalogue'], existing=copy.deepcopy(inventory))
        for change in ({'id': 'different'}, {'type': 'Note'}, {'required': False}):
            changed = copy.deepcopy(inventory)
            changed['resources'][0]['fields'][0].update(change)
            with self.assertRaises(ValueError):
                BOOT.compile_plan(['careops-catalogue'], existing=changed)
        changed = copy.deepcopy(inventory)
        choice = next(f for f in changed['resources'][0]['fields'] if f['type'] == 'Choice')
        choice['options'].append('unexpected')
        with self.assertRaises(ValueError):
            BOOT.compile_plan(['careops-catalogue'], existing=changed)

    def test_duplicate_native_fields_and_resource_type_drift_are_refused(self):
        changed = BOOT.compile_plan(['careops-catalogue'])['inventory']
        changed['resources'][0]['fields'].append(changed['resources'][0]['fields'][0])
        with self.assertRaises(ValueError):
            BOOT.compile_plan(['careops-catalogue'], existing=changed)

    def test_shared_site_columns_and_content_types_require_readback(self):
        for scope in ('siteColumns', 'contentTypes'):
            inventory = BOOT.compile_plan(['careops-catalogue'])['inventory']
            inventory[scope][0]['id'] = 'conflicting-existing-identity'
            with self.assertRaises(ValueError):
                BOOT.compile_plan(['careops-catalogue'], existing=inventory)
            del inventory[scope]
            with self.assertRaises(ValueError):
                BOOT.compile_plan(['careops-catalogue'], existing=inventory)
        changed = BOOT.compile_plan(['careops-catalogue'])['inventory']
        changed['resources'][0]['templateType'] = 101
        with self.assertRaises(ValueError):
            BOOT.compile_plan(['careops-catalogue'], existing=changed)

    def test_xml_text_is_escaped_and_never_interpreted_as_markup(self):
        row, xml = BOOT.field('example', 'Example', {'name': 'State', 'type': 'Choice',
                              'options': ['a&b', '<Field Name="Injected"/>']}, set())
        parsed = fromstring(xml)
        self.assertEqual(len(list(parsed.iter('Field'))), 1)
        self.assertEqual([x.text for x in parsed.findall('CHOICES/CHOICE')], row['options'])

    def test_invalid_schema_is_not_silently_coerced(self):
        cases = [
            {'name': 'Bad/Name', 'type': 'Text'},
            {'name': 'Good', 'type': 'Lookup'},
            {'name': 'Good', 'type': 'Text', 'required': 'false'},
            {'name': 'Good', 'type': 'Choice', 'options': ['one'], 'default': 'two'},
            {'name': 'Good', 'type': 'Choice', 'options': ['one', 'one']},
            {'name': 'Good', 'type': 'Note', 'unique': True},
            {'name': 'Good', 'type': 'Text', 'dateFormat': 'DateOnly'},
            {'name': 'Good', 'type': 'DateTime', 'dateFormat': 'invented'},
        ]
        for case in cases:
            with self.subTest(case=case), self.assertRaises(ValueError):
                BOOT.field('example', 'Example', case, set())

    def test_duplicate_json_keys_are_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'input.json'
            path.write_text('{"resources": [], "resources": [1]}')
            with self.assertRaises(ValueError):
                BOOT.read_json(path)

    def test_dictionary_is_safe_for_spreadsheet_opening(self):
        inventory = {'resources': [{'name': 'Example', 'fields': [{
            'name': 'Title', 'type': 'Text', 'required': False, 'unique': False,
            'indexed': False, 'options': ['=1+1'], 'default': '+1', 'id': 'fictional'}]}]}
        rendered = BOOT.csv_dictionary(inventory)
        self.assertIn("'=1+1", rendered)
        self.assertIn("'+1", rendered)

    def test_committees_reuses_standard_bootstrap_in_isolation(self):
        result = BOOT.compile_plan(['clinical-hub-core'])
        self.assertEqual(result, BOOT.compile_plan(['clinical-hub-core']))
        inventory = result['inventory']
        self.assertEqual({r['name'] for r in inventory['resources']},
                         {'Committees_Profiles', 'Committees_Meetings',
                          'Committees_Agenda', 'Committees_Papers'})
        self.assertEqual(result['plan']['nativeExecution'], 'not-executed')
        self.assertEqual(result['plan']['selectedModules'], ['clinical-hub-core'])
        self.assertEqual(len(inventory['contentTypes']), 5)
        self.assertTrue(all(r['module'] == 'clinical-hub-core' for r in inventory['resources']))
        self.assertTrue(all(r['templateType'] == 100 for r in inventory['resources'][:3]))
        self.assertEqual(inventory['resources'][3]['templateType'], 101)
        BOOT.compile_plan(['clinical-hub-core'], existing=copy.deepcopy(inventory))
        combined = BOOT.compile_plan(['clinical-hub-core', 'careops-catalogue'])
        self.assertEqual(len(combined['inventory']['resources']), 7)
        self.assertNotIn('Committees_Actions', {r['name'] for r in combined['inventory']['resources']})


if __name__ == '__main__':
    unittest.main()

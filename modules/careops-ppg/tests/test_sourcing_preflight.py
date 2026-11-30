"""Offline refusal cases: do not read auth state or call native services."""
import copy
import unittest
from scripts.ppg_sourcing_preflight import validate


def fixture(api='shared_rss', operation='ListFeedItems'):
    return {'properties': {'definition': {
        'triggers': {'manual': {'type': 'Request', 'kind': 'Button'}},
        'actions': {'Read': {'type': 'OpenApiConnection', 'inputs': {'host': {
            'apiId': '/providers/Microsoft.PowerApps/apis/' + api,
            'connectionName': 'existing', 'operationId': operation}, 'parameters': {}}}}},
        'connectionReferences': {'existing': {'id': '/providers/Microsoft.PowerApps/apis/' + api}}}}


class SourcingPreflight(unittest.TestCase):
    def test_standard_rss_accepted_without_mutating_definition(self):
        flow = fixture(); before = copy.deepcopy(flow)
        self.assertEqual(validate(flow), [])
        self.assertEqual(flow, before)

    def test_premium_ai_and_unknown_connectors_refused(self):
        for api in ('shared_commondataserviceforapps', 'shared_aibuilder', 'shared_copilot', 'custom_api'):
            with self.subTest(api=api):
                self.assertTrue(validate(fixture(api)))

    def test_http_and_indirect_execution_refused_in_nested_branches(self):
        for kind in ('Http', 'HttpWebhook', 'Workflow', 'Function', 'JavaScriptCode'):
            flow = fixture()
            flow['properties']['definition']['actions'] = {'Guard': {'type': 'If', 'actions': {}, 'else': {
                'actions': {'Nested': {'type': 'Switch', 'cases': {'case1': {'actions': {'Unsafe': {'type': kind}}}}}}}}}
            self.assertTrue(validate(flow), kind)

    def test_unused_premium_reference_and_dynamic_connection_refused(self):
        flow = fixture(); flow['properties']['connectionReferences']['unused'] = {'id': 'shared_aibuilder'}
        self.assertTrue(validate(flow))
        flow = fixture(); flow['properties']['definition']['actions']['Read']['inputs']['host']['connectionName'] = '@parameters(\'ref\')'
        self.assertTrue(validate(flow))

    def test_upload_requires_explicit_no_overwrite(self):
        flow = fixture('shared_onedriveforbusiness', 'CopyFile')
        self.assertTrue(validate(flow))
        flow['properties']['definition']['actions']['Read']['inputs']['parameters']['overwrite'] = False
        self.assertEqual(validate(flow), [])

    def test_external_http_via_sharepoint_not_allowlisted(self):
        self.assertTrue(validate(fixture('shared_sharepointonline', 'HttpRequest')))

    def test_automatic_trigger_and_owner_email_refused(self):
        flow = fixture(); flow['properties']['definition']['triggers']['manual'] = {'type': 'Recurrence'}
        self.assertTrue(validate(flow))
        flow = fixture(); flow['properties']['flowFailureAlertSubscribed'] = True
        self.assertTrue(validate(flow))

    def test_missing_and_malformed_definitions_refused(self):
        for flow in ({}, [], {'properties': None}, {'properties': {'definition': {'actions': {'Bad': None}}}}):
            self.assertTrue(validate(flow))

    def test_malformed_connector_and_action_fields_are_refused_without_crashing(self):
        for field in ('connectionName', 'operationId'):
            for value in ([], {}):
                with self.subTest(field=field, value=value):
                    flow = fixture()
                    flow['properties']['definition']['actions']['Read']['inputs']['host'][field] = value
                    self.assertTrue(validate(flow))
        flow = fixture()
        flow['properties']['definition']['actions']['Read']['type'] = []
        self.assertTrue(validate(flow))


if __name__ == '__main__':
    unittest.main()

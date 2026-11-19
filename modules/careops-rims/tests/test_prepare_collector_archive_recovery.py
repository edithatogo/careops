"""Qualification safety boundaries; native receipts remain separate."""
import copy
import unittest

from scripts.prepare_collector_archive_recovery import build, nodes


SITE = 'https://example.sharepoint.com/sites/dev'
REF = {'source': 'Embedded', 'connectionName': 'existing',
       'connectionReferenceLogicalName': 'original_solution_only'}


def read(path):
    return {'type': 'OpenApiConnection', 'runAfter': {}, 'inputs': {
        'host': {'apiId': '/providers/Microsoft.PowerApps/apis/shared_sharepointonline',
                 'connectionName': 'shared_sharepointonline', 'operationId': 'GetFileContentByPath'},
        'parameters': {'dataset': SITE, 'path': path}}}


def cached():
    return {'properties': {'connectionReferences': {'shared_sharepointonline': REF},
        'definition': {'triggers': {'Recurrence': {'type': 'Recurrence'}}, 'actions': {
            'Scope': {'type': 'Compose', 'inputs': {'dois': ['10.example/a']}},
            'Use_cached_snapshot': {'type': 'If', 'expression': True, 'actions': {
                'Read_cached_manifest': read('/Documents/archive/accepted.json'),
                'Replay_complete': {'type': 'Compose', 'inputs': {'provider_requests': 0}}},
                'else': {'actions': {'Provider': {'type': 'Http', 'inputs': {'uri': 'https://example.org'}}}}}}}}}


def workbook():
    return {'properties': {'connectionReferences': {'shared_sharepointonline': REF},
        'definition': {'triggers': {'Recurrence': {'type': 'Recurrence'}}, 'actions': {
            'Run_folder': {'type': 'Compose', 'inputs': 'original'},
            'Create_exclusive_folder': {'type': 'OpenApiConnection', 'inputs': {
                'host': {'apiId': '/providers/Microsoft.PowerApps/apis/shared_sharepointonline',
                         'connectionName': 'shared_sharepointonline', 'operationId': 'HttpRequest'},
                'parameters': {'dataset': SITE}}},
            'Get_source_page': {'type': 'Http', 'runAfter': {'Create_exclusive_folder': ['Succeeded']},
                                'inputs': {'uri': 'https://example.org'}},
            'Parse_page': {'type': 'Compose', 'inputs': "@body('Get_source_page')"},
            'Manifest': {'type': 'Compose', 'inputs': {'format': 'original', 'complete': True}},
            'Verify_manifest': {'type': 'Compose', 'inputs': True},
            'Save_completion': {}, 'Read_completion': {}, 'Verify_completion': {}}}}}


class RecoverySafety(unittest.TestCase):
    def test_cached_qualifier_never_reacquires_or_changes_original(self):
        original = cached()
        before = copy.deepcopy(original)
        result = build(original, 'opencitations-metadata', fault=True)
        self.assertEqual(original, before)
        self.assertEqual(set(result['definition']['triggers']), {'manual'})
        actions = result['definition']['actions']
        fallback = actions['Use_cached_snapshot']['else']['actions']
        self.assertEqual(fallback['Refuse_uncached_acquisition']['inputs']['runStatus'], 'Failed')
        self.assertFalse(any(n.get('type') == 'Http' for _, n in nodes(actions)))
        self.assertNotIn('connectionReferenceLogicalName', result['connectionRefs']['shared_sharepointonline'])
        path = actions['Use_cached_snapshot']['actions']['Read_cached_manifest']['inputs']['parameters']['path']
        self.assertTrue(path.endswith('.deliberately-absent-recovery-test'))

    def test_workbook_completion_is_confined_to_qualification(self):
        original = workbook()
        result = build(original, 'nhmrc', '/Documents/archive/nhmrc-workbooks-run123')
        actions = result['definition']['actions']
        self.assertNotIn('Save_completion', actions)
        self.assertIn('collector-recovery-nhmrc-', actions['Run_folder']['inputs'])
        self.assertEqual(actions['Manifest']['inputs']['format'], 'rims-collector-recovery-qualification-v1')
        self.assertFalse(actions['Manifest']['inputs']['fresh_provider_acquisition'])
        self.assertEqual(actions['Parse_page']['inputs'], "@outputs('Get_source_page')?['body']")
        self.assertEqual(original['properties']['definition']['actions']['Run_folder']['inputs'], 'original')

    def test_unsafe_or_unqualified_inputs_refused_before_native_use(self):
        for path in ('/Documents/../archive/run123', "/Documents/a'/run123", '/outside/run123'):
            with self.assertRaises(ValueError):
                build(workbook(), 'nhmrc', path)
        with self.assertRaises(ValueError):
            build(cached(), 'unknown')
        with self.assertRaises(ValueError):
            build(cached(), 'opencitations-links', fault='false')
        invalid = cached()
        invalid['properties']['connectionReferences']['shared_sharepointonline'] = {'source': 'Invoker'}
        with self.assertRaises(ValueError):
            build(invalid, 'opencitations-links')

    def test_secured_http_replacement_preserves_archive_secrecy(self):
        original = workbook()
        original['properties']['definition']['actions']['Get_source_page']['runtimeConfiguration'] = {
            'secureData': {'properties': ['inputs', 'outputs']}}
        actions = build(original, 'nhmrc', '/Documents/archive/workbooks-run123')['definition']['actions']
        self.assertEqual(actions['Get_source_page']['runtimeConfiguration']['secureData']['properties'], ['inputs'])
        self.assertEqual(actions['Read_archive_Get_source_page']['runtimeConfiguration']['secureData']['properties'], ['inputs', 'outputs'])

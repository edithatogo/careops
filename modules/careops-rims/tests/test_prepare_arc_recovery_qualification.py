"""Safety boundaries for isolated recovery, never native acceptance."""
import copy
import unittest
from scripts.prepare_arc_source_collection import build as collector
from scripts.prepare_arc_recovery_qualification import build, fail_fast_definition


class RecoveryTests(unittest.TestCase):
    def setUp(self):
        self.current = collector('https://example.sharepoint.com/sites/dev',
                                 '/Documents/archive', {
                                     'source': 'Embedded',
                                     'id': '/providers/Microsoft.PowerApps/apis/shared_sharepointonline',
                                     'connectionReferenceLogicalName': 'test_sharepoint',
                                     'connectionName': 'test_connection'})
        self.current['properties']['state'] = 'Started'
        self.manifest = {'run': 'run123', 'format': 'rims-arc-source-commit-v1',
                         'source_id': 'arc-awards-api', 'source_api': 'https://dataportal.arc.gov.au/NCGP/API/grants',
                         'complete_reads': 2, 'source_total': 501, 'page_count': 2,
                         'page_size': 500, 'canonical_opportunity_admission': False,
                         'files': [{'name': f'pass-{r}-page-{p}.json',
                                    'verification': 'exact_base64_stored_content_readback'}
                                   for r in (1, 2) for p in (1, 2)]}
        self.folder = '/Documents/archive/arc-source-run123'

    def test_original_untouched_and_no_provider_requests_or_schedule(self):
        original = copy.deepcopy(self.current)
        candidate = build(self.current, self.folder, self.manifest)
        self.assertEqual(original, self.current)
        self.assertEqual(candidate['state'], 'Stopped')
        self.assertEqual(set(candidate['definition']['triggers']), {'manual'})
        expected_refs = copy.deepcopy(original['properties']['connectionReferences'])
        for ref in expected_refs.values():
            ref.pop('connectionReferenceLogicalName', None)
        self.assertEqual(candidate['connectionRefs'], expected_refs)
        def inspect(node):
            if isinstance(node, dict):
                self.assertNotEqual(node.get('type'), 'Http')
                if node.get('type') == 'OpenApiConnection':
                    self.assertNotIn('authentication', node['inputs'])
                    if node['inputs']['host']['operationId'] == 'CreateFile':
                        self.assertEqual(node['inputs']['parameters']['folderPath'], "@outputs('Run_folder')")
                for child in node.values():
                    inspect(child)
            elif isinstance(node, list):
                for child in node:
                    inspect(child)
        inspect(candidate)
        self.assertIn('/arc-recovery-qualification-', candidate['definition']['actions']['Run_folder']['inputs'])

    def test_fault_occurs_after_first_page_and_recovery_removes_only_fault(self):
        bad = build(self.current, self.folder, self.manifest, fault=True)
        good = build(self.current, self.folder, self.manifest)
        a = bad['definition']['actions']['Two_complete_reads']['actions']['Read_pages']['actions']
        b = good['definition']['actions']['Two_complete_reads']['actions']['Read_pages']['actions']
        self.assertIn("equals(variables('Page'),2)", a['Read_replay_page']['inputs']['parameters']['path'])
        a['Read_replay_page'] = b['Read_replay_page']
        self.assertEqual(a, b)
        self.assertEqual(good['definition']['actions']['Manifest']['inputs']['fresh_provider_acquisition'], False)
        self.assertEqual(good['definition']['actions']['Commit_manifest']['inputs']['parameters']['name'], 'qualification-manifest.json')

    def test_incomplete_wrong_target_empty_and_injection_refused(self):
        for change in ({'files': []}, {'source_total': 0}, {'run': 'other'}, {'page_count': 1}):
            manifest = {**self.manifest, **change}
            with self.assertRaises(ValueError):
                build(self.current, self.folder, manifest)
        with self.assertRaises(ValueError):
            build(self.current, "/Documents/a'/arc-source-run123", self.manifest)

    def test_failure_latch_leaves_original_requests_guards_and_schedule_exact(self):
        original = self.current['properties']['definition']
        repaired = fail_fast_definition(original)
        self.assertEqual(repaired['triggers'], original['triggers'])
        original_pages = original['actions']['Two_complete_reads']['actions']['Read_pages']['actions']
        repaired_pages = repaired['actions']['Two_complete_reads']['actions']['Read_pages']['actions']
        for key, node in original_pages.items():
            self.assertEqual(repaired_pages[key], node)
        self.assertEqual(repaired_pages['Latch_page_failure']['runAfter'],
                         {'Increment_page': ['Failed', 'TimedOut', 'Skipped']})
        self.assertIn("variables('PageFailed')", repaired['actions']['Two_complete_reads']['actions']['Read_pages']['expression'])
        for key in ('Manifest', 'Commit_manifest', 'Read_manifest', 'Verify_manifest'):
            self.assertEqual(repaired['actions'][key], original['actions'][key])
        self.assertEqual(fail_fast_definition(repaired), repaired)

    def test_deployed_unlatched_shape_gains_only_maintained_failure_controls(self):
        fixed = self.current['properties']['definition']
        old = copy.deepcopy(fixed)
        actions = old['actions']
        del actions['Initialize_PageFailed']
        actions['Run_folder']['runAfter'] = {'Initialize_FirstKeys': ['Succeeded']}
        passes = actions['Two_complete_reads']['actions']
        for key in ('Guard_page_entry', 'Latch_set_failure'):
            del passes[key]
        until = passes['Read_pages']
        until['expression'] = "@greater(variables('Page'),variables('Pages'))"
        until['runAfter'] = {'Reset_Keys': ['Succeeded']}
        for key in ('Latch_http_failure', 'Latch_page_failure'):
            del until['actions'][key]
        passes['Guard_complete_set']['inputs'] = passes['Guard_complete_set']['inputs'].replace(
            "not(variables('PageFailed')),", '')
        actions['Guard_manifest_coverage']['inputs'] = (
            "@if(equals(length(variables('Files')),mul(2,variables('Pages'))),"
            "true,json('QGIP_SOURCE_GUARD_FAILED'))")
        self.assertEqual(fail_fast_definition(old), fixed)
        self.assertNotIn('Initialize_PageFailed', old['actions'])

"""Offline graph composition/refusal checks for selected-page acquisition."""
from __future__ import annotations

import copy
import hashlib
import json
import unittest

from scripts.ppg_page_integrated_acquisition import (
    _page_native_projection, _run_after_scope_errors, build, validate,
)
from scripts.ppg_page_link_guard import (
    DOCUMENT_BYTES, DOCUMENT_SHA256, PAGE_URL, selected_page_profile,
)
from tests.test_cloud_observation import canonical, evaluate, fixture, nodes
from tests.test_ppg_page_link_guard import LINKED_URL, REQUESTED_URL, page


def page_for(profile):
    if (profile['expectedBytes'] != DOCUMENT_BYTES
            or profile['expectedSHA256'] != DOCUMENT_SHA256):
        raise ValueError('Test profile must bind the selected PDF pin')
    return selected_page_profile()


def find_action(actions, name):
    if name in actions:
        return actions[name]
    for action in actions.values():
        for child in (action.get('actions', {}), action.get('else', {}).get('actions', {})):
            found = find_action(child, name)
            if found is not None:
                return found
    return None


def matching_fixture():
    profile, runtime, persistence = fixture()
    profile['expectedBytes'] = DOCUMENT_BYTES
    profile['expectedSHA256'] = DOCUMENT_SHA256
    profile['sourceURL'] = LINKED_URL
    profile['allowedOrigins'] = ['https://www.safetyandquality.gov.au']
    binding = persistence['binding']
    binding['requestedSourceURL'] = LINKED_URL
    binding['sha256'] = DOCUMENT_SHA256
    persistence['replayKey'] = hashlib.sha256(canonical(binding).encode()).hexdigest()
    persistence['claimName'] = 'source-replay-' + persistence['replayKey'] + '.json'
    claim = json.loads(persistence['claimJSON'])
    claim['replayKey'] = persistence['replayKey']
    claim['binding'] = binding
    claim['catalogueSourceURL'] = LINKED_URL
    persistence['claimJSON'] = canonical(claim)
    persistence['sourceMetadata']['Size'] = DOCUMENT_BYTES
    persistence['sourceFile']['bytes'] = DOCUMENT_BYTES
    persistence['originalPin']['Length'] = str(DOCUMENT_BYTES)
    persistence['claimPin']['ServerRelativeUrl'] = (
        persistence['folder'] + '/' + persistence['claimName'])
    persistence['claimPin']['Length'] = str(len(persistence['claimJSON'].encode()))
    return profile, runtime, persistence


def mismatching_fixture():
    profile, runtime, persistence = matching_fixture()
    profile['sourceURL'] = REQUESTED_URL
    persistence['binding']['requestedSourceURL'] = REQUESTED_URL
    persistence['replayKey'] = hashlib.sha256(canonical(persistence['binding']).encode()).hexdigest()
    persistence['claimName'] = 'source-replay-' + persistence['replayKey'] + '.json'
    claim = json.loads(persistence['claimJSON'])
    claim['replayKey'] = persistence['replayKey']
    claim['binding'] = persistence['binding']
    persistence['claimJSON'] = canonical(claim)
    persistence['claimPin']['ServerRelativeUrl'] = (
        persistence['folder'] + '/' + persistence['claimName'])
    persistence['claimPin']['Length'] = str(len(persistence['claimJSON'].encode()))
    return profile, runtime, persistence


class PageIntegratedAcquisitionTests(unittest.TestCase):
    def test_staged_copy_etag_is_independent_of_native_source_occurrence_etag(self):
        profile, runtime, persistence = matching_fixture()
        persistence['sourceMetadata']['ETag'] = '"{fictional-independent-stage-etag},1"'
        flow = build(profile, runtime, persistence, page_for(profile))
        actions = flow['properties']['definition']['actions']
        source_version_guard = actions['Page_require_source_file_version']['expression']
        staged_context_guard = find_action(actions, 'Require_context_initial')['expression']
        self.assertIn(persistence['sourceFile']['etag'], source_version_guard)
        stage_etag_check = (
            "equals(body('Read_stage_initial')?['ETag'],"
            "outputs('Report_integrated_candidate')?['metadataAfterHash']?['ETag'])")
        self.assertIn(stage_etag_check, staged_context_guard)
        self.assertNotIn('fictional-independent-stage-etag',
                         staged_context_guard)

    def test_builder_rejects_run_after_dependencies_outside_their_action_scope(self):
        actions = {
            'Parent': {
                'runAfter': {},
                'actions': {'Child': {'runAfter': {'Parent': ['Succeeded']}}},
            },
        }
        self.assertEqual(_run_after_scope_errors(actions),
                         ['actions.Parent.actions.Child.runAfter->Parent'])

    def test_native_projection_preserves_unexpected_authentication_and_alias(self):
        profile, runtime, persistence = matching_fixture()
        flow = build(profile, runtime, persistence, page_for(profile))
        for key, value in (
                ('authentication', {'type': 'FictionalUnexpected'}),
                ('connectionReferenceName', 'fictional-other-connection')):
            with self.subTest(key=key):
                changed = copy.deepcopy(flow)
                inputs = changed['properties']['definition']['actions'][
                    'Page_read_source_file_version']['inputs']
                if key == 'authentication':
                    inputs[key] = value
                else:
                    inputs['host'][key] = value
                self.assertFalse(_page_native_projection(changed) ==
                                 _page_native_projection(flow),
                                 "Unexpected binding changes must survive projection")
                self.assertTrue(validate(changed, profile, runtime, persistence,
                                         page_for(profile)))

    def test_candidate_adds_page_download_read_hash_and_binding_gate(self):
        profile, runtime, persistence = matching_fixture()
        flow = build(profile, runtime, persistence, page_for(profile))
        actions = flow['properties']['definition']['actions']
        self.assertEqual(_run_after_scope_errors(actions), [])
        version_read = actions['Page_read_source_file_version']
        version_hold = actions['Page_require_source_file_version']
        self.assertEqual(version_read['runAfter'], {
            'Init_acquisition_upload_attempted': ['Succeeded']})
        self.assertEqual(version_read['inputs']['host']['operationId'], 'HttpRequest')
        self.assertEqual(version_read['inputs']['parameters']['dataset'],
                         'https://example.sharepoint.com/sites/Fictional')
        self.assertEqual(version_read['inputs']['parameters']['parameters/uri'],
            "_api/web/GetFileById('00000000-0000-4000-8000-000000000003')?"
            '$select=UniqueId,ETag,Length,UIVersionLabel,MajorVersion,MinorVersion,ServerRelativeUrl')
        self.assertEqual(version_read['inputs']['retryPolicy'], {'type': 'none'})
        self.assertEqual(version_hold['runAfter'], {
            'Page_read_source_file_version': ['Succeeded', 'Failed', 'TimedOut']})
        self.assertIn("equals(actions('Page_read_source_file_version')?['status'],'Succeeded')",
                      version_hold['expression'])
        self.assertEqual(version_hold['else']['actions']['Hold_source_file_version_changed']
                         ['inputs']['runError']['code'], 'SourceFilePinChanged')
        self.assertEqual(actions['Init_page_attempts']['runAfter'], {
            'Page_require_source_file_version': ['Succeeded']})
        native_readback = copy.deepcopy(flow)
        native_version_action = native_readback['properties']['definition']['actions'][
            'Page_read_source_file_version']
        native_version_action['inputs']['host'].pop('connectionReferenceName')
        native_version_action['inputs']['authentication'] = "@parameters('$authentication')"
        self.assertEqual(_page_native_projection(native_readback),
                         _page_native_projection(flow))
        self.assertEqual(validate(native_readback, profile, runtime, persistence,
                                  page_for(profile)), [])
        branch = actions['Select_fixed_source']['actions']
        self.assertEqual(actions['Select_fixed_source']['runAfter'],
                         {'Init_page_observation_json': ['Succeeded']})
        self.assertEqual(branch['Profile']['runAfter'],
                         {'Page_require_ready': ['Succeeded']})
        self.assertEqual(validate(flow, profile, runtime, persistence, page_for(profile)), [])
        copy_action = find_action(branch, 'Page_copy_source')
        self.assertEqual(copy_action['inputs']['host']['operationId'], 'CopyFile')
        self.assertEqual(copy_action['inputs']['parameters'], {
            'source': PAGE_URL,
            'destination': profile['stagingRoot'] + '/' + profile['qualificationId'] + '.page.html',
            'overwrite': False,
        })
        self.assertEqual(copy_action['inputs']['retryPolicy'], {'type': 'none'})
        self.assertEqual(find_action(branch, 'Page_poll_for_completion')['limit'],
                         {'count': 12, 'timeout': 'PT2M'})
        self.assertEqual(find_action(branch, 'Page_read_content')['inputs']['host']['operationId'],
                         'GetFileContentByPath')
        self.assertEqual(find_action(branch, 'Page_run_hash')['inputs']['host']['operationId'],
                         'RunScriptProdV2')
        self.assertIn("variables('page_observation_json')",
                      json.dumps(find_action(branch, 'Expected_observation')['inputs']))
        self.assertTrue(all(node.get('inputs', {}).get('retryPolicy') == {'type': 'none'}
                            for node in nodes(flow) if node.get('type') == 'OpenApiConnection'))
        serialized = json.dumps(flow).lower()
        self.assertNotIn('sendemail', serialized)
        self.assertNotIn('shared_office365', serialized)

    def test_exact_link_guard_passes_only_with_pinned_html_and_exact_requested_url(self):
        profile, runtime, persistence = matching_fixture()
        flow = build(profile, runtime, persistence, page_for(profile))
        gate = find_action(flow['properties']['definition']['actions'], 'Page_require_link_binding')
        html = '<main><h1>' + 'National Safety and Quality Health Service Standards' + '</h1>'
        html += '<a href="' + LINKED_URL + '">Download</a></main>'
        digest = page()['expectedPageSHA256']
        hash_result = {'kind': 'ppg-supplied-byte-hash-result-v1',
            'actualBytes': page()['expectedPageBytes'], 'actualSHA256': digest,
            'expectedSHA256': digest, 'integrityMatches': True,
            'sourceProvenanceAuthenticated': False, 'nativeAcquisitionQualified': False}
        self.assertTrue(evaluate(gate['expression'], {},
            {'Page_html': html, 'Page_hash_result': hash_result}))
        for altered in (html.replace(LINKED_URL, LINKED_URL + '?download=1'),
                        html + '<a href="' + LINKED_URL + '">Duplicate</a></main>'):
            self.assertFalse(evaluate(gate['expression'], {},
                {'Page_html': altered, 'Page_hash_result': hash_result}))
        changed_hash = {**hash_result, 'actualSHA256': '0' * 64}
        self.assertFalse(evaluate(gate['expression'], {},
            {'Page_html': html, 'Page_hash_result': changed_hash}))

    def test_current_single_slash_request_holds_after_page_check_without_pdf_route(self):
        profile, runtime, persistence = mismatching_fixture()
        candidate = build(profile, runtime, persistence, page_for(profile))
        gate = find_action(candidate['properties']['definition']['actions'],
                           'Page_require_link_binding')
        html = '<main><h1>National Safety and Quality Health Service Standards</h1>'
        html += '<a href="' + LINKED_URL + '">Download</a></main>'
        digest = page()['expectedPageSHA256']
        hash_result = {'kind': 'ppg-supplied-byte-hash-result-v1',
            'actualBytes': page()['expectedPageBytes'], 'actualSHA256': digest,
            'expectedSHA256': digest, 'integrityMatches': True,
            'sourceProvenanceAuthenticated': False, 'nativeAcquisitionQualified': False}
        self.assertFalse(evaluate(gate['expression'], {},
            {'Page_html': html, 'Page_hash_result': hash_result}))
        self.assertIn("equals('" + LINKED_URL + "','" + profile['sourceURL'] + "')",
                      gate['expression'])
        self.assertEqual(gate['else']['actions']['Page_hold_binding']['inputs']['runStatus'],
                         'Failed')

    def test_builder_refuses_changed_page_document_pins_and_mutates_no_inputs(self):
        profile, runtime, persistence = matching_fixture()
        original = copy.deepcopy((profile, runtime, persistence))
        page_binding = page_for(profile)
        flow = build(profile, runtime, persistence, page_binding)
        self.assertEqual((profile, runtime, persistence), original)
        self.assertEqual(validate(flow, profile, runtime, persistence, page_binding), [])
        for change in ('selectedDocumentBytes', 'selectedDocumentSHA256'):
            bad = page_for(profile)
            bad[change] = 1 if change.endswith('Bytes') else '0' * 64
            with self.subTest(change=change), self.assertRaises(ValueError):
                build(profile, runtime, persistence, bad)
        changed = copy.deepcopy(flow)
        changed['properties']['definition']['actions']['Select_fixed_source']['actions']['Profile']['inputs']['sourceURL'] = 'https://changed.invalid/file.pdf'
        self.assertEqual(validate(changed, profile, runtime, persistence, page_binding),
                         ['page-integrated-definition-or-bindings-differ'])


if __name__ == '__main__':
    unittest.main()

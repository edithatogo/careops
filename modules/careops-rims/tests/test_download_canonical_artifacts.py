"""Fictional transport and artifact safety checks; no native requests."""

import base64
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts import download_canonical_artifacts as artifact

WORKSPACE = '00000000-0000-4000-8000-000000000001'
RESOURCE = '00000000-0000-4000-8000-000000000002'
OPERATION = '00000000-0000-4000-8000-000000000003'
ENDPOINT = f'https://api.fabric.microsoft.com/v1/workspaces/{WORKSPACE}/reports/{RESOURCE}/getDefinition'
POLL = f'https://api.fabric.microsoft.com/v1/operations/{OPERATION}'


class Response:
    def __init__(self, payload=None, location=None):
        self.headers = {'Location': location} if location is not None else {}
        self.payload = json.dumps(payload or {}).encode()

    def __enter__(self):
        return self

    def __exit__(self, *_args):
        return False

    def read(self, size=-1):
        return self.payload[:size] if size >= 0 else self.payload


class ArtifactTransportTests(unittest.TestCase):
    def test_unconfigured_identifiers_refuse_before_token_or_output_access(self):
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / 'private-output'
            with (patch.object(artifact, 'TARGET_DIR', target),
                  patch.object(artifact, 'WS_ID', '{{WORKSPACE_ID}}'),
                  patch.object(artifact, 'get_token') as token):
                with self.assertRaises(ValueError):
                    artifact.main()
                token.assert_not_called()
                self.assertFalse(target.exists())

    def test_unapproved_resource_endpoint_never_receives_a_token(self):
        for endpoint in (
            ENDPOINT.replace('https://', 'http://'),
            ENDPOINT.replace('api.fabric.microsoft.com', 'api.fabric.microsoft.com.evil.example'),
            ENDPOINT.replace('https://', 'https://u@'),
            ENDPOINT + '?query=1',
            ENDPOINT.replace(WORKSPACE, '{{WORKSPACE_ID}}'),
        ):
            with self.subTest(endpoint=endpoint), patch.object(artifact, '_open') as opened:
                with self.assertRaises(ValueError):
                    artifact.trigger_get_definition(endpoint, 'fictional')
                opened.assert_not_called()

    def test_untrusted_operation_location_is_rejected_before_polling(self):
        for location in (None, 'https://evil.example/v1/operations/' + OPERATION,
                         POLL + '?extra=1', POLL + '/result'):
            with self.subTest(location=location), patch.object(artifact, '_open', return_value=Response(location=location)) as opened:
                with self.assertRaises(ValueError):
                    artifact.trigger_get_definition(ENDPOINT, 'fictional')
                self.assertEqual(opened.call_count, 1)

    def test_qualified_poll_uses_only_the_selected_operation_and_result(self):
        with patch.object(artifact, '_open', side_effect=[Response({'status': 'Succeeded'}), Response({'definition': {'parts': []}})]) as opened:
            self.assertEqual(artifact.poll_operation_result(POLL, 'fictional'), {'definition': {'parts': []}})
        self.assertEqual([call.args[0].full_url for call in opened.call_args_list], [POLL, POLL + '/result'])
        self.assertIsNone(artifact._NoRedirect().redirect_request(None, None, 302, '', {}, 'https://evil.example'))


class ArtifactPathTests(unittest.TestCase):
    def test_invalid_paths_or_payloads_fail_before_any_output(self):
        encoded = base64.b64encode(b'fictional').decode()
        bad = ('../outside', '/absolute', 'dir/../outside', 'dir\\outside', 'dir//outside', 'C:outside')
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder).resolve()
            with patch.object(artifact, 'ROOT', root), patch.object(artifact, 'TARGET_DIR', root / 'private'):
                for value in bad:
                    output = root / 'private' / 'revision'
                    with self.subTest(path=value), self.assertRaises(ValueError):
                        artifact.save_definition_parts([{'path': 'good', 'payload': encoded}, {'path': value, 'payload': encoded}], output)
                    self.assertFalse(output.exists())
                for parts in ([{'path': 'one', 'payload': '!'}],
                              [{'path': 'a', 'payload': encoded}, {'path': 'a/b', 'payload': encoded}],
                              [{'path': 'A', 'payload': encoded}, {'path': 'a', 'payload': encoded}]):
                    with self.subTest(parts=parts), self.assertRaises(ValueError):
                        artifact.save_definition_parts(parts, root / 'private' / 'revision')

    def test_valid_parts_preserve_existing_revisions(self):
        encoded = base64.b64encode(b'fictional').decode()
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder).resolve()
            with patch.object(artifact, 'ROOT', root), patch.object(artifact, 'TARGET_DIR', root / 'private'):
                output = root / 'private' / 'revision'
                saved = artifact.save_definition_parts([{'path': 'definition/model.json', 'payload': encoded}], output)
                self.assertEqual(saved, ['private/revision/definition/model.json'])
                target = output / 'definition/model.json'
                self.assertEqual(target.read_bytes(), b'fictional')
                with self.assertRaises(ValueError):
                    artifact.save_definition_parts([{'path': 'other', 'payload': encoded}], output)
                self.assertEqual(target.read_bytes(), b'fictional')


if __name__ == '__main__':
    unittest.main()

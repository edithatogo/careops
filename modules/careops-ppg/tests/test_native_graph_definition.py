"""Safety boundaries for the fictional native graph candidate; no runtime claims."""
import importlib.util
import json
from pathlib import Path
import unittest

spec = importlib.util.spec_from_file_location('graph_candidate', Path(__file__).parents[1] / 'tools/policy-editions/build_native_graph_qualification.py')
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


def walk(actions):
    for name, action in actions.items():
        yield name, action
        yield from walk(action.get('actions', {}))
        yield from walk(action.get('else', {}).get('actions', {}))


class NativeGraphDefinitionTests(unittest.TestCase):
    def setUp(self):
        self.definition = module.build_definition()
        self.actions = dict(walk(self.definition['actions']))

    def test_no_connector_or_external_activation(self):
        self.assertEqual(set(self.definition['triggers']), {'manual'})
        self.assertEqual(self.definition['triggers']['manual']['kind'], 'Button')
        allowed = {'Compose', 'If', 'Terminate', 'ParseJson', 'Select', 'Query',
                   'InitializeVariable', 'SetVariable', 'Until'}
        self.assertLessEqual({a['type'] for a in self.actions.values()}, allowed)
        self.assertEqual(self.definition['parameters']['$connections']['defaultValue'], {})

    def test_both_outputs_preserve_unqualified_authority_and_zero_effects(self):
        for name in ('Native_graph_result', 'Native_graph_hold'):
            output = self.actions[name]['inputs']
            self.assertEqual(output['writesPerformed'], 0)
            for key in ('nativeWriterEnabled', 'controlledPublicationQualified',
                        'nativeSnapshotAuthenticityQualified', 'sourceAcquisitionQualified',
                        'issuedReceiptAuthenticityQualified', 'actorAuthorityQualified'):
                self.assertIs(output[key], False)

    def test_bounded_iteration_and_complete_pin_schema(self):
        loop = self.actions['Remove_acyclic_nodes']
        self.assertEqual(loop['limit'], {'count': 64, 'timeout': 'PT5M'})
        self.assertIn('150000', self.actions['Validate_input']['expression'])
        schema = self.actions['Parse_graph']['inputs']['schema']
        self.assertEqual(set(schema['required']), {'mode', 'nodes', 'relationships', 'proposed', 'snapshot'})
        self.assertLessEqual({'DocumentUID', 'policyEdition', 'resourceReference', 'nativeVersionRef', 'sha256',
                             'FictionalTest', 'downloadedSHA256', 'representationKind', 'issuedReceiptReference'},
                            set(schema['properties']['nodes']['items']['required']))

    def test_refusal_paths_and_deterministic_serialization(self):
        rendered = json.dumps(self.definition, sort_keys=True)
        for code in ('graph:cycle', 'graph:self-link', 'graph:unknown-target',
                     'graph:archive-only-or-unissued', 'graph:duplicate-edge',
                     'graph:ambiguous-identity', 'graph:incomplete-or-changed',
                     'graph:unverified-node', 'graph:capacity-limit'):
            self.assertIn(code, rendered)
        self.assertEqual(rendered, json.dumps(module.build_definition(), sort_keys=True))


if __name__ == '__main__':
    unittest.main()

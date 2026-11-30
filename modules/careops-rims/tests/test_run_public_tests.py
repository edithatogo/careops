# SPDX-License-Identifier: Apache-2.0
import unittest

from scripts.run_public_tests import load_test_module


class PublicTestRunnerTests(unittest.TestCase):
    def test_explicit_capability_skip_is_reported(self):
        class MissingCapability:
            def loadTestsFromName(self, name):
                raise unittest.SkipTest('fictional dependency unavailable')
        case = load_test_module(MissingCapability(), 'fictional_module')
        self.assertEqual(case.countTestCases(), 1)
        result = unittest.TestResult()
        case.run(result)
        self.assertEqual(result.testsRun, 1)
        self.assertEqual([reason for _, reason in result.skipped], ['fictional dependency unavailable'])

    def test_unexplained_skip_and_other_errors_fail(self):
        class Broken:
            def __init__(self, error): self.error = error
            def loadTestsFromName(self, name): raise self.error
        with self.assertRaises(ValueError):
            load_test_module(Broken(unittest.SkipTest('')), 'fictional_module')
        with self.assertRaises(RuntimeError):
            load_test_module(Broken(RuntimeError('broken import')), 'fictional_module')

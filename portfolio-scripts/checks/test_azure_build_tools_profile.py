# SPDX-License-Identifier: Apache-2.0
"""Keep the optional Azure DevOps profile limited to manual offline packaging."""
import copy
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
PREFIX = 'microsoft-IsvExpTools.PowerPlatform-BuildTools.'
PACKAGE = '$(Agent.TempDirectory)/careops-approve-qualification.zip'
SOURCE = 'careops-approve/src/solutions/CareOpsApprove'


def verify(document):
    if set(document) != {'trigger', 'pr', 'pool', 'steps'} or document['trigger'] != 'none' or document['pr'] != 'none' or document['pool'] != {'vmImage': 'windows-latest'}:
        raise ValueError('Manual offline profile only')
    expected = [
        {'checkout': 'self', 'persistCredentials': False, 'submodules': False},
        {'task': PREFIX + 'tool-installer.PowerPlatformToolInstaller@2',
         'inputs': {'DefaultVersion': True, 'AddToolsToPath': True}},
        {'task': PREFIX + 'pack-solution.PowerPlatformPackSolution@2',
         'inputs': {'SolutionSourceFolder': '$(Build.SourcesDirectory)/' + SOURCE,
                    'SolutionOutputFile': PACKAGE, 'SolutionType': 'Unmanaged'}},
        {'task': PREFIX + 'unpack-solution.PowerPlatformUnpackSolution@2',
         'inputs': {'SolutionInputFile': PACKAGE,
                    'SolutionTargetFolder': '$(Agent.TempDirectory)/careops-approve-unpacked',
                    'SolutionType': 'Unmanaged', 'OverwriteFiles': False}},
    ]
    if document['steps'] != expected:
        raise ValueError('Only reviewed checkout and offline pack/unpack steps are allowed')


class BuildToolsProfile(unittest.TestCase):
    def setUp(self):
        self.profile = yaml.safe_load((ROOT / 'portfolio/azure-devops/powerplatform-offline.yml').read_text(encoding='utf-8'))

    def test_source_profile(self):
        verify(self.profile)
        self.assertTrue((ROOT / SOURCE / 'Other/Solution.xml').is_file())

    def test_automatic_trigger_refused(self):
        self.profile['trigger'] = ['main']
        with self.assertRaises(ValueError):
            verify(self.profile)

    def test_native_or_arbitrary_step_refused(self):
        for extra in [{'script': 'echo fixture'}, {'task': PREFIX + 'import-solution.PowerPlatformImportSolution@2'}]:
            with self.subTest(extra=extra):
                value = copy.deepcopy(self.profile)
                value['steps'].append(extra)
                with self.assertRaises(ValueError):
                    verify(value)

    def test_credential_persistence_and_artifact_path_refused(self):
        value = copy.deepcopy(self.profile)
        value['steps'][0]['persistCredentials'] = True
        with self.assertRaises(ValueError):
            verify(value)
        value = copy.deepcopy(self.profile)
        value['steps'][3]['inputs']['SolutionTargetFolder'] = '$(Build.SourcesDirectory)'
        with self.assertRaises(ValueError):
            verify(value)

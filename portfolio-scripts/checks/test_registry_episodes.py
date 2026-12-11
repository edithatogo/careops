# Copyright 2026 CareOps contributors. SPDX-License-Identifier: Apache-2.0
"""Regression coverage for the existing-register route."""
import copy
import csv
import io
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import registry_episodes
import standard_bootstrap as boot


class EpisodeTests(unittest.TestCase):
    def setUp(self):
        self.old = dict(Id=7, RegistryKey='registry-one', ParticipationKey='ended-episode',
                        ScopeKey='scope-one', SiteServiceRef='service-one', ParticipationRole='Contributor',
                        CohortDefinitionRef=None, ParticipationState='Ended', PeriodStart='2023-01-01',
                        PeriodEnd='2023-12-31', PredecessorParticipationKey=None,
                        AgreementEvidenceVersionKey='first-agreement', OData__UIVersionString='1.0')
        self.new = dict(self.old, Id=8, ParticipationKey='return-episode', ScopeKey='scope-two',
                        PeriodStart='2025-01-01', PeriodEnd=None, ParticipationState='Participating',
                        PredecessorParticipationKey='ended-episode', AgreementEvidenceVersionKey='new-agreement')
        self.snapshot = dict(webId='site', at='2026-08-01', registries={
            'meta': {'ItemCount': 1, 'Id': 'registry-list'},
            'records': [{'RegistryKey': 'registry-one', 'Id': 42, 'OData__UIVersionString': '1.0'}]},
            episodes={'meta': {'Id': 'episode-list', 'ItemCount': 2}, 'records': [self.new, self.old]})
        self.bindings = dict(webId='site', episodeListId='episode-list', bindings=[{
            **{k: episode[k] for k in ('RegistryKey', 'ParticipationKey', 'ScopeKey', 'OData__UIVersionString')},
            'EvidenceReference': 'mapping-review', 'RegistrySourceID': 'one', 'FacilityCode': '001',
            'ServiceCode': 'rehab'} for episode in (self.new, self.old)])

    def test_rejoin_keeps_both_editions_and_only_explicitly_mapped_keys(self):
        result = registry_episodes.reconcile(self.snapshot)
        self.assertEqual(result['lineages'], {'ended-episode': ['ended-episode', 'return-episode']})
        self.assertEqual(result['recordedParticipatingEpisodeKeys'], ['return-episode'])
        self.assertEqual(len(result['unmappedEpisodeKeys']), 2)
        self.assertEqual(result['mappedRelationships'], {})
        mapped = registry_episodes.reconcile(self.snapshot, self.bindings)
        self.assertEqual(mapped['mappedRelationships'], {'one|001|rehab': ['ended-episode', 'return-episode']})
        self.assertEqual([r['AgreementEvidenceVersionKey'] for r in mapped['episodes']],
                         ['first-agreement', 'new-agreement'])

    def test_same_service_without_a_predecessor_stays_separate(self):
        self.new['PredecessorParticipationKey'] = None
        self.assertEqual(len(registry_episodes.reconcile(self.snapshot)['lineages']), 2)

    def test_invalid_join_and_stale_mapping_refused(self):
        for field, value in [('ParticipationKey', 'ended-episode'), ('RegistryKey', 'unknown'),
                             ('PredecessorParticipationKey', 'absent'), ('PredecessorParticipationKey', 'return-episode')]:
            with self.subTest(field=field, value=value), self.assertRaises(ValueError):
                sample = copy.deepcopy(self.snapshot)
                sample['episodes']['records'][0][field] = value
                registry_episodes.reconcile(sample)
        for field, value in [('ScopeKey', 'wrong-scope'), ('OData__UIVersionString', '2.0')]:
            binding = copy.deepcopy(self.bindings)
            binding['bindings'][0][field] = value
            with self.subTest(field=field), self.assertRaises(ValueError):
                registry_episodes.reconcile(self.snapshot, binding)
        self.bindings['episodeListId'] = 'another-list'
        with self.assertRaises(ValueError):
            registry_episodes.reconcile(self.snapshot, self.bindings)

    def test_existing_episode_fields_block_provisioning_under_another_title(self):
        native = {'schemaVersion': 1, 'siteColumns': [], 'contentTypes': [], 'resources': [{
            'name': 'Locally named register', 'fields': [{'name': key} for key in
                ('RegistryKey', 'ParticipationKey', 'ScopeKey', 'PredecessorParticipationKey')]}]}
        with self.assertRaisesRegex(ValueError, 'Existing episode register'):
            boot.compile_plan(['careops-registry-participation'], existing=native)
        boot.compile_plan(['careops-catalogue'], existing=native)

    def test_spreadsheet_controls_apply_to_headers_and_all_exported_cells(self):
        output = io.StringIO(newline='')
        boot.write_literal_csv(output, ['=header', 'ordinary'], [
            ['\ufeff +2', '\tquoted,text'], ['normal', -2], [None, '  @ref']])
        output.seek(0)
        self.assertEqual(list(csv.reader(output)), [["'=header", 'ordinary'],
            ["'\ufeff +2", "'\tquoted,text"], ['normal', '-2'], ['', "'  @ref"]])

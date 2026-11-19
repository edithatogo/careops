import copy
import json
from pathlib import Path
import unittest

from scripts.ppg_accreditation_refinements import validate_refinements


class AccreditationRefinementsTests(unittest.TestCase):
    def setUp(self):
        self.graph = json.loads(Path(
            'tests/fixtures/accreditation/minimal-graph.json').read_text())
        self.package = json.loads(Path(
            'tests/fixtures/accreditation/evidence-refinements.json').read_text())
        self.graph['scopes'].extend([
            {'ScopeKey': 'scope-org', 'ParentScopeKey': None},
            {'ScopeKey': 'service-a', 'ParentScopeKey': 'scope-org'},
            {'ScopeKey': 'service-b', 'ParentScopeKey': 'scope-org'},
        ])
        self.graph['contexts'][0]['ScopeKeys'].extend(
            ['scope-org', 'service-a', 'service-b'])
        for row in self.graph['evidenceVersions']:
            row['SourceScopeKey'] = 'scope-org'
        self.graph['evidenceVersions'].append({
            'EvidenceVersionKey': 'fixture:evidence:local-process',
            'EvidenceKey': 'fixture:evidence:local-process',
            'sourceSystem': 'fictional-service-process',
            'sourceKey': 'fixture-local-process', 'sourceVersion': '1',
            'accessClass': 'fictional', 'SourceScopeKey': 'scope-org',
        })
        for key, requirement, scope, version in [
                ('map-service-a', 'fixture-action', 'service-a', 'ev1'),
                ('map-service-b', 'fixture-action', 'service-b', 'ev1'),
                ('map-service-b-clause', 'fixture-clause', 'service-b', 'ev3')]:
            self.graph['mappings'].append({
                'MappingKey': key, 'RequirementKey': requirement,
                'ReviewContextKey': 'ctx1', 'ScopeKey': scope,
                'EvidenceVersionKey': version,
                'rationale': 'Fictional explicit target-scope mapping.',
                'locator': 'fictional locator', 'period': 'fictional-period',
                'reviewState': 'proposed', 'establishesCompliance': False,
            })

    def test_contract_records_provenance_currency_unknown_owner_and_explicit_scope_reuse(self):
        original_graph = copy.deepcopy(self.graph)
        original_package = copy.deepcopy(self.package)
        result = validate_refinements(self.package, self.graph, '2026-10-26')
        self.assertEqual(result['counts'], {
            'expectations': 2, 'responsibilities': 4,
            'evidenceReviews': 2, 'scopeReuse': 3,
        })
        self.assertEqual(result['reviewDueCount'], 1)
        self.assertFalse(result['reviewDueChangesOutcome'])
        self.assertFalse(result['scopeInheritance'])
        self.assertEqual(self.graph, original_graph)
        self.assertEqual(self.package, original_package)
        self.assertFalse(self.package['expectations'][0]['PublisherObligation'])
        self.assertEqual(
            {row['Decision'] for row in self.package['scopeReuse']},
            {'applicable', 'supplementary-evidence-needed', 'unknown'},
        )

    def test_official_guidance_cannot_be_promoted_to_publisher_obligation(self):
        self.package['expectations'][0]['PublisherObligation'] = True
        with self.assertRaisesRegex(ValueError, 'publisher obligation'):
            validate_refinements(self.package, self.graph, '2026-10-26')

    def test_synthetic_expectation_has_explicit_nonoperational_record_nature(self):
        row = copy.deepcopy(self.package['expectations'][1])
        row.update({
            'ExpectationKey': 'fixture:expectation:synthetic:action',
            'ExpectationVersionKey': 'fixture:expectation:synthetic:action:v1',
            'Provenance': 'local-expectation',
            'RecordNature': 'synthetic-fixture',
            'SourceKind': 'SyntheticFixture',
            'Source': None,
            'PublisherObligation': False,
            'AuthorIdentityRef': 'synthetic:fixture-builder',
        })
        self.package['expectations'].append(row)
        result = validate_refinements(self.package, self.graph, '2026-10-26')
        self.assertEqual(result['counts']['expectations'], 3)

        row['SourceKind'] = 'SharePointItem'
        with self.assertRaisesRegex(ValueError, 'local fixture provenance'):
            validate_refinements(self.package, self.graph, '2026-10-26')

    def test_synthetic_expectation_is_confined_to_fixture_only_packages(self):
        row = copy.deepcopy(self.package['expectations'][1])
        row.update({
            'ExpectationKey': 'fixture:expectation:synthetic:action',
            'ExpectationVersionKey': 'fixture:expectation:synthetic:action:v1',
            'Provenance': 'local-expectation',
            'RecordNature': 'synthetic-fixture',
            'SourceKind': 'SyntheticFixture',
            'Source': None,
            'PublisherObligation': False,
        })
        self.package['expectations'] = [row]
        self.package.update({
            'fixtureOnly': False,
            'responsibilities': [],
            'evidenceReviews': [],
            'scopeReuse': [],
        })
        with self.assertRaisesRegex(ValueError, 'local fixture provenance'):
            validate_refinements(self.package, self.graph, '2026-10-26')

    def test_fixture_only_marker_must_be_a_boolean(self):
        for value in ('false', 1, None):
            with self.subTest(value=value):
                self.package['fixtureOnly'] = value
                with self.assertRaisesRegex(ValueError, 'fixtureOnly must be a boolean'):
                    validate_refinements(self.package, self.graph, '2026-10-26')

    def test_local_expectation_cannot_claim_publisher_source(self):
        self.package['expectations'][1]['Source'] = copy.deepcopy(
            self.package['expectations'][0]['Source'])
        with self.assertRaisesRegex(ValueError, 'masquerade'):
            validate_refinements(self.package, self.graph, '2026-10-26')

    def test_changed_local_expectation_adds_nonoverlapping_version_and_preserves_prior(self):
        old = self.package['expectations'][1]
        old['EffectiveTo'] = '2026-06-30'
        new = copy.deepcopy(old)
        new.update({
            'ExpectationVersionKey': 'fixture:expectation:local:action:v2',
            'EffectiveFrom': '2026-07-01',
            'EffectiveTo': None,
            'SupersedesVersionKey': old['ExpectationVersionKey'],
            'Title': 'Updated fictional local review prompt',
            'Rationale': 'A later local revision; the earlier version remains retained.',
        })
        self.package['expectations'].append(new)
        frozen_old = copy.deepcopy(old)

        result = validate_refinements(self.package, self.graph, '2026-10-26')

        self.assertEqual(result['counts']['expectations'], 3)
        self.assertEqual(old, frozen_old)
        self.assertEqual(self.package['expectations'][1], frozen_old)

    def test_duplicate_or_overlapping_expectation_versions_refused(self):
        old = self.package['expectations'][1]
        duplicate = copy.deepcopy(old)
        duplicate['Title'] = 'Duplicate version identity'
        self.package['expectations'].append(duplicate)
        with self.assertRaisesRegex(ValueError, 'Duplicate expectation version key'):
            validate_refinements(self.package, self.graph, '2026-10-26')
        self.package['expectations'].pop()
        overlap = copy.deepcopy(old)
        overlap.update({
            'ExpectationVersionKey': 'fixture:expectation:local:action:v2',
            'SupersedesVersionKey': old['ExpectationVersionKey'],
            'Title': 'Overlapping local revision',
        })
        self.package['expectations'].append(overlap)
        with self.assertRaisesRegex(ValueError, 'Overlapping expectation versions'):
            validate_refinements(self.package, self.graph, '2026-10-26')

    def test_expectation_version_chain_cannot_skip_prior_version_or_change_identity(self):
        old = self.package['expectations'][1]
        old['EffectiveTo'] = '2026-06-30'
        middle = copy.deepcopy(old)
        middle.update({
            'ExpectationVersionKey': 'fixture:expectation:local:action:v2',
            'EffectiveFrom': '2026-07-01', 'EffectiveTo': '2026-09-30',
            'SupersedesVersionKey': old['ExpectationVersionKey'],
        })
        latest = copy.deepcopy(middle)
        latest.update({
            'ExpectationVersionKey': 'fixture:expectation:local:action:v3',
            'EffectiveFrom': '2026-10-01', 'EffectiveTo': None,
            'SupersedesVersionKey': middle['ExpectationVersionKey'],
        })
        self.package['expectations'].extend([middle, latest])
        validate_refinements(self.package, self.graph, '2026-10-26')
        latest['SupersedesVersionKey'] = old['ExpectationVersionKey']
        with self.assertRaisesRegex(ValueError, 'history gap'):
            validate_refinements(self.package, self.graph, '2026-10-26')
        latest['SupersedesVersionKey'] = middle['ExpectationVersionKey']
        latest['ScopeKey'] = 'service-b'
        with self.assertRaisesRegex(ValueError, 'identity changed'):
            validate_refinements(self.package, self.graph, '2026-10-26')

    def test_source_edition_must_match_requirement(self):
        self.package['expectations'][0]['Source']['EditionKey'] = 'other-edition'
        with self.assertRaisesRegex(ValueError, 'edition mismatch'):
            validate_refinements(self.package, self.graph, '2026-10-26')

    def test_review_due_is_a_cue_and_never_changes_sufficiency(self):
        before = copy.deepcopy(self.package['evidenceReviews'][0])
        result = validate_refinements(self.package, self.graph, '2026-10-26')
        self.assertEqual(self.package['evidenceReviews'][0], before)
        self.assertEqual(self.package['evidenceReviews'][0]['Sufficiency'], 'not-assessed')
        self.assertEqual(result['reviewDueCount'], 1)

    def test_observation_period_review_by_and_limitation_are_required(self):
        row = self.package['evidenceReviews'][0]
        row['ObservationEnd'] = '2026-02-28'
        with self.assertRaisesRegex(ValueError, 'Invalid observation period'):
            validate_refinements(self.package, self.graph, '2026-10-26')
        row['ObservationEnd'] = '2026-03-31'
        row['Limitations'] = []
        with self.assertRaisesRegex(ValueError, 'limitations'):
            validate_refinements(self.package, self.graph, '2026-10-26')

    def test_limitation_and_supplementary_evidence_lists_require_valid_entries(self):
        self.package['evidenceReviews'][0]['Limitations'] = ['   ']
        with self.assertRaisesRegex(ValueError, 'limitations'):
            validate_refinements(self.package, self.graph, '2026-10-26')
        self.package['evidenceReviews'][0]['Limitations'] = ['Explicit fixture limitation.']

        reuse = self.package['scopeReuse'][1]
        for malformed in ('fixture:evidence:local-process', ['  '],
                          ['fixture:evidence:local-process',
                           'fixture:evidence:local-process']):
            with self.subTest(malformed=malformed):
                reuse['SupplementaryEvidenceKeys'] = malformed
                with self.assertRaisesRegex(ValueError, 'Supplementary evidence'):
                    validate_refinements(self.package, self.graph, '2026-10-26')

    def test_malformed_nested_source_object_is_a_contract_error(self):
        self.package['expectations'][0]['Source'] = ['not', 'an', 'object']
        with self.assertRaisesRegex(ValueError, 'Record must be an object'):
            validate_refinements(self.package, self.graph, '2026-10-26')

    def test_assigned_operational_identity_requires_exact_resolution(self):
        self.package['fixtureOnly'] = False
        with self.assertRaisesRegex(ValueError, 'not verified'):
            validate_refinements(self.package, self.graph, '2026-10-26')
        self.package['expectations'][1]['AuthorIdentityVerified'] = True
        self.package['responsibilities'][0]['IdentityVerified'] = True
        self.package['responsibilities'][1]['IdentityVerified'] = True
        self.package['responsibilities'][2]['IdentityVerified'] = True
        self.package['evidenceReviews'][1]['ActorVerified'] = True
        for row in self.package['scopeReuse']:
            if row['Decision'] != 'unknown':
                row['ActorVerified'] = True
        self.assertEqual(
            validate_refinements(self.package, self.graph, '2026-10-26')['nativeWrites'], 0)

    def test_unknown_owner_has_reason_and_no_fabricated_identity(self):
        row = self.package['responsibilities'][3]
        del row['UnknownReason']
        with self.assertRaisesRegex(ValueError, 'Missing required text'):
            validate_refinements(self.package, self.graph, '2026-10-26')
        row['UnknownReason'] = 'Still unknown.'
        row['IdentityRef'] = 'invented-person'
        with self.assertRaisesRegex(ValueError, 'cannot carry an identity'):
            validate_refinements(self.package, self.graph, '2026-10-26')

    def test_scope_reuse_requires_explicit_destination_mapping_and_no_inheritance(self):
        row = self.package['scopeReuse'][0]
        row['MappingKey'] = 'map1'
        with self.assertRaisesRegex(ValueError, 'explicitly target'):
            validate_refinements(self.package, self.graph, '2026-10-26')
        row['MappingKey'] = 'map-service-a'
        row['AutoInherited'] = True
        with self.assertRaisesRegex(ValueError, 'cannot be automatic'):
            validate_refinements(self.package, self.graph, '2026-10-26')

    def test_scope_reuse_source_and_target_must_match_exact_versioned_mapping(self):
        row = self.package['scopeReuse'][0]
        row['EvidenceVersionKey'] = 'ev3'
        with self.assertRaisesRegex(ValueError, 'mapping identity mismatch'):
            validate_refinements(self.package, self.graph, '2026-10-26')
        row['EvidenceVersionKey'] = 'ev1'
        row['SourceScopeKey'] = 'service-b'
        with self.assertRaisesRegex(ValueError, 'source scope mismatch'):
            validate_refinements(self.package, self.graph, '2026-10-26')

    def test_supplementary_evidence_and_human_judgement_require_traceable_references(self):
        row = self.package['scopeReuse'][1]
        row['SupplementaryEvidenceKeys'] = []
        with self.assertRaisesRegex(ValueError, 'Supplementary evidence'):
            validate_refinements(self.package, self.graph, '2026-10-26')
        row['SupplementaryEvidenceKeys'] = ['fixture:evidence:local-process']
        del self.package['evidenceReviews'][1]['DecisionRef']
        with self.assertRaisesRegex(ValueError, 'Missing required text'):
            validate_refinements(self.package, self.graph, '2026-10-26')

    def test_supplementary_evidence_requires_known_version_distinct_from_mapped_version(self):
        reuse = self.package['scopeReuse'][1]
        for keys in (['missing-version'], ['ev1']):
            with self.subTest(keys=keys):
                reuse['SupplementaryEvidenceKeys'] = keys
                with self.assertRaisesRegex(ValueError, 'Supplementary evidence'):
                    validate_refinements(self.package, self.graph, '2026-10-26')
        reuse['SupplementaryEvidenceKeys'] = ['fixture:evidence:local-process']
        self.assertEqual(validate_refinements(
            self.package, self.graph, '2026-10-26')['counts']['scopeReuse'], 3)

    def test_overlapping_accountable_owners_and_unsafe_migration_refused(self):
        owner = copy.deepcopy(self.package['responsibilities'][0])
        owner['ResponsibilityKey'] = 'fixture:responsibility:overlap'
        self.package['responsibilities'].append(owner)
        with self.assertRaisesRegex(ValueError, 'Overlapping accountable owners'):
            validate_refinements(self.package, self.graph, '2026-10-26')
        self.package['responsibilities'].pop()
        unknown = copy.deepcopy(self.package['responsibilities'][3])
        unknown['ResponsibilityKey'] = 'fixture:responsibility:unknown-overlap'
        unknown['RequirementKey'] = 'fixture-action'
        unknown['ScopeKey'] = 'service-a'
        self.package['responsibilities'].append(unknown)
        with self.assertRaisesRegex(ValueError, 'Overlapping accountable owners'):
            validate_refinements(self.package, self.graph, '2026-10-26')
        self.package['responsibilities'].pop()
        self.package['migration']['rewriteExistingRecords'] = True
        with self.assertRaisesRegex(ValueError, 'Unsafe migration'):
            validate_refinements(self.package, self.graph, '2026-10-26')

    def test_v2_guidance_keeps_its_own_edition_and_explicit_framework_binding(self):
        package=json.loads(Path('tests/fixtures/accreditation/evidence-refinements-v2.json').read_text())
        before=copy.deepcopy(package)
        result=validate_refinements(package,self.graph,'2026-10-26')
        self.assertEqual(result['contractVersion'],2)
        self.assertFalse(result['actorAuthorityVerified'])
        self.assertEqual(package,before)
        source=package['expectations'][0]['Source']
        source['EditionKey']=None;source['EditionState']='unknown'
        validate_refinements(package,self.graph,'2026-10-26')
        del source['EditionKey']
        with self.assertRaisesRegex(ValueError,'EditionKey must be explicit'):
            validate_refinements(package,self.graph,'2026-10-26')
        source['EditionKey']=None
        source['EditionState']='inferred'
        with self.assertRaisesRegex(ValueError,'Unknown guidance edition'):
            validate_refinements(package,self.graph,'2026-10-26')
        source['EditionState']='unknown';source['AppliesToFrameworkKey']='wrong-framework'
        with self.assertRaisesRegex(ValueError,'framework binding mismatch'):
            validate_refinements(package,self.graph,'2026-10-26')

    def test_guidance_locators_refuse_credentials_and_executable_schemes(self):
        for url in ['javascript:alert(1)','https://user:secret@example.invalid/source.pdf',
                    'https://example.invalid/a b.pdf']:
            with self.subTest(url=url):
                package=copy.deepcopy(self.package)
                package['expectations'][0]['Source']['SourceURL']=url
                with self.assertRaisesRegex(ValueError,'access-safe HTTPS'):
                    validate_refinements(package,self.graph,'2026-10-26')

    def test_unknown_responsibility_cannot_retain_identity_metadata(self):
        for field,value in [('IdentityRef',''),('IdentityRef',False),
                            ('IdentityKind','fictional-role'),('IdentityVerified',True),
                            ('IdentityVerified',0)]:
            with self.subTest(field=field,value=value):
                package=copy.deepcopy(self.package)
                package['responsibilities'][3][field]=value
                with self.assertRaisesRegex(ValueError,'Unknown owner cannot carry an identity'):
                    validate_refinements(package,self.graph,'2026-10-26')

    def test_effective_dates_distinguish_active_future_and_expired_responsibility(self):
        self.package['responsibilities'][0]['EffectiveTo']='2026-10-25'
        self.package['responsibilities'][1]['EffectiveFrom']='2026-11-01'
        before=copy.deepcopy(self.package)
        result=validate_refinements(self.package,self.graph,'2026-10-26')
        self.assertEqual(result['responsibilityStateCounts'],{'active':2,'future':1,'expired':1})
        self.assertEqual(result['activeAssignedResponsibilityKeys'],['fixture:responsibility:delegate'])
        self.assertEqual(result['activeUnknownResponsibilityKeys'],['fixture:responsibility:unknown-owner'])
        self.assertEqual(self.package,before)
        self.package['responsibilities'][0]['EffectiveTo']='2026-10-26'
        self.assertIn('fixture:responsibility:owner',validate_refinements(
            self.package,self.graph,'2026-10-26')['activeAssignedResponsibilityKeys'])

    def test_package_collection_and_date_shape_errors_are_explicit(self):
        with self.assertRaisesRegex(ValueError,'must be an object'):
            validate_refinements(None,self.graph,'2026-10-26')
        for name in ['expectations','responsibilities','evidenceReviews','scopeReuse']:
            with self.subTest(collection=name):
                package=copy.deepcopy(self.package);package[name]={}
                with self.assertRaisesRegex(ValueError,'must be a list'):
                    validate_refinements(package,self.graph,'2026-10-26')
        for value in [False,0,'','20261026','2026-W44-1']:
            with self.subTest(end=value):
                package=copy.deepcopy(self.package)
                package['responsibilities'][0]['EffectiveTo']=value
                with self.assertRaisesRegex(ValueError,'Invalid date'):
                    validate_refinements(package,self.graph,'2026-10-26')
        package=copy.deepcopy(self.package);package['contractVersion']=True
        with self.assertRaisesRegex(ValueError,'Unsupported'):
            validate_refinements(package,self.graph,'2026-10-26')

    def test_native_v2_correction_keeps_identity_repeatable_and_versions_unique(self):
        import hashlib
        old=Path('config/accreditation-native-expectations-v1.json').read_bytes()
        config=json.loads(Path('config/accreditation-native-expectations-v2.json').read_text())
        fields={f['name']:f for f in config['lists'][0]['fields']}
        self.assertFalse(fields['ExpectationKey']['unique'])
        self.assertTrue(fields['ExpectationKey']['indexed'])
        self.assertTrue(fields['ExpectationVersionKey']['unique'])
        self.assertTrue(config['correction']['applyQualified'])
        self.assertFalse(config['correction']['atomicSchemaConflictQualified'])
        self.assertEqual(config['supersedes']['sha256'],hashlib.sha256(old).hexdigest())


if __name__ == '__main__':
    unittest.main()

import copy
import json
from pathlib import Path
import unittest

from scripts.ppg_accreditation_contract import (
    REQUIREMENT_KINDS, validate_graph, validate_shared_configuration,
    change_leads, freeze, restore)


class AccreditationContractTests(unittest.TestCase):
    def setUp(self):
        self.graph = json.loads(Path('tests/fixtures/accreditation/minimal-graph.json').read_text())

    def test_scoped_many_to_many_and_no_fake_cycle(self):
        result = validate_graph(self.graph)
        self.assertEqual(result['counts']['mappings'], 3)
        self.assertEqual(result['humanReadiness'], 'unmeasured')
        self.assertIsNone(result['accreditationDecision'])
        self.assertNotIn('CycleKey', self.graph['contexts'][0])

    def test_duplicate_keys_and_codes_refused(self):
        for change in ['key', 'code']:
            with self.subTest(change=change):
                g=copy.deepcopy(self.graph)
                g['requirements'][1]['RequirementKey' if change=='key' else 'publisherCode'] = 'fixture-standard' if change=='key' else '1'
                with self.assertRaises(ValueError): validate_graph(g)

    def test_malformed_graph_shapes_are_contract_errors(self):
        with self.assertRaisesRegex(ValueError, 'must be an object'):
            validate_graph([])
        g=copy.deepcopy(self.graph)
        g['requirements'][0]=None
        with self.assertRaisesRegex(ValueError, 'Record must be an object'):
            validate_graph(g)
        g=copy.deepcopy(self.graph)
        g['requirements'][0]['source']=['not-an-object']
        with self.assertRaisesRegex(ValueError, 'Requirement source must be an object'):
            validate_graph(g)
        g=copy.deepcopy(self.graph)
        g['assessments'][0]['MappingKeys']={'unexpected': 'object'}
        with self.assertRaisesRegex(ValueError, 'Assessment mapping keys must be a list'):
            validate_graph(g)

    def test_context_membership_rejects_nontext_keys_as_contract_error(self):
        for value in (None, ['scope1', {'unexpected': 'object'}]):
            with self.subTest(value=value):
                g=copy.deepcopy(self.graph)
                g['contexts'][0]['ScopeKeys']=value
                with self.assertRaisesRegex(ValueError, 'Context membership missing'):
                    validate_graph(g)

    def test_assessment_mapping_keys_must_be_unique(self):
        g=copy.deepcopy(self.graph)
        key=g['assessments'][0]['MappingKeys'][0]
        g['assessments'][0]['MappingKeys'].append(key)
        with self.assertRaisesRegex(ValueError, 'Assessment mapping keys'):
            validate_graph(g)

    def test_same_code_in_different_edition_allowed(self):
        g=self.graph
        g['frameworks'].append(dict(FrameworkKey='edition2',EditionKey='fixture:edition:2',status='draft'))
        r=copy.deepcopy(g['requirements'][0]);r.update(RequirementKey='standard2',FrameworkKey='edition2')
        r['source']['EditionKey']='fixture:edition:2';g['requirements'].append(r)
        validate_graph(g)

    def test_repeated_clause_labels_are_scoped_to_their_source_parent(self):
        for kind in ['subclause','nested-list-item']:
            with self.subTest(kind=kind):
                g=copy.deepcopy(self.graph)
                g['requirements'][2].update(kind=kind,publisherCode='a')
                action=copy.deepcopy(g['requirements'][1])
                action.update(RequirementKey='second-action',publisherCode='1.02')
                clause=copy.deepcopy(g['requirements'][2])
                clause.update(RequirementKey='second-clause',ParentRequirementKey='second-action')
                g['requirements'].extend([action,clause])
                validate_graph(g)
                clause['ParentRequirementKey']='fixture-action'
                with self.assertRaisesRegex(ValueError,'Duplicate publisher code'):
                    validate_graph(g)

    def test_supported_publisher_node_kinds_and_unknown_kind(self):
        supported = ['standard', 'criterion', 'action-group', 'action', 'subclause',
                     'qualifier', 'note', 'quality-statement']
        for kind in supported:
            g=copy.deepcopy(self.graph)
            g['requirements'][0]['kind']=kind
            validate_graph(g)
        g=copy.deepcopy(self.graph)
        g['requirements'][0]['kind']='invented-obligation'
        with self.assertRaisesRegex(ValueError, 'Unsupported requirement kind'):
            validate_graph(g)

    def test_validator_kinds_match_native_schema_contract(self):
        config=json.loads(Path('config/accreditation-native-schema-v3.json').read_text())
        expected={kind.lower().replace(' ', '-') for kind in
                  config['kindModel']['supportedKinds']}
        self.assertEqual(expected, REQUIREMENT_KINDS)

    def test_scheme_ratings_are_source_bound_and_external_only(self):
        config=json.loads(Path(
            'config/accreditation-scheme-vocabularies-v1.json').read_text())
        contract=json.loads(Path('config/accreditation-contract-v1.json').read_text())
        vocab=config['ratingVocabularies'][0]
        scheme=config['schemes'][0]
        authorities={entry['authorityKey']:entry
                     for entry in config['authorities']}
        self.assertEqual(scheme['schemeAuthorityKey'], 'authority:acsqhc')
        self.assertEqual(scheme['assessmentDecisionAuthorityKey'],
                         'authority:accrediting-agency')
        self.assertNotEqual(scheme['schemeAuthorityKey'],
                            scheme['assessmentDecisionAuthorityKey'])
        self.assertEqual(authorities['authority:acsqhc']['role'],
                         'publisher and source authority for the NSQHS Standards and AHSSQA Scheme guidance')
        self.assertIsNone(authorities['authority:accrediting-agency']['displayName'])
        self.assertIn('authorized assessment report',
                      authorities['authority:accrediting-agency']['identityPolicy'])
        self.assertEqual(vocab['schemeKey'], 'scheme:ahssqa')
        self.assertEqual(vocab['use'], 'external-accrediting-assessor-rating-only')
        self.assertEqual(vocab['values'], [
            'Met', 'Met with recommendations', 'Not met'])
        self.assertEqual(vocab['source']['publicationKey'],
                         'acsqhc:ahssqa:fact-sheet-4')
        self.assertEqual(vocab['source']['sha256'],
                         '3111e7702c726ae100b6ef8c7ffbc746339bfd8afefe8e8d6b122add5d271bd3')
        self.assertIsNone(vocab['source']['editionKey'])
        self.assertNotIn('Met', config['internalReviewStates']['outcome'])
        self.assertTrue(all(config['invariants'].values()))
        self.assertEqual(contract['ratingVocabulary']['configurationPath'],
                         'config/accreditation-scheme-vocabularies-v1.json')
        self.assertFalse(contract['ratingVocabulary']['universalScore'])

    def test_missing_cross_edition_parent_and_cycle_refused(self):
        for value in ['missing', 'fixture-clause']:
            g=copy.deepcopy(self.graph);g['requirements'][0]['ParentRequirementKey']=value
            with self.assertRaises(ValueError): validate_graph(g)
        g=copy.deepcopy(self.graph);g['frameworks'].append(dict(FrameworkKey='other',EditionKey='other',status='draft'))
        g['requirements'][0]['FrameworkKey']='other';g['requirements'][0]['source']['EditionKey']='other'
        with self.assertRaises(ValueError): validate_graph(g)

    def test_scope_membership_does_not_inherit(self):
        self.graph['mappings'][0]['ScopeKey']='scope2'
        with self.assertRaises(ValueError): validate_graph(self.graph)

    def test_mapping_and_outcome_cannot_auto_accept(self):
        for change in ['mapping','outcome','applicability']:
            g=copy.deepcopy(self.graph)
            if change=='mapping': g['mappings'][0]['establishesCompliance']=True
            elif change=='outcome': g['assessments'][0]['outcome']='met'
            else:g['assessments'][0]['applicability']='applicable'
            with self.assertRaises(ValueError):validate_graph(g)

    def test_dangling_and_mismatched_assessment_references(self):
        for key in ['missing','map2']:
            self.graph['assessments'][0]['MappingKeys']=[key]
            with self.assertRaises(ValueError):validate_graph(self.graph)

    def test_crosswalk_never_transfers_acceptance(self):
        g=copy.deepcopy(self.graph)
        g['frameworks'].append(dict(FrameworkKey='fixture-edition-2',
            EditionKey='fixture:edition:2',status='draft'))
        target=copy.deepcopy(g['requirements'][0])
        target.update(RequirementKey='fixture-standard-v2',
                      FrameworkKey='fixture-edition-2', publisherCode='1')
        target['source']['EditionKey']='fixture:edition:2'
        g['requirements'].append(target)
        g['crosswalks']=[dict(CrosswalkKey='cw',
            FromRequirementKey='fixture-action',
            ToRequirementKey='fixture-standard-v2',
            correspondence='partial',rationale='Fictional correspondence',
            transfersAcceptance=False)]
        validate_graph(g)
        g['crosswalks'][0]['transfersAcceptance']=True
        with self.assertRaisesRegex(ValueError, 'cannot transfer acceptance'):
            validate_graph(g)

    def test_crosswalk_requires_distinct_editions_and_unique_key(self):
        g=copy.deepcopy(self.graph)
        g['crosswalks']=[dict(CrosswalkKey='cw',
            FromRequirementKey='fixture-action',
            ToRequirementKey='fixture-clause',
            correspondence='partial',rationale='Same edition fixture',
            transfersAcceptance=False)]
        with self.assertRaisesRegex(ValueError, 'different framework editions'):
            validate_graph(g)
        g['frameworks'].append(dict(FrameworkKey='fixture-edition-2',
            EditionKey='fixture:edition:2',status='draft'))
        target=copy.deepcopy(g['requirements'][0])
        target.update(RequirementKey='fixture-standard-v2',
                      FrameworkKey='fixture-edition-2', publisherCode='1')
        target['source']['EditionKey']='fixture:edition:2'
        g['requirements'].append(target)
        g['crosswalks'][0]['ToRequirementKey']='fixture-standard-v2'
        g['crosswalks'].append(copy.deepcopy(g['crosswalks'][0]))
        with self.assertRaisesRegex(ValueError, 'duplicate crosswalkId'):
            validate_graph(g)

    def test_partial_draft_crosswalk_preserves_selected_review_baseline(self):
        g=copy.deepcopy(self.graph)
        g['frameworks'].append(dict(FrameworkKey='fixture-edition-2',
            EditionKey='fixture:edition:2',status='draft'))
        target=copy.deepcopy(g['requirements'][0])
        target.update(RequirementKey='fixture-standard-v2',
                      FrameworkKey='fixture-edition-2',publisherCode='1')
        target['source']['EditionKey']='fixture:edition:2'
        g['requirements'].append(target)
        g['crosswalks']=[dict(CrosswalkKey='cw-partial',
            FromRequirementKey='fixture-action',
            ToRequirementKey='fixture-standard-v2',correspondence='partial',
            rationale='Fictional partial relationship; reassessment is required.',
            transfersAcceptance=False)]
        contexts_before=copy.deepcopy(g['contexts'])
        assessments_before=copy.deepcopy(g['assessments'])

        result=validate_graph(g)

        self.assertEqual(g['contexts'],contexts_before)
        self.assertEqual(g['assessments'],assessments_before)
        self.assertEqual(g['contexts'][0]['FrameworkKeys'],['fixture-edition-1'])
        self.assertEqual(result['humanReadiness'],'unmeasured')
        self.assertIsNone(result['accreditationDecision'])
        g['crosswalks'][0]['transfersAcceptance']=True
        with self.assertRaisesRegex(ValueError,'cannot transfer acceptance'):
            validate_graph(g)

    def test_change_leads_deduplicate_and_snapshot_preserves_human_text(self):
        g=self.graph;snapshot=freeze(g)
        new=copy.deepcopy(g['evidenceVersions'][0]);new.update(EvidenceVersionKey='ev2',sourceVersion='2')
        g['evidenceVersions'].append(new)
        self.assertEqual(change_leads(g,'fixture-policy','ev2'),change_leads(g,'fixture-policy','ev2'))
        self.assertEqual(len(change_leads(g,'fixture-policy','ev2')),2)
        g['assessments'][0]['narrative']='Edited by human'
        self.assertEqual(restore(snapshot)['assessments'][0]['narrative'],'Human assessment has not occurred.')
        snapshot['graph']['assessments'][0]['narrative']='tampered'
        with self.assertRaises(ValueError):restore(snapshot)

    def test_source_edition_binding_refused(self):
        self.graph['requirements'][0]['source']['EditionKey']='wrong'
        with self.assertRaises(ValueError):validate_graph(self.graph)

    def test_independent_snapshot_hash_rejects_rehashed_replacement(self):
        snapshot = freeze(self.graph)
        retained = snapshot['graphSha256']
        restored = restore(snapshot, expected_graph_sha256=retained)
        restored['assessments'][0]['narrative'] = 'Human revision'
        replacement = freeze(restored)
        with self.assertRaisesRegex(ValueError, 'independently retained hash'):
            restore(replacement, expected_graph_sha256=retained)
        self.assertEqual(restore(snapshot, expected_graph_sha256=retained), self.graph)
        restored['requirements'].clear()
        self.assertEqual(snapshot['graph'], self.graph)

    def test_snapshot_cannot_escalate_local_to_native_recovery(self):
        for marker in (True, None, 0, 'false'):
            snapshot = freeze(self.graph)
            snapshot['nativeRecoveryQualified'] = marker
            with self.subTest(marker=marker):
                with self.assertRaisesRegex(ValueError, 'cannot claim native recovery'):
                    restore(snapshot)

    def test_malformed_snapshot_is_a_contract_error(self):
        for snapshot in (None, [], {}, {'kind': 'other'}):
            with self.subTest(snapshot=snapshot):
                with self.assertRaisesRegex(ValueError, 'Unknown snapshot'):
                    restore(snapshot)
        for checksum in (None, [], '0'*63, 'z'*64):
            snapshot = freeze(self.graph)
            snapshot['graphSha256'] = checksum
            with self.subTest(checksum=checksum):
                with self.assertRaisesRegex(ValueError, 'Invalid snapshot checksum'):
                    restore(snapshot)

    def catalogue(self):
        source=self.graph['requirements'][0]['source']
        framework=self.graph['frameworks'][0]['FrameworkKey']
        return {'records': [
            dict(key=source['PublicationKey'], kind='Publication',
                 publicationKey=source['PublicationKey'], editionKey=None),
            dict(key=source['EditionKey'], kind='Edition',
                 publicationKey=source['PublicationKey'], editionKey=source['EditionKey'],
                 frameworkKeys=[framework]),
            dict(key=source['CaptureKey'], kind='Capture',
                 publicationKey=source['PublicationKey'], editionKey=source['EditionKey'],
                 frameworkKeys=[framework], data={'sha256': source['sha256']})]}

    def test_exact_source_tuple_binding_preserves_input_and_limits_claim(self):
        catalogue=self.catalogue()
        before=copy.deepcopy((self.graph,catalogue))
        result=validate_graph(self.graph,catalogue=catalogue)
        self.assertTrue(result['catalogueBindingsVerified'])
        self.assertEqual(result['sourceBoundRequirements'],3)
        self.assertIsNotNone(result['catalogueSha256'])
        self.assertFalse(result['sourceBytesVerified'])
        self.assertFalse(result['sourceAuthorityVerified'])
        self.assertEqual((self.graph,catalogue),before)
        self.assertFalse(validate_graph(self.graph)['catalogueBindingsVerified'])

    def test_catalogue_wrong_endpoint_kind_hash_and_membership_refused(self):
        for change in ['publication','edition','capture-edition','capture-publication',
                       'kind','hash','edition-framework','capture-framework','duplicate']:
            with self.subTest(change=change):
                c=self.catalogue()
                if change=='publication': c['records'][0]['publicationKey']='other'
                elif change=='edition': c['records'][1]['editionKey']='other'
                elif change=='capture-edition': c['records'][2]['editionKey']='other'
                elif change=='capture-publication': c['records'][2]['publicationKey']='other'
                elif change=='kind': c['records'][2]['kind']='Edition'
                elif change=='hash': c['records'][2]['data']['sha256']='b'*64
                elif change=='edition-framework': c['records'][1]['frameworkKeys']=[]
                elif change=='capture-framework': c['records'][2]['frameworkKeys']=None
                else: c['records'].append(copy.deepcopy(c['records'][2]))
                with self.assertRaises(ValueError): validate_graph(self.graph,catalogue=c)

    def test_identical_bytes_do_not_resolve_capture_in_a_different_edition(self):
        c=self.catalogue()
        c['records'][2]['editionKey']='fixture:edition:2'
        with self.assertRaisesRegex(ValueError,'endpoints differ'):
            validate_graph(self.graph,catalogue=c)

    def test_shared_configuration_v2_preserves_v1_and_graph_contract(self):
        import hashlib
        old=Path('config/accreditation-contract-v1.json').read_bytes()
        contract=json.loads(Path('config/accreditation-contract-v2.json').read_text())
        vocabulary=json.loads(Path('config/accreditation-scheme-vocabularies-v1.json').read_text())
        result=validate_shared_configuration(contract,vocabulary)
        self.assertEqual(result['graphContractVersion'],1)
        self.assertFalse(result['sourceAuthorityVerified'])
        self.assertEqual(contract['supersedes']['sha256'],hashlib.sha256(old).hexdigest())
        self.assertEqual(set(contract['requirementKinds']),REQUIREMENT_KINDS)
        self.assertNotIn('nested-list-item',json.loads(old)['requirementKinds'])
        self.assertEqual(contract['sourceJoin'],json.loads(old)['sourceJoin'])
        self.assertEqual(contract['bindings'],json.loads(old)['bindings'])
        self.assertEqual(contract['owners'],json.loads(old)['owners'])

    def test_vocabulary_versions_are_retained_and_duplicate_versions_refused(self):
        contract=json.loads(Path('config/accreditation-contract-v2.json').read_text())
        vocabulary=json.loads(Path('config/accreditation-scheme-vocabularies-v1.json').read_text())
        newer=copy.deepcopy(vocabulary['ratingVocabularies'][0])
        newer['vocabularyVersion']='2'
        newer['source']['captureKey']='fixture:later-capture'
        newer['source']['sha256']='b'*64
        vocabulary['ratingVocabularies'].append(newer)
        before=copy.deepcopy(vocabulary)
        validate_shared_configuration(contract,vocabulary)
        self.assertEqual(vocabulary,before)
        vocabulary['ratingVocabularies'].append(copy.deepcopy(newer))
        with self.assertRaisesRegex(ValueError,'Duplicate vocabulary identity/version'):
            validate_shared_configuration(contract,vocabulary)

    def test_graph_version_and_missing_source_fail_as_contract_errors(self):
        for version in [True,1.0,None]:
            g=copy.deepcopy(self.graph);g['contractVersion']=version
            with self.assertRaisesRegex(ValueError,'Unsupported accreditation contract'):
                validate_graph(g)
        g=copy.deepcopy(self.graph);del g['requirements'][0]['source']
        with self.assertRaisesRegex(ValueError,'Requirement source must be an object'):
            validate_graph(g)

    def test_shared_configuration_refuses_changed_semantics(self):
        contract=json.loads(Path('config/accreditation-contract-v2.json').read_text())
        vocabulary=json.loads(Path('config/accreditation-scheme-vocabularies-v1.json').read_text())
        for change in ['kind','promotion','score','internal','role','source','scheme','values',
                       'invariant','schema','empty-authorities','empty-schemes','empty-vocabularies']:
            with self.subTest(change=change):
                c=copy.deepcopy(contract); v=copy.deepcopy(vocabulary)
                if change=='kind': c['requirementKinds'].remove('nested-list-item')
                elif change=='promotion': c['promotionRules']['automaticAcceptance']=True
                elif change=='score': c['ratingVocabulary']['universalScore']=True
                elif change=='internal': v['internalReviewStates']['outcome'].append('Met')
                elif change=='role': v['schemes'][0]['assessmentDecisionAuthorityKey']='authority:acsqhc'
                elif change=='source': v['ratingVocabularies'][0]['source']['captureKey']=''
                elif change=='scheme': v['ratingVocabularies'][0]['frameworkKey']='unbound'
                elif change=='values': v['ratingVocabularies'][0]['values'].append('Met')
                elif change=='schema': v['schemaVersion']=True
                elif change=='empty-authorities': v['authorities']=[]
                elif change=='empty-schemes': v['schemes']=[]
                elif change=='empty-vocabularies': v['ratingVocabularies']=[]
                else: v['invariants']['unknownRemainsExplicit']=1
                with self.assertRaises(ValueError): validate_shared_configuration(c,v)


if __name__ == '__main__':unittest.main()

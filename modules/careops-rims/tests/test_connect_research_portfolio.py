"""Behavioural checks for retained-portfolio identity and admission boundaries."""
import copy
import unittest
from scripts.connect_research_portfolio import connect
from scripts.prepare_portfolio_live import rows


class PortfolioTests(unittest.TestCase):
    def inputs(self):
        return dict(retained=dict(schema='retained_research_relationship_projection_v9', native_write=False,
            project_count=1, projects=[dict(key='dora-project:1', source_resource_ids=['resource-a'])],
            award_context=[dict(key='nhmrc:1')], unresolved=[dict(reason='no exact project crosswalk')],
            edges=[dict(edge_key='trial-ref', kind='publication_study_reference', from_key='pmid:123',
                        to_key='clinicaltrials.gov:NCT00000001', state='candidate', evidence=['retained-page'])]),
            project_links=dict(source_identity_adjudication=False, bridges={'person': []}, records=[
                dict(identity_scope='legacy', project_id='FICTIONAL', output_kind='dora', output_id='FIC', link_id='fic', status='candidate'),
                dict(identity_scope='dora-source', project_id='dora-project:resource-a:1',
                     output_kind='dora', output_id='activity:1', link_id='real', status='candidate')]),
            people=dict(format='rims-people-organisation-links-v1', person_award_link_count=1,
                organisation_award_link_count=1, organisations=[dict(OrganisationKey='ror:012345678')], unresolved=[],
                person_award_links=[dict(PersonKey='orcid:example', AwardKey='nhmrc:1', RelationshipType='CIA_identifier_on_award')],
                organisation_award_links=[dict(OrganisationKey='ror:012345678', AwardKey='nhmrc:1', RelationshipType='administering_organisation_for_award')]),
            publications=[dict(CanonicalKey='PUB:1', PMID='123', DOI='10.1234/example'),
                          dict(CanonicalKey='PUB:2', PMID='456', DOI=None)],
            studies=[dict(SourceKey='clinicaltrials.gov:NCT00000001')])

    def test_exact_alias_connects_existing_trial_and_isolated_publications_are_preserved(self):
        inputs = self.inputs(); before = copy.deepcopy(inputs)
        out = connect(**inputs)
        trial = next(e for e in out['edges'] if e['edge_key'] == 'trial-ref')
        self.assertEqual(trial['from_node'], 'publication|PUB:1')
        self.assertEqual(trial['to_node'], 'trial|clinicaltrials.gov:NCT00000001')
        self.assertFalse(next(n for n in out['nodes'] if n['key'] == 'PUB:2')['connected'])
        self.assertEqual(inputs, before)
        self.assertEqual(out['reviewed_bridge_count'], 0)
        self.assertFalse(out['native_acceptance'])
        self.assertFalse(any('FICTIONAL' in n['key'] for n in out['nodes']))
        self.assertFalse(any(e['kind'] in {'employment', 'project_award'} for e in out['edges']))
        self.assertEqual(out['unresolved'], inputs['retained']['unresolved'])

    def test_ambiguous_publication_alias_is_not_resolved_or_dropped(self):
        inputs = self.inputs(); inputs['publications'][1]['PMID'] = '123'
        out = connect(**inputs)
        self.assertEqual(out['ambiguous_publication_aliases'], ['pmid:123'])
        self.assertEqual(next(e for e in out['edges'] if e['edge_key'] == 'trial-ref')['from_node'], 'publication|pmid:123')

    def test_publication_correction_and_withdrawal_reach_report_rows(self):
        inputs = self.inputs()
        inputs['people']['people'] = []
        notice = {
            'edge_key': 'update-ref', 'kind': 'crossref_publication_update',
            'from_key': 'doi:10.1234/notice', 'to_key': 'pmid:456',
            'state': 'candidate', 'evidence': ['original-deposit'],
        }
        inputs['retained']['edges'].append(notice)
        ror = {'organisations': [], 'local_reference_candidates': []}

        def project():
            portfolio = connect(**inputs)
            publication = next(n for n in portfolio['nodes'] if n['key'] == 'PUB:2')
            report = rows(portfolio, dict(inputs, activities=[]), ror)
            update = next(link for link in report['PortfolioConnection'] if link['ConnectionKey'] == 'update-ref')
            return publication['connected'], update

        active, original = project()
        self.assertTrue(active)
        self.assertEqual(original['ToKey'], 'PUB:2')
        notice['evidence'] = ['corrected-deposit']
        active, corrected = project()
        self.assertTrue(active)
        self.assertIn('corrected-deposit', corrected['EvidenceJSON'])
        self.assertIn('original-deposit', original['EvidenceJSON'])
        self.assertEqual(corrected['ConnectionKey'], original['ConnectionKey'])

        notice['state'] = 'withdrawn'
        active, withdrawn = project()
        self.assertFalse(active)
        self.assertEqual(withdrawn['State'], 'withdrawn')
        self.assertEqual(withdrawn['ToKey'], corrected['ToKey'])
        self.assertEqual(withdrawn['ConnectionKey'], corrected['ConnectionKey'])

    def test_same_project_number_in_another_resource_cannot_resolve(self):
        inputs = self.inputs(); inputs['project_links']['records'][1]['project_id'] = 'dora-project:other-resource:1'
        with self.assertRaisesRegex(ValueError, 'inventories differ'):
            connect(**inputs)

    def test_duplicate_assertions_and_changed_review_scope_fail(self):
        inputs = self.inputs(); inputs['retained']['edges'] *= 2
        with self.assertRaisesRegex(ValueError, 'Duplicate source relationship'):
            connect(**inputs)

    def test_sharepoint_basket_references_connect_without_merging_project_or_person_identity(self):
        inputs = self.inputs()
        inputs.update(project_basket=[dict(id='pj123', link='https://dora.health.qld.gov.au/qldresearchjspui/cris/project/pj123',
            HREC='hrec/2020/example/1', **{'SSA REF':'SSA/2020/EXAMPLE/1'}, investigator='Fictional Name', sponsor='Fictional Sponsor')],
            activities=[{'DORAResourceID':'resource-a', 'Project ID':'1', 'Review Reference':'SSA/2020/EXAMPLE/1',
                         'HREC (Ethics) Reference Number':'HREC/2020/EXAMPLE/1'}])
        out = connect(**inputs)
        crosswalks = [e for e in out['edges'] if e['kind'] == 'source_project_reference_candidate']
        self.assertEqual(len(crosswalks), 2)
        self.assertEqual({e['source_assertion']['method'] for e in crosswalks}, {'literal','case_and_outer_whitespace_only'})
        self.assertEqual(out['node_counts']['project'], 2)
        self.assertEqual(out['node_counts']['person'], 1)  # Existing ORCID, not the name.
        self.assertTrue(all(e['state'] == 'candidate' and e['source_assertion']['project_identity_merge'] is False for e in crosswalks))
        self.assertEqual(next(n for n in out['nodes'] if n['key'] == 'dora-cris-project:pj123')['register_record']['sponsor'], 'Fictional Sponsor')
        inputs['project_basket'][0]['HREC'] = inputs['activities'][0]['HREC (Ethics) Reference Number'] = 'N/A'
        out = connect(**inputs)
        self.assertEqual(out['edge_counts']['source_project_reference_candidate'], 1)
        inputs['project_basket'][0]['link'] = 'https://example.org/pj123'
        with self.assertRaisesRegex(ValueError, 'ID/URL'):
            connect(**inputs)
        inputs = self.inputs(); inputs['project_links']['bridges']['person'] = [{'project_id':'P', 'output_id':'A'}]
        with self.assertRaisesRegex(ValueError, 'Reviewed project bridges'):
            connect(**inputs)

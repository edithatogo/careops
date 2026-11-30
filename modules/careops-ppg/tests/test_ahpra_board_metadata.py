"""Fictional Board/index metadata checks. No network, auth or native writes."""
import copy
import hashlib
import json
import unittest
from scripts.ppg_ahpra_board_metadata import (AH_INDEX, AH_CODES, MED_INDEX, MED_CODES, SECTIONS,
                                             TITLES, snapshot, board_directory, medical_table_inventory)


def encode(data):
    raw=json.dumps(data).encode();return raw,hashlib.sha256(raw).hexdigest()


def base(url):
    return {'url':url,'title':TITLES[url],'observedAt':'2026-10-28T00:00:00Z','evidenceKind':'browser-visible-DOM-index-not-HTTP-body','visibleSourceBodies':1}


def table_data(url=MED_INDEX):
    d=base(url);d.update(nonTableLinks=[],tables=[{'section':s,'headers':['Document name','PDF','Date of effect'],'rows':[{'cells':[{'text':'Fictional title','colSpan':1,'rowSpan':1,'links':[]},{'text':'PDF','colSpan':1,'rowSpan':1,'links':[{'label':'PDF','url':'https://www.ahpra.gov.au/documents/default.aspx?record=fictional-A','rawHref':'/documents/default.aspx?record=fictional-A'}]},{'text':'1 January 2026','colSpan':1,'rowSpan':1,'links':[]}]}]} for s in sorted(SECTIONS[url])]);return d


def directory(url=AH_INDEX):
    d=base(url);links=[{'label':'Medical','url':MED_INDEX if url==AH_INDEX else MED_CODES,'rawHref':'fictional'},{'label':'Other Board','url':'https://www.otherboard.gov.au/index','rawHref':'fictional'}]
    if url==AH_INDEX:d['sections']=[{'heading':'Common registration standards','text':'Fictional shared standard except Fictional Board; preserve exception','links':[]},{'heading':'Profession-specific registration standards','text':'','links':links},{'heading':'Codes and guidelines','text':'','links':[]}]
    else:d.update(visibleBoardLists=1,boardLinks=links)
    return d


class BoardMetadata(unittest.TestCase):
    def test_every_current_and_retired_row_is_accounted_without_canonical_identity(self):
        for url in [MED_INDEX,MED_CODES]:
            d=table_data(url);before=copy.deepcopy(d);r=medical_table_inventory(*encode(d))
            self.assertEqual(d,before);self.assertEqual(r['rowCount'],7)
            self.assertIn('Retired versions',r['sectionCounts']);self.assertIsNone(r['documentCount']);self.assertIsNone(r['captureDenominator'])
            for row in r['rows']:self.assertIsNone(row['editionKey']);self.assertIsNone(row['publicationKey']);self.assertFalse(row['sharedAdoptionAccepted'])

    def test_full_queries_preserved_for_multiple_documents_at_the_same_path(self):
        d=table_data();links=d['tables'][0]['rows'][0]['cells'][1]['links'];b=copy.deepcopy(links[0]);b['url']=b['url'].replace('fictional-A','fictional-B');links.append(b)
        r=medical_table_inventory(*encode(d));offered=r['rows'][0]['cells'][1]['links'];self.assertEqual(len(offered),2);self.assertNotEqual(offered[0]['url'],offered[1]['url']);self.assertEqual(r['rows'][0]['rowToPublicationCardinality'],'unverified')

    def test_missing_cells_do_not_shift_dates_into_an_unproven_header(self):
        d=table_data();d['tables'][0]['rows'][0]['cells'].pop(1);row=medical_table_inventory(*encode(d))['rows'][0]
        self.assertEqual(row['columnBindingState'],'held-ambiguous-grid');self.assertTrue(all(c['headerBinding'] is None for c in row['cells']))

    def test_explicit_colspan_retains_multiple_header_contexts_without_claiming_pdf(self):
        d=table_data();t=d['tables'][0];t['headers']=['Document name','PDF','Accessible format','Effective date'];t['rows'][0]['cells'][1]['colSpan']=2
        cell=medical_table_inventory(*encode(d))['rows'][0]['cells'][1];self.assertEqual(cell['headerBinding'],['PDF','Accessible format'])

    def test_dates_are_literals_and_not_editions_or_automatic_retirement_lineage(self):
        r=medical_table_inventory(*encode(table_data()));self.assertEqual(r['rows'][0]['cells'][-1]['text'],'1 January 2026');self.assertIsNone(r['rows'][0]['editionKey'])
        self.assertIsNone(r['HTTPStatus']);self.assertIsNone(r['rawHTTPBodySHA256'])

    def test_missing_duplicate_or_unknown_table_sections_are_refused(self):
        for change in ['missing','duplicate','unknown']:
            d=table_data()
            if change=='missing':d['tables'].pop()
            if change=='duplicate':d['tables'].append(copy.deepcopy(d['tables'][0]))
            if change=='unknown':d['tables'][0]['section']='Changed publisher section'
            with self.subTest(change=change),self.assertRaises(ValueError):medical_table_inventory(*encode(d))

    def test_shared_exception_text_and_board_hosting_are_not_accepted_adoption(self):
        d=directory();r=board_directory(*encode(d));self.assertEqual(r['sharedStandardPublisherStatement']['text'],d['sections'][0]['text'])
        self.assertTrue(all(not row['adoptionAccepted'] and not row['issuerIdentityAccepted'] for row in r['boardLinkObservations']))
        self.assertEqual(r['boardLinkObservations'][1]['disposition'],'held-Board-profession-reference-scope-needed')

    def test_codes_directory_requires_the_actual_visible_board_list(self):
        d=directory(AH_CODES);self.assertEqual(len(board_directory(*encode(d))['boardLinkObservations']),2)
        d['visibleBoardLists']=0
        with self.assertRaises(ValueError):board_directory(*encode(d))

    def test_changed_medical_destination_and_duplicate_medical_labels_hold_scope(self):
        for change in ['route','duplicate']:
            d=directory();links=d['sections'][1]['links']
            if change=='route':links[0]['url']='https://www.otherboard.gov.au/index'
            else:links.append(copy.deepcopy(links[0]))
            with self.subTest(change=change),self.assertRaises(ValueError):board_directory(*encode(d))

    def test_changed_heading_source_evidence_kind_hash_and_unzoned_time_are_refused(self):
        for field,value in [('title','Access denied'),('url','https://elsewhere.example/index'),('evidenceKind','original-HTTP-body'),('observedAt','2026-10-28T00:00:00')]:
            d=table_data();d[field]=value
            with self.subTest(field=field),self.assertRaises(ValueError):snapshot(*encode(d))
        raw,_=encode(table_data())
        with self.assertRaises(ValueError):snapshot(raw,'0'*64)
        with self.assertRaises(ValueError):snapshot(*encode([]))


class MedicalRefresh(unittest.TestCase):
    def compare(self, after, before=None):
        from scripts.ppg_ahpra_board_metadata import reconcile_medical_tables
        b,h=encode(before or table_data());a,k=encode(after);return reconcile_medical_tables(b,h,after_raw=a,after_hash=k)

    def test_timestamp_only_and_duplicate_polls_do_not_create_changes(self):
        d=table_data();d['observedAt']='2026-10-28T01:00:00Z';r=self.compare(d);self.assertEqual(r,self.compare(d));self.assertEqual(r['state'],'unchanged-observations');self.assertFalse(r['baselineAdvanced'])

    def test_query_only_change_is_detected_without_changing_identity_or_edition(self):
        d=table_data();d['tables'][0]['rows'][0]['cells'][1]['links'][0]['url']+='&changed=fictional';r=self.compare(d)
        self.assertEqual(len(r['reviewLeads']),2);self.assertEqual(r['acceptedIdentityEditionAdoptionChanges'],0)

    def test_duplicate_row_multiplicity_is_not_silently_deduplicated(self):
        before=table_data();before['tables'][0]['rows'].append(copy.deepcopy(before['tables'][0]['rows'][0]));r=self.compare(table_data(),before)
        self.assertEqual(len(r['reviewLeads']),1);self.assertEqual(r['reviewLeads'][0]['kind'],'missing-or-changed-row-not-withdrawal')

    def test_failed_missing_and_older_polls_hold_baseline(self):
        from scripts.ppg_ahpra_board_metadata import reconcile_medical_tables
        b,h=encode(table_data());r=reconcile_medical_tables(b,h,retrieval_failure={'requestedURL':MED_INDEX,'status':403});self.assertEqual(r['state'],'held-retrieval-failure')
        self.assertEqual(reconcile_medical_tables(b,h)['state'],'held-invalid-or-incomplete-snapshot')
        d=table_data();d['observedAt']='2026-10-27T00:00:00Z';self.assertEqual(self.compare(d)['state'],'held-out-of-order-snapshot')

    def test_retired_section_loss_holds_instead_of_claiming_a_smaller_complete_index(self):
        d=table_data();d['tables']=[t for t in d['tables'] if t['section']!='Retired versions'];r=self.compare(d);self.assertEqual(r['state'],'held-invalid-or-incomplete-snapshot');self.assertFalse(r['baselineAdvanced'])

    def test_duplicate_or_unverified_content_container_cannot_qualify_a_snapshot(self):
        for value in [0,2,None]:
            d=table_data();d['visibleSourceBodies']=value
            with self.subTest(value=value),self.assertRaisesRegex(ValueError,'visible source body'):snapshot(*encode(d))

    def test_malformed_observation_timestamp_is_held_instead_of_escaping_as_attribute_error(self):
        d=table_data();d['observedAt']=None;r=self.compare(d)
        self.assertEqual(r['state'],'held-invalid-or-incomplete-snapshot');self.assertFalse(r['baselineAdvanced'])

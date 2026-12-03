# SPDX-License-Identifier: Apache-2.0
import unittest
import copy
import hashlib
import json
from scripts.who_ictrp_source_evidence import reconcile, summary, prepare_query_contract


def page(label, ids):
    return ('<span id="Label3"><font>'+label+'</font></span>' + ''.join(
        '<a href="Trial2.aspx?TrialID='+i+'">registration</a>' for i in ids)).encode()


class WHOQueryEvidenceTests(unittest.TestCase):
    def fixture(self):
        columns=['TrialID','other records','Bridging flag truefalse']
        raw=b'TrialID,other records,Bridging flag truefalse\nNCT00000001,Yes,True\n'
        search=page('2 records for 1 trial found for: Cairns',['NCT00000001'])
        bridge=page('1 trial found for: NCT00000001',['NCT00000001','ISRCTN12345678'])
        detail=(b'Last refreshed on: 13 January 2015 Main ID: ISRCTN12345678 '
                b'Secondary ID(s) Other; NCT00000001 Source(s) of Monetary Support Sponsor')
        return raw,search,{'expected_columns':columns,'bridge_search':bridge,
                           'bridge_query':'NCT00000001','child_details':{'ISRCTN12345678':detail}}

    def test_singular_query_proof_does_not_invent_registration_count(self):
        result=summary(page('1 trial found for: NCT00000001',['NCT00000001','ISRCTN12345678']),'NCT00000001')
        self.assertEqual(result['trials'],1)
        self.assertIsNone(result['registrations'])
        with self.assertRaises(ValueError):summary(page('1 trial found for: Cairns',[]),'NCT00000001')

    def test_full_registration_accounting_preserves_stale_date_without_canonical_link(self):
        raw,search,kw=self.fixture();result=reconcile(raw,search,'Cairns',**kw)
        self.assertEqual(result['csv_representatives'],1)
        self.assertEqual(len(result['observed_registration_ids']),2)
        self.assertTrue(result['registration_identities_accounted_for'])
        self.assertFalse(result['canonical_admission'])
        self.assertFalse(result['native_query_forwarding_qualified'])
        self.assertEqual(result['bridges'][0]['child_source_refreshed_as_displayed'],'13 January 2015')
        self.assertFalse(result['bridges'][0]['canonical_relationship_confirmed'])

    def test_missing_or_unrelated_detail_and_forged_membership_are_rejected(self):
        for fault in ['missing','wrong_child','wrong_parent','wrong_query','columns','duplicates']:
            with self.subTest(fault=fault):
                raw,search,kw=self.fixture()
                if fault=='missing':kw['child_details']={}
                elif fault=='wrong_child':kw['child_details']['ISRCTN12345678']=b'Main ID: ISRCTN87654321'
                elif fault=='wrong_parent':kw['child_details']['ISRCTN12345678']=kw['child_details']['ISRCTN12345678'].replace(b'NCT00000001',b'NCT99999999')
                elif fault=='wrong_query':kw['bridge_query']='NCT99999999'
                elif fault=='columns':kw['expected_columns']=['TrialID']
                elif fault=='duplicates':raw+=b'NCT00000001,Yes,True\n'
                with self.assertRaises(ValueError):reconcile(raw,search,'Cairns',**kw)

    def test_csv_alone_does_not_close_secondary_coverage(self):
        raw,search,kw=self.fixture()
        result=reconcile(raw,search,'Cairns',expected_columns=kw['expected_columns'])
        self.assertFalse(result['registration_identities_accounted_for'])
        self.assertEqual(result['bridges'],[])

    def native_fixture(self):
        names=['Query','Guard_query','Search','Guard_results','Registration_count',
               'Trial_count','Guard_count','Manifest','Save_CSV','Verify_CSV']
        actions={name:{'type':'Compose','inputs':{},'runAfter':{}} for name in names}
        actions['Query']['inputs']="@trim(coalesce(triggerBody()?['query'],'Cairns'))"
        actions['Guard_query']['inputs']="@if(and(greater(length(outputs('Query')),1)),true,json('REJECT'))"
        actions['Guard_results']['runAfter']={'Search':['Succeeded']}
        actions['Save_CSV']['inputs']={'preserved':'archive contract'}
        return {'properties':{'state':'Stopped','connectionReferences':{'existing':'retained'},
                 'definition':{'triggers':{'manual':{'type':'Request','kind':'Button'}},
                               'parameters':{},'actions':actions}}}

    def test_explicit_query_binding_preserves_archive_trigger_and_unknown_count(self):
        flow=self.native_fixture();old=copy.deepcopy(flow)
        digest=hashlib.sha256(json.dumps(flow,sort_keys=True,separators=(',',':')).encode()).hexdigest()
        packet=prepare_query_contract(flow,'NCT00000001',expected_sha256=digest)
        p=packet['candidate']['properties'];a=p['definition']['actions']
        self.assertEqual(p['definition']['parameters']['ICTRPQuery']['defaultValue'],'NCT00000001')
        self.assertIn("parameters('ICTRPQuery')",a['Query']['inputs'])
        self.assertNotIn('Cairns',a['Query']['inputs'])
        self.assertIn("triggerBody()?['query']",a['Guard_query']['inputs'])
        self.assertIn(' trial found for: ',a['Guard_results']['inputs'])
        self.assertIn(',null)',a['Registration_count']['inputs'])
        self.assertEqual(a['Save_CSV'],old['properties']['definition']['actions']['Save_CSV'])
        self.assertEqual(p['definition']['triggers'],old['properties']['definition']['triggers'])
        self.assertEqual(packet['inverse'],old);self.assertEqual(flow,old)
        self.assertFalse(packet['native_saved'])

    def test_native_drift_activation_and_unsafe_query_refuse(self):
        for fault in ['hash','active','recurrence','query']:
            flow=self.native_fixture()
            if fault=='active':flow['properties']['state']='Started'
            if fault=='recurrence':flow['properties']['definition']['triggers']['manual']['type']='Recurrence'
            digest=hashlib.sha256(json.dumps(flow,sort_keys=True,separators=(',',':')).encode()).hexdigest()
            if fault=='hash':digest='0'*64
            with self.assertRaises(ValueError):prepare_query_contract(flow,'Cairns*' if fault=='query' else 'Cairns',expected_sha256=digest)

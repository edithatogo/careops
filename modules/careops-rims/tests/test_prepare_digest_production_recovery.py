# SPDX-License-Identifier: Apache-2.0
import copy
import unittest

from scripts.prepare_digest_production_recovery import (
    AUTHORITY, PREFIX, SENDER, fingerprint, prepare,
)
from tests import test_prepare_grants_delivery_worker as worker_tests


class DigestIntegrationTests(unittest.TestCase):
    def fixture(self):
        context, _ = worker_tests.DeliveryWorkerTests().fixture()
        actions = {name: {'type': 'Compose', 'inputs': {'preserve': name}, 'runAfter': {}}
                   for name in ['Compose_digest_edition_window',
                                'Select_current_pubmed_source_manifest',
                                'Compose_digest_publication_model_freshness_status']}
        actions['Parse_digest_delivery_inputs'] = {
            'type': 'ParseJson', 'inputs': {'content': {'sendAuthorityQualified': False,
            'productionFreshnessQualified': '@freshness', 'sourceAcquisitionFreshnessQualified': '@source'}}}
        actions[AUTHORITY] = {'type': 'ParseJson', 'inputs': {'content': {'ok': '@all_existing_guards'}},
                              'runAfter': {'Parse_digest_delivery_inputs': ['Succeeded']}}
        actions[SENDER] = {'type': 'OpenApiConnection', 'runAfter': {AUTHORITY: ['Succeeded']},
            'inputs': {'host': {'operationId': 'SendEmailV2', 'connectionName': 'shared_office365'},
                       'parameters': {'emailMessage/To': '@original_guarded_to',
                                      'emailMessage/Subject': '@original_subject',
                                      'emailMessage/Body': '@original_body'},
                       'retryPolicy': {'type': 'none'}}}
        return context, {'name': 'fixture', 'properties': {'state': 'Stopped',
            'definition': {'actions': actions, 'parameters': {'existing': {'value': 'retain'}},
                           'triggers': {'manual': {'type': 'Request', 'kind': 'Button',
                                        'inputs': {'schema': {'type': 'object'}}}}},
            'connectionReferences': {'shared_office365': {'connectionReferenceLogicalName': 'original-logical'},
                                     'other': {'preserve': True}}}}

    def test_preserves_all_content_authority_sender_connections_and_inverse(self):
        c, flow = self.fixture()
        before = copy.deepcopy(flow)
        packet = prepare(flow, c, expected_sha256=fingerprint(flow))
        candidate = packet['candidate']; actions = candidate['properties']['definition']['actions']
        for name, action in flow['properties']['definition']['actions'].items():
            if name != SENDER:
                self.assertEqual(actions[name], action)
        sender = actions[PREFIX+'If_unclaimed']['actions'][PREFIX+'Send_once']
        self.assertEqual(sender['inputs'], flow['properties']['definition']['actions'][SENDER]['inputs'])
        self.assertEqual(sender['runAfter'], {PREFIX+'Claim_event': ['Succeeded']})
        for name, ref in flow['properties']['connectionReferences'].items():
            self.assertEqual(candidate['properties']['connectionReferences'][name], ref)
        self.assertEqual(packet['inverse'], before)
        self.assertEqual(flow, before)
        self.assertFalse(packet['native_saved'])
        self.assertFalse(packet['send_authorized'])

    def test_changed_content_cannot_create_another_send_branch(self):
        c, flow = self.fixture(); a = prepare(flow,c,expected_sha256=fingerprint(flow))['candidate']['properties']['definition']['actions']
        event = a[PREFIX+'Event']['inputs']
        # Edition key deliberately excludes mutable output; full claim identity binds it.
        self.assertNotIn("?['body']", event['EventKey'])
        self.assertIn('renderedEmail', event['EventIdentity'])
        self.assertIn('Select_current_pubmed_source_manifest', event['EventIdentity'])
        self.assertEqual(a[PREFIX+'If_unclaimed']['else']['actions'], {})
        self.assertIn("['EventIdentity']", a[PREFIX+'Guard_claim']['inputs'])
        self.assertIn(PREFIX+'Event',a[PREFIX+'Guard_claim']['inputs'])
        self.assertEqual(a[PREFIX+'Event']['runAfter'], {AUTHORITY:['Succeeded']})
        self.assertEqual(a[PREFIX+'Read_claim']['runAfter'],{PREFIX+'If_unclaimed':['Succeeded','Failed','TimedOut']})

    def test_receipts_require_claim_time_recipient_and_matching_owner_message_id(self):
        c,flow=self.fixture(); a=prepare(flow,c,expected_sha256=fingerprint(flow))['candidate']['properties']['definition']['actions']
        self.assertIn('createdDateTime ge ',a[PREFIX+'Read_receipt']['inputs']['parameters']['Uri'])
        self.assertIn("['Created']",a[PREFIX+'Read_receipt']['inputs']['parameters']['Uri'])
        for name in ['Exact_receipt','Sent_receipt']:
            self.assertIn('toRecipients',a[PREFIX+name]['inputs']['where'])
            self.assertIn('isDraft',a[PREFIX+name]['inputs']['where'])
        result=a[PREFIX+'Result']['inputs']
        self.assertIn('internetMessageId',result['ReceiptMatched'])
        self.assertIn("['Recipient']",result['ReceiptMatched'])
        self.assertIn("'submitted','unknown'",result['Status'])
        self.assertIn('@odata.nextLink',a[PREFIX+'Guard_receipt_complete']['inputs'])
        self.assertEqual(result['AutomaticRetry'],False)

    def test_drift_live_state_schedule_authority_and_conflicting_reference_refuse(self):
        for fault in ['fingerprint','state','schedule','authority','retry','refs','collision','dependant']:
            with self.subTest(fault=fault):
                c,flow=self.fixture(); expected=fingerprint(flow)
                if fault=='fingerprint':flow['name']='changed'
                elif fault=='state':flow['properties']['state']='Started'
                elif fault=='schedule':flow['properties']['definition']['triggers']['manual']['type']='Recurrence'
                elif fault=='authority':flow['properties']['definition']['actions']['Parse_digest_delivery_inputs']['inputs']['content']['sendAuthorityQualified']=True
                elif fault=='retry':flow['properties']['definition']['actions'][SENDER]['inputs']['retryPolicy']={'type':'fixed'}
                elif fault=='refs':flow['properties']['connectionReferences']['shared_sharepointonline']={'different':True}
                elif fault=='collision':flow['properties']['definition']['actions'][PREFIX+'Event']={}
                elif fault=='dependant':flow['properties']['definition']['actions']['later']={'runAfter':{SENDER:['Succeeded']}}
                if fault!='fingerprint':expected=fingerprint(flow)
                with self.assertRaises(ValueError):prepare(flow,c,expected_sha256=expected)

    def test_only_manual_concurrency_and_sender_are_changed_in_original_definition(self):
        c,flow=self.fixture(); d=prepare(flow,c,expected_sha256=fingerprint(flow))['candidate']['properties']['definition']
        self.assertEqual(d['parameters'],flow['properties']['definition']['parameters'])
        self.assertEqual(d['triggers']['manual']['inputs'],flow['properties']['definition']['triggers']['manual']['inputs'])
        self.assertEqual(d['triggers']['manual']['runtimeConfiguration']['concurrency'],{'runs':1})
        self.assertNotIn(SENDER,d['actions'])
        self.assertIn("60000",d['actions'][PREFIX+'Guard_event_storage']['inputs'])

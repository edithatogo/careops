import unittest
import json
import subprocess
import sys
import tempfile
from pathlib import Path
from scripts.check_email_safety import email_actions


class EmailSafety(unittest.TestCase):
    def test_nested_send_action_is_refused_even_behind_condition(self):
        flow={'actions':{'gate':{'type':'If','actions':{'send':{'type':'OpenApiConnection','inputs':{'host':{'operationId':'SendEmailV2','apiId':'shared_office365'}}}}}}}
        self.assertEqual(len(email_actions(flow)),1)
    def test_graph_mail_and_approval_notifications_are_detected(self):
        for action in [
            {'type':'Http','inputs':{'method':'POST','uri':'https://graph.microsoft.com/v1.0/me/sendMail'}},
            {'type':'OpenApiConnection','inputs':{'host':{'apiId':'shared_approvals','operationId':'StartAndWaitForAnApproval'}}},
            {'type':'OpenApiConnection','inputs':{'host':{'operationId':'SharedMailboxSendEmailV2'}}},
            {'type':'OpenApiConnection','inputs':{'host':{'operationId':'SendMessage','apiId':'shared_gmail'}}}]:
            self.assertEqual(len(email_actions({'actions':{'step':action}})),1)
    def test_nonmail_reads_and_definition_prose_do_not_imply_send(self):
        flow={'description':'Do not SendEmailV2','actions':{'read':{'type':'Http','inputs':{'method':'GET','uri':'https://example.invalid/read'}}}}
        self.assertEqual(email_actions(flow),[])
        self.assertEqual(email_actions({'actions':{'step':{'type':'OpenApiConnection','inputs':{'host':{'apiId':'shared_slack','operationId':'GetMessages'}}}}}),[])

    def test_chat_push_sms_and_cards_are_refused_inside_switch_default(self):
        for api, operation in [('shared_slack', 'SendMessage'),
                               ('shared_teams', 'PostMessageToConversation'),
                               ('shared_teams', 'UpdateMessage'),
                               ('shared_notifications', 'SendPushNotificationV2'),
                               ('shared_twilio', 'SendSms'),
                               ('unknown', 'PostAdaptiveCardAndWaitForResponse')]:
            with self.subTest(api=api, operation=operation):
                action = {'type':'OpenApiConnection', 'inputs':{'host':{
                    'apiId':api, 'operationId':operation}}}
                flow = {'actions':{'switch':{'type':'Switch', 'default':{
                    'actions':{'notify':action}}}}}
                self.assertEqual(len(email_actions(flow)), 1)

    def test_direct_message_and_webhook_writes_are_refused_but_reads_allowed(self):
        for uri in ['https://graph.microsoft.com/v1.0/chats/test/messages',
                    'https://graph.microsoft.com/v1.0/teams/test/channels/test/messages',
                    'https://graph.microsoft.com/v1.0/' + 'users/test/sendActivityNotification',
                    'https://hooks.slack.com/services/fictional',
                    'https://example.webhook.office.com/webhook/fictional',
                    'https://discord.com/api/webhooks/fictional',
                    'https://api.twilio.com/2010-04-01/Accounts/test/Messages.json']:
            with self.subTest(uri=uri):
                for method, count in [('POST',1), ('GET',0)]:
                    action = {'type':'Http', 'inputs':{'method':method, 'uri':uri}}
                    self.assertEqual(len(email_actions({'actions':{'notify':action}})), count)

    def test_sharepoint_mail_and_uninspected_child_workflow_are_refused(self):
        action = {'type':'OpenApiConnection', 'inputs':{'parameters':{
            'parameters/method':'POST',
            'parameters/uri':'_api/SP.Utilities.Utility.SendEmail'}}}
        self.assertEqual(len(email_actions({'actions':{'notify':action}})), 1)
        child = {'type':'Workflow', 'inputs':{'host':{'workflow':{'id':'fictional'}}}}
        self.assertEqual(email_actions({'actions':{'child':child}})[0]['reason'],
                         'uninspected-child-workflow')

    def test_stopped_flow_with_no_email_actions_can_have_owner_failure_emails(self):
        flow = {'properties': {'state': 'Stopped', 'definition': {'actions': {}},
                               'flowFailureAlertSubscribed': True}}
        findings = email_actions(flow)
        self.assertEqual([x['reason'] for x in findings],
                         ['owner-failure-email-subscription-enabled'])
        flow['properties']['flowFailureAlertSubscribed'] = False
        self.assertEqual(email_actions(flow), [])

    def test_subscription_metadata_must_be_explicit_boolean_false(self):
        for observed in (None, 'false', 0):
            with self.subTest(observed=observed):
                self.assertTrue(email_actions({'properties': {
                    'flowFailureAlertSubscribed': observed}}))
        self.assertEqual(email_actions({'properties': {'definition': {'actions': {}}}}), [])

    def test_strict_native_cli_refuses_unknown_but_preserves_source_inventory(self):
        script = Path(__file__).resolve().parents[1] / 'scripts' / 'check_email_safety.py'
        with tempfile.TemporaryDirectory() as directory:
            flow = Path(directory) / 'flow.json'
            for properties, strict, expected in [
                    ({'definition': {'actions': {}}}, False, 0),
                    ({'definition': {'actions': {}}}, True, 1),
                    ({'flowFailureAlertSubscribed': True}, True, 1),
                    ({'flowFailureAlertSubscribed': False}, True, 0),
                    ({'flowFailureAlertSubscribed': 'false'}, True, 1)]:
                with self.subTest(properties=properties, strict=strict):
                    flow.write_text(json.dumps({'properties': properties}))
                    command = [sys.executable, str(script), '--flow', str(flow)]
                    if strict:
                        command.append('--require-native-alerts-off')
                    result = subprocess.run(command, capture_output=True, text=True, check=False)
                    self.assertEqual(result.returncode, expected, result.stderr)
                    report = json.loads(result.stdout)
                    self.assertFalse(report['automaticEmailAllowed'])
                    self.assertFalse(report['automaticNotificationsAllowed'])
                    self.assertTrue(report['explicitUserPermissionRequired'])
                    self.assertEqual(report['strictNativePreflight'], strict)
                    self.assertEqual(report['nativeOwnerAlertsVerifiedOff'],
                                     properties.get('flowFailureAlertSubscribed') is False)


if __name__=='__main__':unittest.main()

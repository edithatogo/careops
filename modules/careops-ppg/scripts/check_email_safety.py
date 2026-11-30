"""Refuse known outbound communications and owner-alert subscriptions; no network.

The email_actions name and legacy CLI keys remain for existing callers. This is
an inventory guard, not an exhaustive audit of live services or external code.
"""
from __future__ import annotations
import argparse
import json
import re
from pathlib import Path

SEND = re.compile(r'(?:send.*(?:e?mail)|smtp|sendmail)', re.I)
MAIL_URL = re.compile(r'(?:/sendMail(?:[/?#\s]|$)|SP\.Utilities\.Utility\.SendEmail|smtp[s]?://|api\.(?:sendgrid|mailgun)\.)', re.I)
COMMUNICATION_APIS = ('shared_teams', 'shared_slack', 'shared_notifications',
                      'shared_flowpush', 'shared_twilio', 'shared_telegram',
                      'shared_discord', 'shared_webex', 'shared_sendbird')
NOTIFICATION_OPERATION = re.compile(
    r'(?:send.*(?:message|notification|sms|text)|post.*(?:message|card|notification)|'
    r'(?:push|broadcast).*notification)', re.I)
NOTIFICATION_URL = re.compile(
    r'(?:hooks\.slack\.com/|slack\.com/api/(?:chat\.|conversations\.)|'
    r'(?:webhook\.office\.com|office\.com/webhook)/|'
    r'discord(?:app)?\.com/api/(?:webhooks|channels)/|'
    r'api\.twilio\.com/.*?/Messages(?:\.json)?|'
    r'/sendActivityNotification(?:[/?#\s]|$)|'
    r'/chats/[^/\s]+/messages(?:[/?#\s]|$)|'
    r'/teams/[^/\s]+/channels/[^/\s]+/messages(?:[/?#\s]|$))', re.I)


def email_actions(flow):
    """Inventory communication paths; never infer safety from flow state/conditions."""
    findings = []
    properties = flow.get('properties', {}) if isinstance(flow, dict) else {}
    if isinstance(properties, dict) and 'flowFailureAlertSubscribed' in properties:
        subscribed = properties['flowFailureAlertSubscribed']
        if subscribed is not False:
            findings.append({
                'actionPath': 'properties/flowFailureAlertSubscribed',
                'operationId': 'PowerAutomateOwnerFailureAlert',
                'reason': ('owner-failure-email-subscription-enabled' if subscribed is True
                           else 'owner-failure-email-subscription-unverified')})
    def visit(value, path):
        if isinstance(value, list):
            for i, child in enumerate(value): visit(child, path + [str(i)])
        elif isinstance(value, dict):
            inputs = value.get('inputs', {})
            host = inputs.get('host', {}) if isinstance(inputs, dict) else {}
            if not isinstance(host, dict): host = {}
            operation = str(host.get('operationId', ''))
            api = str(host.get('apiId', host.get('connectionName', '')))
            uri = (str(inputs.get('uri', '')) + ' ' + str(inputs.get('path', ''))) if isinstance(inputs, dict) else ''
            parameters = inputs.get('parameters', {}) if isinstance(inputs, dict) else {}
            method = str(inputs.get('method', '')) if isinstance(inputs, dict) else ''
            if isinstance(parameters, dict):
                uri += ' ' + str(parameters.get('parameters/uri', ''))
                method = str(parameters.get('parameters/method', method))
            # Approval actions can deliver invitations without a SendEmail action.
            approval = 'approvals' in api.lower() and not operation.lower().startswith(('get', 'list'))
            mail_send = any(k in api.lower() for k in ('gmail', 'outlook', 'office365', 'smtp', 'mailgun', 'sendgrid')) and operation.lower().startswith('send')
            communication = (any(k in api.lower() for k in COMMUNICATION_APIS)
                             and not operation.lower().startswith(('get', 'list', 'read')))
            notification = (communication or NOTIFICATION_OPERATION.search(operation)
                            or (method.upper() not in ('GET', 'HEAD', 'OPTIONS')
                                and NOTIFICATION_URL.search(uri)))
            child = value.get('type') == 'Workflow' or operation.lower() in ('runchildflow', 'runchildworkflow')
            if value.get('type') and (SEND.search(operation) or MAIL_URL.search(uri) or approval or mail_send or notification or child):
                reason = ('approval-notification-capable' if approval else
                          'email-capable-action' if SEND.search(operation) or MAIL_URL.search(uri) or mail_send else
                          'uninspected-child-workflow' if child else 'outbound-notification-capable')
                findings.append({'actionPath': '/'.join(path), 'operationId': operation,
                                 'reason': reason})
            for key, child in value.items(): visit(child, path + [key])
    visit(flow, [])
    return findings


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--flow', type=Path, required=True)
    p.add_argument('--require-native-alerts-off', action='store_true',
                   help='Require returned properties.flowFailureAlertSubscribed to be boolean false')
    args = p.parse_args()
    flow = json.loads(args.flow.read_text())
    if not isinstance(flow, dict) or not flow:
        raise ValueError('Complete nonempty flow object required')
    findings = email_actions(flow)
    properties = flow.get('properties', {})
    alert_off = isinstance(properties, dict) and properties.get('flowFailureAlertSubscribed') is False
    if args.require_native_alerts_off and not alert_off and not any(
            x['operationId'] == 'PowerAutomateOwnerFailureAlert' for x in findings):
        findings.append({'actionPath': 'properties/flowFailureAlertSubscribed',
                         'operationId': 'PowerAutomateOwnerFailureAlert',
                         'reason': 'owner-failure-email-subscription-unknown'})
    print(json.dumps({'emailCapableActions': findings, 'automaticEmailAllowed': False,
                      'communicationCapableActions': findings,
                      'automaticNotificationsAllowed': False,
                      'explicitUserPermissionRequired': True,
                      'nativeOwnerAlertsVerifiedOff': alert_off,
                      'strictNativePreflight': args.require_native_alerts_off,
                      'scope': 'Supplied definition and returned owner-alert metadata only; absent subscription metadata is unknown, not Off; no external code audit',
                      'writesPerformed': 0}))
    return 1 if findings else 0


if __name__ == '__main__':
    raise SystemExit(main())

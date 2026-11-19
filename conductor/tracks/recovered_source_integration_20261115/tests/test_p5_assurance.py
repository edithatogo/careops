# Copyright (c) 2026 CareOps contributors.
# SPDX-License-Identifier: Apache-2.0
"""Independent synthetic P5 rejection tests. No recovered provider code or data."""
from __future__ import annotations

import copy
import importlib.util
import pathlib
import unittest

HERE = pathlib.Path(__file__).resolve().parents[1]


def load(name: str):
    spec = importlib.util.spec_from_file_location(name, HERE / 'tools' / (name + '.py'))
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


p5 = load('p5_assurance')


def record():
    paths = []
    packets = []
    for packet, n, prefix in [('P5-TOOLING', 7, 'docs/tooling'),
                              ('P5-GATE-REPORTING', 2, 'reports/gate'),
                              ('P5-VERTICALS', 9, 'verticals/design')]:
        packetpaths = [f'{prefix}/synthetic{i}.json' for i in range(n)]
        packets.append({'id': packet, 'phase': 'P5', 'status': 'prepared_for_existing_owner' if packet != 'P5-VERTICALS' else 'blocked_owner_nomination',
                        'source_imports_admitted': False, 'source_paths': packetpaths,
                        'latest_source_path_count': n, 'owner_prs': [314] if packet == 'P5-TOOLING' else ([313] if packet == 'P5-GATE-REPORTING' else [])})
        paths.extend({'path': path, 'packet': packet, 'source': {'blob': 'a'*40, 'sha256':'b'*64, 'mode':'100644'},
                      'rights_evidence_ids':['R003'], 'source_import_admitted': False,
                      'missing_evidence':['original rights review']} for path in packetpaths)
    return {'packets': packets, 'paths': paths}


class Packets(unittest.TestCase):
    def test_full_p5_packet_receipt_remains_held(self):
        report = p5.audit_p5_record(record())
        self.assertEqual(report['counts'], {'P5-TOOLING':7,'P5-GATE-REPORTING':2,'P5-VERTICALS':9})
        self.assertEqual(report['total_paths'],18)
        self.assertEqual(report['status'],'HELD')
        self.assertFalse(report['source_imports_admitted'])
        self.assertFalse(report['rights_qualified'])
    def test_missing_packet_fails(self):
        r=record();r['packets'].pop()
        with self.assertRaises(p5.P5Invalid): p5.audit_p5_record(r)
    def test_omitted_path_fails(self):
        r=record();r['paths'].pop()
        with self.assertRaises(p5.P5Invalid): p5.audit_p5_record(r)
    def test_wrong_count_fails(self):
        r=record();r['packets'][0]['latest_source_path_count']=6
        with self.assertRaises(p5.P5Invalid): p5.audit_p5_record(r)
    def test_fabricated_admission_fails(self):
        r=record();r['packets'][0]['source_imports_admitted']=True
        with self.assertRaises(p5.P5Invalid): p5.audit_p5_record(r)
    def test_path_level_admission_fails(self):
        r=record();r['paths'][0]['source_import_admitted']=True
        with self.assertRaises(p5.P5Invalid): p5.audit_p5_record(r)
    def test_rights_missing_fails(self):
        r=record();r['paths'][0]['rights_evidence_ids']=[]
        with self.assertRaises(p5.P5Invalid): p5.audit_p5_record(r)
    def test_bad_sha_fails(self):
        r=record();r['paths'][0]['source']['sha256']='fake'
        with self.assertRaises(p5.P5Invalid): p5.audit_p5_record(r)
    def test_duplicate_path_fails(self):
        r=record();r['paths'][1]['path']=r['paths'][0]['path']
        with self.assertRaises(p5.P5Invalid): p5.audit_p5_record(r)
    def test_unsafe_path_fails(self):
        r=record();r['paths'][0]['path']='../private/credentials.json';r['packets'][0]['source_paths'][0]='../private/credentials.json'
        with self.assertRaises(p5.P5Invalid): p5.audit_p5_record(r)
    def test_unknown_packet_status_fails(self):
        r=record();r['packets'][0]['status']='accepted-and-deployed'
        with self.assertRaises(p5.P5Invalid): p5.audit_p5_record(r)
    def test_malformed_structure_fails(self):
        with self.assertRaises(p5.P5Invalid): p5.audit_p5_record([])
    def test_path_status_must_be_explicitly_false(self):
        r=record();r['paths'][0].pop('source_import_admitted')
        with self.assertRaises(p5.P5Invalid): p5.audit_p5_record(r)
    def test_packet_count_does_not_hide_duplicate_refs(self):
        r=record();r['packets'][1]['source_paths'][0]=r['packets'][0]['source_paths'][0]
        with self.assertRaises(p5.P5Invalid): p5.audit_p5_record(r)
    def test_owner_drift_fails_when_unassigned_vertical_has_assignee(self):
        r=record();r['packets'][2]['owner_prs']=[319]
        with self.assertRaises(p5.P5Invalid): p5.audit_p5_record(r)
    def test_colluding_duplicate_cross_packet_path_fails(self):
        r=record(); duplicate=r['packets'][0]['source_paths'][0]
        moved=r['packets'][1]['source_paths'][0]
        r['packets'][1]['source_paths'][0]=duplicate
        for row in r['paths']:
            if row['path']==moved:
                row['path']=duplicate
                break
        with self.assertRaises(p5.P5Invalid):p5.audit_p5_record(r)
    def test_tooling_byte_parity_not_legal_admission(self):
        r=record()
        import hashlib
        for row in r['paths']:
            if row['packet']=='P5-TOOLING':
                row['source']['sha256']=hashlib.sha256(row['path'].encode()).hexdigest()
        filemap={path:path.encode() for path in r['packets'][0]['source_paths']}
        x=p5.verify_tooling_bytes(r,filemap)
        self.assertEqual(x['bytes_matched'],7)
        self.assertFalse(x['rights_qualified'])
        self.assertFalse(x['host_installed'])
    def test_tooling_modified_byte_rejected(self):
        r=record();import hashlib
        for row in r['paths']:
            if row['packet']=='P5-TOOLING':row['source']['sha256']=hashlib.sha256(row['path'].encode()).hexdigest()
        filemap={path:path.encode() for path in r['packets'][0]['source_paths']}
        name=next(iter(filemap));filemap[name]+=b'\nunsafe'
        with self.assertRaises(p5.P5Invalid):p5.verify_tooling_bytes(r,filemap)
    def test_tooling_missing_byte_rejected(self):
        r=record()
        with self.assertRaises(p5.P5Invalid):p5.verify_tooling_bytes(r,{})
    def test_packet_does_not_qualify_upstream_copyright(self):
        r=record();r['paths'][0]['rights_evidence_ids']=['R003','MIT']
        self.assertFalse(p5.audit_p5_record(r)['rights_qualified'])


class Gates(unittest.TestCase):
    def test_absent_owner_status_is_held(self):
        self.assertEqual(p5.worked_hours_status({'adapterContract':{'activationRule':'go'}})['status'],'HELD')
    def test_blank_owner_status_is_held(self):
        self.assertEqual(p5.worked_hours_status({'adapterContract':{'ownerPolicyStatus':'', 'activationRule':'go'}})['status'],'HELD')
    def test_assigned_label_alone_cannot_activate(self):
        r=p5.worked_hours_status({'adapterContract':{'ownerPolicyStatus':'assigned-and-approved','activationRule':'go'}})
        self.assertEqual(r['status'],'HELD');self.assertFalse(r['native_qualified'])
    def test_even_qualified_label_cannot_activate(self):
        self.assertEqual(p5.worked_hours_status({'adapterContract':{'ownerPolicyStatus':'qualified','activationRule':'go'}})['status'],'HELD')
    def test_unassigned_label_is_held(self):
        self.assertEqual(p5.worked_hours_status({'adapterContract':{'ownerPolicyStatus':'unassigned: no policy','activationRule':'go'}})['status'],'HELD')
    def test_malformed_owner_label_is_refused(self):
        with self.assertRaises(p5.P5Invalid):p5.worked_hours_status({'adapterContract':{'ownerPolicyStatus':False}})
    def test_disabled_notification_is_held_not_delivered(self):
        v={'actions':[{'stepId':'notify-digest','connector':'office365','state':'disabled-until-approved'}]}
        r=p5.notification_status(v);self.assertEqual(r['status'],'HELD');self.assertEqual(r['send_actions'],1);self.assertFalse(r['native_qualified'])
    def test_enabled_notification_fails(self):
        v={'actions':[{'stepId':'notify-digest','connector':'office365','state':'enabled'}]}
        self.assertEqual(p5.notification_status(v)['status'],'BLOCKED')
    def test_absent_notify_action_cannot_prove_disabled(self):
        self.assertEqual(p5.notification_status({'actions':[]})['status'],'UNKNOWN')
    def test_nested_email_action_found(self):
        v={'actions':[{'type':'Scope','actions':[{'stepId':'sendEmail','connector':'office365','state':'enabled'}]}]}
        self.assertEqual(p5.notification_status(v)['status'],'BLOCKED')
    def test_approval_label_does_not_override_unapproved_state(self):
        v={'actions':[{'stepId':'notify','connector':'office365','approvalRecord':'approved','state':'enabled'}]}
        self.assertEqual(p5.notification_status(v)['status'],'BLOCKED')
    def test_send_flag_in_disabled_action_is_blocker(self):
        v={'actions':[{'stepId':'notify','connector':'office365','state':'disabled-until-approved','sendEnabled':True}]}
        self.assertEqual(p5.notification_status(v)['status'],'BLOCKED')
    def test_nested_mapping_does_not_grant_native_enforcement(self):
        v={'actions':[{'stepId':'notify','connector':'office365','state':'disabled-until-approved'}]}
        self.assertFalse(p5.notification_status(v)['native_qualified'])
    def test_optional_collectors_empty_design_not_admitted(self):
        x=p5.optional_collector_status({'status':'admission design, no collector implemented','admissions':[
            {'sourceKey':'trove','admissionRequirements':{'fieldUtilisationMatrix':{'status':'declared-empty-until-evidence'}}},
            {'sourceKey':'msgraph_directory','admissionRequirements':{'fieldUtilisationMatrix':{'status':'declared-empty-until-evidence'}}},
        ]})
        self.assertEqual(x['status'],'HELD');self.assertFalse(x['collector_qualified'])
    def test_optional_collector_missing_matrix_fails(self):
        with self.assertRaises(p5.P5Invalid):p5.optional_collector_status({'status':'design','admissions':[{'sourceKey':'trove'}]})
    def test_optional_collector_active_claim_blocked(self):
        r={'status':'active','admissions':[{'sourceKey':k,'admissionRequirements':{'fieldUtilisationMatrix':{'status':'declared-empty-until-evidence'}}} for k in ('trove','msgraph_directory')]}
        self.assertEqual(p5.optional_collector_status(r)['status'],'BLOCKED')
    def test_optional_collector_wrong_source_key_fails(self):
        r={'status':'design','admissions':[{'sourceKey':k,'admissionRequirements':{'fieldUtilisationMatrix':{'status':'declared-empty-until-evidence'}}} for k in ('trove','evil_source')]}
        with self.assertRaises(p5.P5Invalid):p5.optional_collector_status(r)
    def test_nonstring_state_does_not_pass(self):
        with self.assertRaises(p5.P5Invalid): p5.notification_status({'actions':[{'stepId':'notify','state':True}]})


if __name__ == '__main__': unittest.main()

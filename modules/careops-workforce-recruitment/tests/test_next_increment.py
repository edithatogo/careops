# SPDX-License-Identifier: Apache-2.0
"""Fictional standard-route preparation and optional handoff checks."""
import copy
import hashlib
import json
import sys
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
sys.path.insert(0,str(ROOT/'sync'))
import test_offer_reporting as fixtures
from test_offer_reporting import key
from test_migration import APPLICATION, CANDIDATE
from test_flow_drafts import B, walk

class IncrementTests(unittest.TestCase):
    # Reuse fixture methods without inheriting/duplicating its test methods.
    setUp=fixtures.OutputTests.setUp
    clause=fixtures.OutputTests.clause
    prepare=fixtures.OutputTests.prepare

    def test_document_preserves_full_clauses_and_review_warning(self):
        from render_offer import render, template_bytes, extract_sections
        from prepare_outputs import draft_offer
        p=self.prepare(); template=template_bytes()
        request={**self.request,'templateSha256':hashlib.sha256(template).hexdigest()}
        offer=draft_offer(p,p['records'],request,complete=True)
        result=render(offer,template)
        sections=extract_sections(result)
        self.assertEqual(sections['AppointmentExpenses'],self.rows['clauses'][0]['ClauseText'])
        self.assertEqual(sections['RefundExpenses'],self.rows['clauses'][1]['ClauseText'])
        self.assertIn('REVIEW REQUIRED',sections['Warning'])

    def test_document_holds_tampered_text_template_and_approved_claim(self):
        from render_offer import render, template_bytes
        from prepare_outputs import draft_offer
        p=self.prepare(); template=template_bytes()
        offer=draft_offer(p,p['records'],{**self.request,'templateSha256':hashlib.sha256(template).hexdigest()},complete=True)
        for name,value in [('AppointmentExpenses','truncated'),('OfferState','Approved'),('ApprovedAt','2027-01-01')]:
            changed=copy.deepcopy(offer); changed['offer'][name]=value
            with self.subTest(name=name),self.assertRaises(ValueError):render(changed,template)
        with self.assertRaises(ValueError):render(offer,template+b'x')

    def test_checklist_uses_reviewed_inputs_and_is_idempotent(self):
        from prepare_integrations import checklist
        request={'applicationKey':APPLICATION,'checklistKey':key(10),'reviewRef':'fixture-review','effectiveDate':'2027-02-01'}
        spec={'milestones':[{'code':'DOC','category':'Pre-employment','type':'fixture-document','owner':'fixture-role','dueDate':'2027-02-03'}]}
        self.rows['reference']=[dict(jmow_key=key(10),ReferenceKind='Checklist',ReferenceCode='fixture-checklist',Edition='1',
            ReferenceState='Approved',ReferenceValue=json.dumps(spec),EffectiveFrom='2027-01-01',ApprovalRef='fixture-policy')]
        p=self.prepare(); result=checklist(p,p['records'],request,mode='Publish',complete=True)
        self.assertEqual(result['status'],'Publish'); self.assertEqual(len(result['proposals']),1)
        self.assertEqual(result['proposals'][0]['TaskState'],'Open')
        self.assertEqual(checklist(p,p['records'],request,mode='Observe',complete=True)['proposals'],[])
        self.rows['tasks']=[result['proposals'][0] | {'Title':result['proposals'][0]['jmow_key']}]
        self.rows['tasks'][0].pop('Title')
        self.rows['tasks'][0]['TaskState']='Complete'
        p=self.prepare(); replay=checklist(p,p['records'],request,mode='Publish',complete=True)
        self.assertEqual(replay['proposals'],[]);self.assertEqual(replay['counts']['unchanged'],1)
        self.rows['tasks'][0]['DueDate']='2027-02-04'
        p=self.prepare(); self.assertEqual(checklist(p,p['records'],request,mode='Publish',complete=True)['status'],'Hold')

    def test_checklist_does_not_invent_policy_or_authority(self):
        from prepare_integrations import checklist
        p=self.prepare(); self.assertEqual(checklist(p,p['records'],{},mode='Off')['status'],'Off')
        self.assertEqual(checklist(p,p['records'],{},mode='Publish',complete=True)['status'],'Hold')

    def test_observation_events_minimise_and_replay(self):
        from prepare_integrations import observations
        p=self.prepare()
        r=observations(p,p['records'],'2027-02-01T01:00:00Z',mode='Publish',complete=True)
        self.assertEqual(r['status'],'Publish'); self.assertEqual(len(r['events']),1)
        event=r['events'][0]
        self.assertEqual(event['event_type'],'source_record_reconciled')
        self.assertEqual(event['reconciliation_state'],'confirmed')
        self.assertEqual(set(event),{'contract_version','event_id','event_type','occurred_at','source_system','source_record_ref','observation_hash','reconciliation_state'})
        self.assertEqual(r,observations(p,p['records'],'2027-02-01T01:00:00Z',mode='Publish',complete=True))
        self.assertEqual(observations(p,p['records'],'2027-02-01T01:00:00Z',mode='Observe',complete=True)['events'],[])
        self.assertEqual(observations(p,p['records'],'2027-02-01T01:00:00Z',mode='Publish')['status'],'Hold')

    def test_analytics_does_not_invent_missing_dates(self):
        from prepare_integrations import timing_report
        self.rows['applications'][0]['RecruitmentStart']='2027-01-01'
        p=self.prepare(); r=timing_report(p,p['records'],'2027-02-01',complete=True)
        self.assertEqual(r['status'],'Prepared'); self.assertEqual(r['elapsedDays']['open']['median'],31)
        self.assertEqual(r['elapsedDays']['commenced']['n'],0)
        self.assertIsNone(r['elapsedDays']['commenced']['median'])
        self.rows['applications'][0]['RecruitmentStart']='2027-03-01'
        p=self.prepare(); self.assertEqual(timing_report(p,p['records'],'2027-02-01',complete=True)['status'],'Hold')

    def test_flow_is_standard_create_only_and_gated(self):
        from automation.build_followup_flow import build_followups
        b={**B,'applications_list':key(99),'time_zone':'E. Australia Standard Time'}
        p=build_followups(b); d=json.loads(p['clientdata'])['properties']; flat=dict(walk(d['definition']['actions']))
        self.assertNotIn('statecode',p); self.assertEqual(set(d['connectionReferences']),{'shared_sharepointonline'})
        self.assertIn('Check_complete',flat);self.assertIn('Observe_exit',flat);self.assertIn('Recheck_task',flat);self.assertIn('Recheck_application',flat);self.assertIn('Check_live_switch',flat)
        writes=[(name,a) for name,a in flat.items() if a['type']=='OpenApiConnection' and a['inputs']['parameters']['parameters/method']!='GET']
        self.assertEqual([n for n,a in writes],['Create_item']); self.assertEqual(writes[0][1]['inputs']['retryPolicy']['type'],'none')
        self.assertNotIn('SendEmail',p['clientdata'])
        with self.assertRaises(ValueError):build_followups({**b,'applications_list':B['target_list']})
        with self.assertRaises(ValueError):build_followups({**b,'time_zone':''})

    def test_scoped_followups_hold_unscoped_tasks_and_ignore_terminal_app(self):
        from prepare_integrations import scoped_followups
        self.rows['tasks']=[dict(jmow_key=key(33),ApplicationKey=APPLICATION,Service='fixture-service',TaskCategory='Pre-employment',TaskType='fixture-doc',TaskState='Open',TaskOwner='fixture-role',DueDate='2027-01-31')]
        p=self.prepare();r=scoped_followups(p,p['records'],[],'2027-02-01',mode='Publish',complete=True,queue_complete=True)
        self.assertEqual(r['counts']['create'],1)
        self.rows['applications'][0]['RecruitmentStage']='Withdrawn';p=self.prepare()
        self.assertEqual(scoped_followups(p,p['records'],r['drafts'],'2027-02-01',mode='Publish',complete=True,queue_complete=True)['counts']['review_required'],1)
        self.rows['tasks'][0]['Service']='';p=self.prepare()
        self.assertEqual(scoped_followups(p,p['records'],[],'2027-02-01',mode='Publish',complete=True,queue_complete=True)['status'],'Hold')

    def test_dataverse_staging_replay_conflict_and_conditional_update(self):
        from sync.reconcile import plan
        from sync.plan_staging import plan_staging
        control={'mode':'Publish','authority':'Lists','scope_key':B['scope_key'],'epoch':B['epoch'],'year':B['year'],'facility':B['facility'],'service':B['service'],'approval':B['approval_ref'],'row_cap':B['row_cap']}
        source=[{'jmow_key':APPLICATION,'CandidateKey':CANDIDATE,'Facility':B['facility'],'Service':B['service'],'ClinicalYear':B['year'],'RecruitmentStage':'Selected','ID':10,'etag':'version-1','Modified':'2027-02-01T00:00:00Z'}]
        q=plan(control,'migration-queue',source,[],source_complete=True,target_complete=True)
        queue=[w['fields'] for w in q['writes']];self.assertEqual(len(queue),1)
        r=plan_staging(control,B,queue,[],source_complete=True,target_complete=True)
        self.assertEqual(r['status'],'Publish');self.assertEqual(r['counts']['create'],1)
        fields=r['proposals'][0]['fields'];self.assertEqual(fields['jmow_bridgekey'],B['scope_key']+'_'+APPLICATION)
        self.assertNotIn('jmow_worker',fields)
        target=[{**fields,'@odata.etag':'staging-1'}]
        replay=plan_staging(control,B,queue,target,source_complete=True,target_complete=True)
        self.assertEqual(replay['counts']['unchanged'],1);self.assertEqual(replay['proposals'],[])
        drift=[{**target[0],'jmow_localstage':'New'}]
        self.assertEqual(plan_staging(control,B,queue,drift,source_complete=True,target_complete=True)['status'],'Hold')
        changed=[{**queue[0],'SourceVersion':'version-2','SourceModifiedUtc':'2027-02-02T00:00:00Z','StageText':'Checks'}]
        update=plan_staging(control,B,changed,target,source_complete=True,target_complete=True)
        self.assertEqual(update['proposals'][0]['if_match'],'staging-1')
        self.assertEqual(plan_staging(control,B,[],target,source_complete=True,target_complete=True)['status'],'Hold')
        self.assertEqual(plan_staging(control,B,queue,target,source_complete=False,target_complete=True)['status'],'Hold')
        self.assertEqual(plan_staging({**control,'mode':'Observe'},B,queue,[],source_complete=True,target_complete=True)['proposals'],[])

    def test_reporting_export_preserves_unknown_and_scope_without_person_keys(self):
        import csv, io
        from prepare_integrations import metrics_csv
        self.rows['establishment'][0]['FundedFteMilli']=''
        p=self.prepare();result=metrics_csv(p,p['records'],'2027-02-01','term-1',complete=True)
        rows=list(csv.DictReader(io.StringIO(result)))
        f=next(r for r in rows if r['Metric']=='funded')
        self.assertEqual((f['Value'],f['ValueState']),('','Unknown'))
        reviewed=next(r for r in rows if r['Metric']=='reviewedAllocation')
        self.assertEqual(reviewed['Value'],'500')
        self.assertTrue(all(r['SourceRecordsDigest']==p['receipt']['recordsDigest'] for r in rows))
        self.assertNotIn(APPLICATION,result);self.assertNotIn(CANDIDATE,result)
        with self.assertRaises(ValueError):metrics_csv(p,p['records'],'2027-02-01','term-1',complete=False)

    def test_end_to_end_rehearsal_readback_required_and_no_action_on_partial_import(self):
        from prepare_outputs import draft_offer
        from prepare_integrations import scoped_followups, metrics_csv, observations
        from render_offer import template_bytes, render
        self.rows['tasks']=[dict(jmow_key=key(33),ApplicationKey=APPLICATION,Service='fixture-service',TaskCategory='Pre-employment',TaskType='fixture-doc',TaskState='Waiting',TaskOwner='fixture-role',DueDate='2027-01-31')]
        p=self.prepare();observed=copy.deepcopy(p['records']);observed['tasks']=[]
        request={**self.request,'templateSha256':hashlib.sha256(template_bytes()).hexdigest()}
        self.assertEqual(draft_offer(p,observed,request,complete=True)['status'],'Hold')
        self.assertEqual(observations(p,observed,'2027-02-01T00:00:00Z',mode='Publish',complete=True)['status'],'Hold')
        self.assertEqual(scoped_followups(p,observed,[],'2027-02-01',mode='Publish',complete=True,queue_complete=True)['status'],'Hold')
        observed=json.loads(json.dumps(p['records']))
        packet=draft_offer(p,observed,request,complete=True)
        self.assertTrue(render(packet,template_bytes()))
        r=scoped_followups(p,observed,[],'2027-02-01',mode='Publish',complete=True,queue_complete=True)
        self.assertEqual(len(r['drafts']),1)
        self.assertEqual(scoped_followups(p,observed,r['drafts'],'2027-02-01',mode='Publish',complete=True,queue_complete=True)['drafts'],[])
        self.assertIn('reviewedAllocation',metrics_csv(p,observed,'2027-02-01','term-1',complete=True))

    def test_checklist_revision_change_requires_review(self):
        from prepare_integrations import checklist
        spec={'milestones':[{'code':'DOC','category':'Pre-employment','type':'fixture-document','owner':'fixture-role','dueDate':'2027-02-03'}]}
        ref=dict(jmow_key=key(10),ReferenceKind='Checklist',ReferenceCode='fixture-checklist',Edition='1',ReferenceState='Approved',ReferenceValue=json.dumps(spec),EffectiveFrom='2027-01-01',ApprovalRef='fixture-policy')
        self.rows['reference']=[ref]
        request={'applicationKey':APPLICATION,'checklistKey':key(10),'reviewRef':'fixture-review','effectiveDate':'2027-02-01'}
        p=self.prepare();r=checklist(p,p['records'],request,mode='Publish',complete=True)
        self.rows['tasks']=[{k:v for k,v in r['proposals'][0].items() if k!='Title'}]
        self.rows['reference']=[{**ref,'ReferenceState':'Retired'},{**ref,'jmow_key':key(11),'Edition':'2'}]
        p=self.prepare();r=checklist(p,p['records'],{**request,'checklistKey':key(11)},mode='Publish',complete=True)
        self.assertEqual(r['status'],'Hold')

    def test_followup_flow_checks_native_unique_key_and_local_date_before_publish(self):
        from automation.build_followup_flow import build_followups
        p=build_followups({**B,'applications_list':key(99),'time_zone':'E. Australia Standard Time'})
        flat=dict(walk(json.loads(p['clientdata'])['properties']['definition']['actions']))
        self.assertIn('Read_target_key_schema',flat);self.assertIn('Check_target_key_schema',flat)
        self.assertIn('EnforceUniqueValues',flat['Read_target_key_schema']['inputs']['parameters']['parameters/uri'])
        self.assertIn("outputs('Cycle')",json.dumps(flat['Check_live_switch']))

    def test_staging_rejects_duplicate_native_source_item_identity(self):
        from sync.reconcile import plan
        from sync.plan_staging import plan_staging
        control={'mode':'Publish','authority':'Lists','scope_key':B['scope_key'],'epoch':B['epoch'],'year':B['year'],'facility':B['facility'],'service':B['service'],'approval':B['approval_ref'],'row_cap':B['row_cap']}
        row={'jmow_key':APPLICATION,'CandidateKey':CANDIDATE,'Facility':B['facility'],'Service':B['service'],'ClinicalYear':B['year'],'RecruitmentStage':'Selected','ID':10,'etag':'version-1','Modified':'2027-02-01T00:00:00Z'}
        q=plan(control,'migration-queue',[row,{**row,'jmow_key':key(80)}],[],source_complete=True,target_complete=True)
        queue=[w['fields'] for w in q['writes']];self.assertEqual(len(queue),2)
        self.assertEqual(plan_staging(control,B,queue,[],source_complete=True,target_complete=True)['status'],'Hold')

    def test_csv_holds_formula_like_scope_labels(self):
        from prepare_integrations import metrics_csv
        p=self.prepare(); manifest=copy.deepcopy(p['manifest']);manifest['sourceVersion']='=1+1'
        from prepare_migration import prepare
        p=prepare(self.path,manifest);self.assertEqual(p['status'],'Prepared')
        with self.assertRaises(ValueError):metrics_csv(p,p['records'],'2027-02-01','term-1',complete=True)

    def test_followup_cycle_is_indexed_in_native_provisioning_contract(self):
        from xml.etree import ElementTree as ET
        schema=json.loads((ROOT/'site-scripts/followups.json').read_text())
        fields=[ET.fromstring(a['schemaXml']) for a in schema['actions'][0]['subactions'] if a['verb']=='addSPFieldXml']
        cycle=next(f for f in fields if f.attrib['Name']=='ReminderCycle')
        self.assertEqual(cycle.attrib.get('Indexed'),'TRUE')

if __name__=='__main__':unittest.main()

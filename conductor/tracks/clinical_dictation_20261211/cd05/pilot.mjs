// SPDX-License-Identifier: Apache-2.0
// Read-only, synthetic decision-support oracle. Receipts must be independently verified
// by authorised native owners. No authentication, deployment, migration or clinical action.
import { createHash } from 'node:crypto';
import { validRef } from '../cd01/submission.mjs';
const cap=10000; // ponytail: bounded review snapshot; overflow holds, no partial denominator.
const plain=v=>v!==null&&typeof v==='object'&&Object.getPrototypeOf(v)===Object.prototype;
const exact=(v,keys)=>plain(v)&&Object.keys(v).length===keys.length&&keys.every(k=>Object.hasOwn(v,k));
const bounded=a=>Array.isArray(a)&&a.length<=cap;
const positive=n=>Number.isSafeInteger(n)&&n>0;
const count=n=>Number.isSafeInteger(n)&&n>=0;
const pct=n=>Number.isFinite(n)&&n>0&&n<=100;
const minutes=n=>Number.isFinite(n)&&n>0;
const time=v=>typeof v==='string'&&/^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d{3}Z$/.test(v)&&Number.isFinite(Date.parse(v))&&new Date(v).toISOString()===v?Date.parse(v):NaN;
const sha=v=>typeof v==='string'&&/^[0-9a-f]{64}$/.test(v);
const revision=v=>typeof v==='string'&&/^(?:[0-9a-f]{40}|[0-9a-f]{64})$/.test(v);
const uniqueRefs=a=>bounded(a)&&a.every(validRef)&&new Set(a).size===a.length;
const state=v=>['open','pending','completed','hold'].includes(v);
const route=v=>['incumbent','replacement'].includes(v);
const pKeys=['minCases','minClinicians','minTranscriptionists','minCompletionPct','minUsabilityPct','maxP95Minutes','maxBacklog','requiredClients','maxSnapshotAgeMinutes'];
const policyValid=p=>exact(p,pKeys)&&[p.minCases,p.minClinicians,p.minTranscriptionists].every(positive)&&p.minCases<=cap&&p.minClinicians<=cap&&p.minTranscriptionists<=cap&&pct(p.minCompletionPct)&&pct(p.minUsabilityPct)&&minutes(p.maxP95Minutes)&&count(p.maxBacklog)&&uniqueRefs(p.requiredClients)&&p.requiredClients.length>0&&minutes(p.maxSnapshotAgeMinutes);
function canonical(v,depth=0){
 if(depth>32)throw new TypeError('invalid evidence');
 if(v===null||typeof v==='string'||typeof v==='boolean'||(typeof v==='number'&&Number.isFinite(v)))return v;
 if(bounded(v))return v.map(x=>canonical(x,depth+1));
 if(plain(v)&&Object.keys(v).length<=cap)return Object.fromEntries(Object.keys(v).sort().map(k=>[k,canonical(v[k],depth+1)]));
 throw new TypeError('invalid evidence');
}
export const artifactDigest=v=>createHash('sha256').update(JSON.stringify(canonical(v))).digest('hex');
export const policyDigest=p=>{if(!policyValid(p))throw new TypeError('invalid policy');return artifactDigest(p);};
const add=(a,k)=>{if(!a.includes(k))a.push(k);};
const caseKeys=['key','clinician','transcriptionist','client','acceptedAt','completedAt','handoff','usable','safety','duplicates'];
export function evaluateCohort(q,p){
 const r={cases:null,completed:null,backlog:null,completionPct:null,usabilityPct:null,p95Minutes:null,clinicians:null,transcriptionists:null,blockers:[]};
 if(!policyValid(p)){r.blockers.push('policy_invalid');return r;}
 if(!exact(q,['kind','start','end','complete','expectedKeys','cases'])||q.complete!==true||!uniqueRefs(q.expectedKeys)||!bounded(q.cases)){r.blockers.push('cohort_coverage');return r;}
 if(q.kind!=='operational'){r.blockers.push('cohort_not_operational');return r;}
 const start=time(q.start),end=time(q.end);
 if(!(start<end)){r.blockers.push('cohort_invalid');return r;}
 const expected=new Set(q.expectedKeys),seen=new Set(),clinicians=new Set(),transcribers=new Set(),clients=new Set(),durations=[];
 let usable=0;
 for(const row of q.cases){
  if(!exact(row,caseKeys)||![row.key,row.clinician,row.transcriptionist,row.client].every(validRef)||typeof row.usable!=='boolean'||!['none','critical','unknown'].includes(row.safety)||!count(row.duplicates)||!['verified','not_completed','incorrect','unknown'].includes(row.handoff)){add(r.blockers,'cohort_invalid');continue;}
  if(seen.has(row.key)||!expected.has(row.key))add(r.blockers,'cohort_coverage');
  seen.add(row.key);
  if(row.safety!=='none'||row.duplicates>0||['incorrect','unknown'].includes(row.handoff))add(r.blockers,'cohort_safety');
  const accepted=time(row.acceptedAt),completed=row.completedAt===null?null:time(row.completedAt);
  if(!(accepted>=start&&accepted<=end)||(completed!==null&&(!(completed>=accepted&&completed<=end)||row.handoff==='not_completed'))||(completed===null&&row.handoff==='verified')){add(r.blockers,'cohort_invalid');continue;}
  if(row.usable)usable++;
  if(completed!==null&&row.handoff==='verified'){durations.push((completed-accepted)/60000);clinicians.add(row.clinician);transcribers.add(row.transcriptionist);clients.add(row.client);}
 }
 if(seen.size!==expected.size||q.cases.length!==expected.size)add(r.blockers,'cohort_coverage');
 if(r.blockers.includes('cohort_invalid')||r.blockers.includes('cohort_coverage'))return r;
 r.cases=expected.size;r.completed=durations.length;r.backlog=r.cases-r.completed;
 if(r.cases){r.completionPct=r.completed/r.cases*100;r.usabilityPct=usable/r.cases*100;}
 r.clinicians=clinicians.size;r.transcriptionists=transcribers.size;
 durations.sort((a,b)=>a-b);r.p95Minutes=durations.length?durations[Math.ceil(.95*durations.length)-1]:null;
 if(r.cases<p.minCases)add(r.blockers,'cohort_sample');
 if(r.clinicians<p.minClinicians||r.transcriptionists<p.minTranscriptionists||p.requiredClients.some(c=>!clients.has(c)))add(r.blockers,'cohort_representation');
 if(r.completionPct===null||r.completionPct<p.minCompletionPct)add(r.blockers,'cohort_completion');
 if(r.usabilityPct===null||r.usabilityPct<p.minUsabilityPct)add(r.blockers,'cohort_usability');
 if(r.p95Minutes===null||r.p95Minutes>p.maxP95Minutes)add(r.blockers,'cohort_turnaround');
 if(r.backlog>p.maxBacklog)add(r.blockers,'cohort_backlog');
 return r;
}
export function reconcileQueues(q){
 const r={match:false,expected:null,missing:null,unexpected:null,duplicate:null,changed:null,pending:null,held:null,legacyOpen:null,blockers:[]};
 if(!exact(q,['asOf','frozen','complete','expected','incumbent','replacement'])||q.frozen!==true||!Number.isFinite(time(q.asOf))||!exact(q.complete,['ledger','incumbent','replacement'])||!Object.values(q.complete).every(v=>v===true)||![q.expected,q.incumbent,q.replacement].every(bounded)){r.blockers.push('inventory_incomplete');return r;}
 if(q.expected.some(x=>!exact(x,['key','route','state'])||!validRef(x.key)||!route(x.route)||!state(x.state))||[...q.incumbent,...q.replacement].some(x=>!exact(x,['key','state'])||!validRef(x.key)||!state(x.state))){r.blockers.push('inventory_invalid');return r;}
 const expected=new Map(),actual=new Map();let duplicate=0;
 for(const row of q.expected){if(expected.has(row.key))duplicate++;else expected.set(row.key,row);}
 for(const lane of ['incumbent','replacement'])for(const row of q[lane]){if(actual.has(row.key))duplicate++;else actual.set(row.key,{...row,route:lane});}
 let missing=0,unexpected=0,changed=0;
 for(const [key,row] of expected){const got=actual.get(key);if(!got)missing++;else if(got.route!==row.route||got.state!==row.state)changed++;}
 for(const key of actual.keys())if(!expected.has(key))unexpected++;
 Object.assign(r,{expected:expected.size,missing,unexpected,duplicate,changed,match:missing+unexpected+duplicate+changed===0});
 if(!r.match){r.blockers.push('inventory_mismatch');return r;}
 const rows=[...actual.values()];r.pending=rows.filter(x=>x.state==='pending').length;r.held=rows.filter(x=>x.state==='hold').length;r.legacyOpen=rows.filter(x=>x.route==='incumbent'&&x.state==='open').length;
 return r;
}
const pilot=['G0','G1','G2','G3','G4','pilot_authority','roles_and_training','support_and_fallback','baseline_and_thresholds','fictional_rehearsal','private_release'];
const cutover=[...pilot,'pilot_review','cutover_authority','inventory_review','rollback_rehearsal','legacy_readonly_and_retention'];
const stages=new Map([['rehearsal',['isolated_environment','rehearsal_authorised']],['pilot',pilot],['cutover',cutover],['retirement',[...cutover,'cutover_verified','retirement_authority','retention_archive_restored','fallback_replacement']],['rollback',['rollback_authority','support_and_fallback','intake_freeze_verified','inventory_review']]]);
export const requiredEvidence=stage=>[...(stages.get(stage)??[])];
const contextKeys=['release','profile','service','pilot','policyDigest'];
const contextValid=c=>exact(c,contextKeys)&&revision(c.release)&&[c.profile,c.service,c.pilot].every(validRef)&&sha(c.policyDigest);
const evidenceKeys=['kind','context','status','reviewedAt','validUntil','receiptRef','artifactDigest'];
export function evaluateGate(p){
 const r={outcome:'hold',authorisesAction:false,routing:'no_automatic_routing',blockers:[],cohort:null,queues:null};
 if(!plain(p)||!stages.has(p.stage)||!contextValid(p.context)||!Number.isFinite(time(p.asOf))||!bounded(p.evidence)){r.blockers.push('invalid_packet');return r;}
 if(!policyValid(p.policy)){r.blockers.push('policy_invalid');return r;}
 if(policyDigest(p.policy)!==p.context.policyDigest){r.blockers.push('policy_binding');return r;}
 const now=time(p.asOf),required=requiredEvidence(p.stage),records=new Map(),digests={};
 if(['cutover','retirement'].includes(p.stage)){
  r.cohort=evaluateCohort(p.cohort,p.policy);for(const b of r.cohort.blockers)add(r.blockers,b);
  if(time(p.cohort?.end)>now)add(r.blockers,'cohort_future');
  try{digests.pilot_review=artifactDigest(p.cohort);}catch{add(r.blockers,'cohort_invalid');}
 }
 if(['cutover','retirement','rollback'].includes(p.stage)){
  r.queues=reconcileQueues(p.queues);for(const b of r.queues.blockers)add(r.blockers,b);
  const age=(now-time(p.queues?.asOf))/60000;if(!Number.isFinite(age)||age<0||age>p.policy.maxSnapshotAgeMinutes)add(r.blockers,'inventory_stale');
  if(r.queues.match&&p.stage!=='rollback'&&(r.queues.pending||r.queues.held))add(r.blockers,'inventory_unresolved');
  if(r.queues.match&&p.stage==='retirement'&&r.queues.legacyOpen)add(r.blockers,'legacy_backlog');
  if(p.stage!=='rollback'&&r.cohort?.cases!==null&&r.queues.match){
   if(time(p.queues.asOf)<time(p.cohort.end))add(r.blockers,'inventory_before_pilot_end');
   const ledger=new Map(p.queues.expected.map(row=>[row.key,row]));
   if(p.cohort.cases.some(row=>{const found=ledger.get(row.key);return !found||found.route!=='replacement'||(row.handoff==='verified'&&found.state!=='completed');}))add(r.blockers,'cohort_inventory_mismatch');
  }
  try{digests.inventory_review=artifactDigest(p.queues);}catch{add(r.blockers,'inventory_invalid');}
 }
 for(const e of p.evidence){
  if(!exact(e,evidenceKeys)||!validRef(e.kind)){add(r.blockers,'evidence_invalid');continue;}
  if(records.has(e.kind))add(r.blockers,'evidence_duplicate');else records.set(e.kind,e);
 }
 for(const k of required){
  const e=records.get(k),observedAt=k==='pilot_review'?time(p.cohort?.end):k==='inventory_review'?time(p.queues?.asOf):-Infinity;
  const latestReview=(['cutover','retirement'].includes(p.stage)&&pilot.includes(k))?time(p.cohort?.start):now;
  const artifactBound=Object.hasOwn(digests,k)?e?.artifactDigest===digests[k]:e?.artifactDigest===null;
  if(!e||!contextValid(e.context)||!contextKeys.every(key=>e.context[key]===p.context[key])||e.status!=='pass'||!validRef(e.receiptRef)||!(time(e.reviewedAt)<=latestReview&&time(e.reviewedAt)>=observedAt&&time(e.validUntil)>now)||!artifactBound)add(r.blockers,`evidence_${k}`);
 }
 if(!r.blockers.length){r.outcome='eligible_for_owner_decision';if(p.stage==='rollback')r.routing='new_intake_only_existing_ownership_unchanged';}
 return r;
}

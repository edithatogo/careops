// SPDX-License-Identifier: Apache-2.0
import test from 'node:test';
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { wordErrors, evaluateBenchmark } from './transcription.mjs';

const digest = value => createHash('sha256').update(value).digest('hex');
const categories = ['terminology','medicationDose','identifier','negation','omission','addition'];
const zeroErrors = () => Object.fromEntries(categories.map(key => [key, 0]));
const context = {sourceRevision:'a'.repeat(40),recognizer:'fictional-recognizer',model:'fictional-model',modelVersion:'fictional-1',locale:'en-AU',settingsDigest:digest('fictional settings'),cohortId:'fictional-cohort'};
function packet() {
  const expectedCases = ['Fictional subject A. Dose 0.5 mg.','No treatment change for fictional subject B.'].map((reference, i) => ({caseId:`fictional-${i}`,audioSha256:digest(`fictional audio ${i}`),referenceSha256:digest(reference),reference}));
  return {kind:'synthetic',context:{...context},policy:{minCases:2,minSuccessPct:100,maxWER:0,maxClinicalErrors:zeroErrors()},expectedCases,
    results:expectedCases.map(row => ({caseId:row.caseId,audioSha256:row.audioSha256,referenceSha256:row.referenceSha256,context:{...context},status:'success',transcript:row.reference,review:{status:'reviewed',reviewerRef:'fictional-independent-reviewer',independent:true,referenceSha256:row.referenceSha256,transcriptSha256:row.referenceSha256,criticalErrors:0,errors:zeroErrors()}}))};
}
function held(p, blocker) {const result=evaluateBenchmark(p);assert.equal(result.outcome,'hold');assert.ok(result.blockers.includes(blocker),JSON.stringify(result));return result;}
function withTranscript(p, index, text) {p.results[index].transcript=text;p.results[index].review.transcriptSha256=digest(text);return p;}
function failure(p, index, status) {const {transcript,review,...base}=p.results[index];p.results[index]={...base,status};return p;}

test('exact words have zero errors and a reference denominator',()=>assert.deepEqual(wordErrors('one two','one two'),{N:2,I:0,D:0,S:0,WER:0}));
test('insertions, deletions and substitutions are measured separately',()=>{
  assert.deepEqual(wordErrors('one two','one new two'),{N:2,I:1,D:0,S:0,WER:0.5});
  assert.deepEqual(wordErrors('one two','one'),{N:2,I:0,D:1,S:0,WER:0.5});
  assert.deepEqual(wordErrors('one two','one three'),{N:2,I:0,D:0,S:1,WER:0.5});
});
test('ties choose substitutions before deletions and insertions',()=>assert.deepEqual(wordErrors('a b','b a'),{N:2,I:0,D:0,S:2,WER:1}));
test('empty references retain addition counts with undefined WER',()=>{
  assert.deepEqual(wordErrors('','unexpected words'),{N:0,I:2,D:0,S:0,WER:null});
  assert.deepEqual(wordErrors(' \n',''),{N:0,I:0,D:0,S:0,WER:null});
});
test('blank hypothesis counts every reference token as deleted',()=>assert.deepEqual(wordErrors('no change',''),{N:2,I:0,D:2,S:0,WER:1}));
test('WER can exceed one and is not clamped to a percentage ceiling',()=>assert.equal(wordErrors('one','one two three four').WER,3));
test('only canonical Unicode composition and whitespace are normalized',()=>assert.equal(wordErrors('cafe\u0301 \t unchanged','café\nunchanged').WER,0));
test('case, decimal points, units, punctuation and negation remain significant',()=>{
  assert.equal(wordErrors('No 0.5 mg.','no 05 mg').S,3);
  assert.equal(wordErrors('no change','change').D,1);
  assert.equal(wordErrors('５ mg','5 mg').S,1);
});
test('malformed text, hidden controls and ill-formed Unicode are rejected',()=>{
  for(const value of [null,123,{},'word\u0000','word\u0085','word\u200b','\ud800'])assert.throws(()=>wordErrors(value,'test'),TypeError);
});
test('text and token limits reject oversized inputs before alignment',()=>{
  assert.throws(()=>wordErrors('a'.repeat(20001),'a'),TypeError);
  assert.throws(()=>wordErrors('a '.repeat(1001),'a'),TypeError);
  assert.equal(wordErrors('a '.repeat(1000),'a '.repeat(1000)).WER,0);
});
test('synthetic benchmark meets explicit criteria without authorising action',()=>{
  const result=evaluateBenchmark(packet());assert.equal(result.outcome,'synthetic_criteria_met');assert.equal(result.authorisesAction,false);assert.equal(result.nativeAcceptance,false);
  assert.deepEqual(result.cases,{expected:2,success:2,failed:0,timeout:0,reviewed:2});assert.equal(result.successPct,100);assert.equal(result.successfulWordErrors.WER,0);assert.deepEqual(result.clinicalErrors,zeroErrors());assert.match(result.inputDigest,/^[0-9a-f]{64}$/);
});
test('service benchmark criteria only permit owner review, never acceptance',()=>{const p=packet();p.kind='service-benchmark';const r=evaluateBenchmark(p);assert.equal(r.outcome,'eligible_for_owner_decision');assert.equal(r.authorisesAction,false);assert.equal(r.nativeAcceptance,false);});
test('aggregate output contains no reference, hypothesis, case or reviewer labels',()=>{const p=packet();const encoded=JSON.stringify(evaluateBenchmark(p));for(const text of [p.expectedCases[0].reference,p.results[1].transcript,p.results[0].caseId,p.results[0].review.reviewerRef])assert.ok(!encoded.includes(text));});
test('same valid input is deterministic and left unmodified',()=>{const p=packet(),before=structuredClone(p);assert.deepEqual(evaluateBenchmark(p),evaluateBenchmark(p));assert.deepEqual(p,before);});
test('word counts aggregate by reference denominator, not average per-case WER',()=>{
  const p=packet();p.expectedCases[0].reference='one two';p.expectedCases[1].reference='a b c d e f g h';
  for(let i=0;i<2;i++){const row=p.expectedCases[i];row.referenceSha256=digest(row.reference);p.results[i].referenceSha256=row.referenceSha256;p.results[i].review.referenceSha256=row.referenceSha256;withTranscript(p,i,row.reference);}
  withTranscript(p,0,'one three');p.policy.maxWER=0.1;const r=evaluateBenchmark(p);assert.equal(r.successfulWordErrors.N,10);assert.equal(r.successfulWordErrors.S,1);assert.equal(r.successfulWordErrors.WER,0.1);assert.equal(r.outcome,'synthetic_criteria_met');
});
test('failure and timeout are counted separately with explicit successful denominator',()=>{
  for(const status of ['failed','timeout']){const p=failure(packet(),1,status);p.policy.minSuccessPct=50;const r=evaluateBenchmark(p);assert.equal(r.cases[status],1);assert.equal(r.successPct,50);assert.equal(r.successfulWordErrors.N,6);assert.equal(r.allReferenceWords,13);assert.equal(r.outcome,'synthetic_criteria_met');}
});
test('failure threshold cannot be hidden by zero-error successful cases',()=>held(failure(packet(),1,'failed'),'success_threshold'));
test('no successful reference denominator never establishes transcription accuracy',()=>{const p=failure(failure(packet(),0,'failed'),1,'timeout');p.policy.minSuccessPct=1;const r=held(p,'no_scored_reference');assert.equal(r.successfulWordErrors.WER,null);assert.equal(r.successfulWordErrors.N,0);});
test('missing, duplicate and additional cases invalidate the whole cohort',()=>{
  const variants=[p=>p.results.pop(),p=>p.results.push(structuredClone(p.results[0])),p=>p.results[1].caseId='unexpected',p=>p.expectedCases[1].caseId=p.expectedCases[0].caseId];
  for(const mutate of variants){const p=packet();mutate(p);const r=held(p,'cohort_coverage');assert.equal(r.successfulWordErrors,null);}
});
test('audio identity and reference identities cannot be swapped or changed',()=>{
  for(const mutate of [p=>p.results[0].audioSha256=digest('wrong'),p=>p.results[0].referenceSha256=digest('wrong')]){const p=packet();mutate(p);held(p,'case_binding');}
});
test('reference bytes must match the frozen expected hash',()=>{const p=packet();p.expectedCases[0].reference+=' altered';held(p,'reference_binding');});
test('every recognizer setting and source/cohort context must match exactly',()=>{
  for(const key of Object.keys(context)){const p=packet();p.results[0].context[key]=['sourceRevision','settingsDigest'].includes(key)?'b'.repeat(key==='sourceRevision'?40:64):'different';held(p,'context_binding');}
});
test('unknown review is held and never shown as zero clinical errors',()=>{const p=packet();p.results[0].review={status:'unknown'};const r=held(p,'review_missing');assert.equal(r.clinicalErrors,null);assert.equal(r.criticalErrors,null);assert.equal(r.cases.reviewed,1);});
test('independent review is required even when exact words match',()=>{const p=packet();p.results[0].review.independent=false;held(p,'review_not_independent');});
test('review binds the exact candidate and reference text',()=>{
  for(const field of ['transcriptSha256','referenceSha256']){const p=packet();p.results[0].review[field]=digest('different');held(p,'review_binding');}
});
test('critical errors hold regardless of generous word and category thresholds',()=>{const p=packet();p.results[0].review.criticalErrors=1;p.policy.maxWER=100;p.policy.maxClinicalErrors=Object.fromEntries(categories.map(k=>[k,100]));held(p,'critical_errors');});
test('each independently annotated clinical error category has an explicit threshold',()=>{
  for(const category of categories){const p=packet();p.results[0].review.errors[category]=1;held(p,'clinical_threshold');p.policy.maxClinicalErrors[category]=1;assert.equal(evaluateBenchmark(p).outcome,'synthetic_criteria_met');}
});
test('clinical error totals include every reviewed successful case',()=>{const p=packet();for(const r of p.results)r.review.errors.terminology=1;p.policy.maxClinicalErrors.terminology=2;assert.equal(evaluateBenchmark(p).clinicalErrors.terminology,2);});
test('policy explicitly bounds sample size and WER',()=>{const p=packet();p.policy.minCases=3;held(p,'sample_threshold');const q=withTranscript(packet(),0,'different');held(q,'wer_threshold');});
test('invalid, omitted or coercible policy values are rejected',()=>{
  const changes=[p=>delete p.policy.maxWER,p=>p.policy.maxWER=NaN,p=>p.policy.maxWER=-1,p=>p.policy.minCases=0,p=>p.policy.minCases=101,p=>p.policy.minSuccessPct=0,p=>p.policy.minSuccessPct=101,p=>p.policy.maxClinicalErrors.negation=-1,p=>p.policy.maxClinicalErrors.identifier='0'];
  for(const mutate of changes){const p=packet();mutate(p);held(p,'invalid_policy');}
});
test('malformed packet and unknown kind hold without returning partial statistics',()=>{for(const p of [null,{},[],{...packet(),kind:'native-approved'},{...packet(),additional:true}]){const r=held(p,'invalid_packet');assert.equal(r.cases,null);}});
test('empty and oversized cohorts do not qualify',()=>{const p=packet();p.expectedCases=[];p.results=[];held(p,'invalid_cohort');const q=packet();q.expectedCases=Array.from({length:101},()=>q.expectedCases[0]);held(q,'invalid_cohort');});
test('failure rows cannot smuggle a transcript or review into the output',()=>{const p=packet();p.results[0].status='failed';held(p,'invalid_result');});
test('malformed result, unknown status and missing success text are held',()=>{
  for(const mutate of [p=>p.results[0]=null,p=>p.results[0].status='unknown',p=>delete p.results[0].transcript,p=>p.results[0].transcript=0]){const p=packet();mutate(p);held(p,'invalid_result');}
});
test('malformed review counts and missing categories remain unknown',()=>{
  for(const mutate of [r=>r.criticalErrors=NaN,r=>r.errors.addition=-1,r=>delete r.errors.omission,r=>r.reviewerRef='',r=>r.errors.negation=null]){const p=packet();mutate(p.results[0].review);const r=held(p,'review_invalid');assert.equal(r.clinicalErrors,null);}
});
test('plain data only, with no inherited or accessor-based evidence',()=>{
  const p=packet();Object.setPrototypeOf(p.context,{extra:true});held(p,'invalid_packet');
  const q=packet();Object.defineProperty(q.policy,'maxWER',{get(){throw Error('must not execute');},enumerable:true});held(q,'invalid_policy');
});
test('result status accessors are rejected without executing the accessor',()=>{
  const p=packet();let accessed=false;Object.defineProperty(p.results[0],'status',{get(){accessed=true;throw Error('must not execute');},enumerable:true});
  held(p,'invalid_result');assert.equal(accessed,false);
});
test('custom array iteration cannot change scored rows without changing their digest',()=>{
  const p=packet(),successes=structuredClone(p.results);failure(p,0,'failed');p.results[Symbol.iterator]=function*(){yield* successes;};
  held(p,'invalid_cohort');
});
test('array accessors, holes, extra fields and custom prototypes are rejected before traversal',()=>{
  for(const field of ['expectedCases','results'])for(const mutate of [a=>Object.defineProperty(a,'0',{get(){throw Error('must not execute');},enumerable:true}),a=>delete a[0],a=>a.extra=true,a=>Object.setPrototypeOf(a,Object.create(Array.prototype))]){const p=packet();mutate(p[field]);held(p,'invalid_cohort');}
});
test('29 successes in 50 cases meets an exact 58 percent success threshold',()=>{
  const p=packet(),source=p.expectedCases[0],sample=p.results[0];p.policy.minCases=50;p.policy.minSuccessPct=58;
  p.expectedCases=Array.from({length:50},(_,i)=>({...source,caseId:`fictional-${i}`,audioSha256:digest(`fictional audio ${i}`)}));
  p.results=p.expectedCases.map(row=>({...structuredClone(sample),caseId:row.caseId,audioSha256:row.audioSha256}));for(let i=29;i<50;i++)failure(p,i,'failed');
  const r=evaluateBenchmark(p);assert.equal(r.successPct,58);assert.equal(r.outcome,'synthetic_criteria_met');
});
test('all-silent reference cohorts cannot become clinical accuracy evidence',()=>{
  const p=packet();for(let i=0;i<2;i++){p.expectedCases[i].reference='';p.expectedCases[i].referenceSha256=digest('');p.results[i].referenceSha256=digest('');p.results[i].review.referenceSha256=digest('');withTranscript(p,i,'');}
  held(p,'no_scored_reference');
});
test('an empty reference with unexpected output remains an insertion',()=>{
  const p=packet();p.expectedCases[0].reference='';p.expectedCases[0].referenceSha256=digest('');p.results[0].referenceSha256=digest('');p.results[0].review.referenceSha256=digest('');withTranscript(p,0,'unexpected');
  const r=held(p,'wer_threshold');assert.equal(r.successfulWordErrors.I,1);assert.equal(r.successfulWordErrors.N,7);
});
test('total comparison budget rejects a large cohort before partial metrics',()=>{
  const p=packet(),reference='a '.repeat(1000);p.expectedCases=Array.from({length:6},(_,i)=>({caseId:`fictional-long-${i}`,audioSha256:digest(`audio ${i}`),referenceSha256:digest(reference),reference}));
  p.results=p.expectedCases.map(row=>({...row,context:{...context},status:'success',transcript:reference,review:{status:'unknown'}}));for(const r of p.results)delete r.reference;
  const r=held(p,'comparison_limit');assert.equal(r.successfulWordErrors,null);
});

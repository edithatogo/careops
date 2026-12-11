// SPDX-License-Identifier: Apache-2.0
// Read-only benchmark evaluator. No recognizer call, transcript import or native approval.
import { createHash } from 'node:crypto';
import { validRef } from '../cd01/submission.mjs';
import { artifactDigest } from '../cd05/pilot.mjs';

const categories = ['terminology','medicationDose','identifier','negation','omission','addition'];
const contextKeys = ['sourceRevision','recognizer','model','modelVersion','locale','settingsDigest','cohortId'];
const bindingKeys = ['caseId','audioSha256','referenceSha256','context','status'];
const maxCases = 100, maxTokens = 1000, maxComparisons = 5_000_000;
const plain = v => v !== null && typeof v === 'object' && Object.getPrototypeOf(v) === Object.prototype;
// Evidence must be ordinary data, including enumerable own fields, not inherited values/getters.
const exact = (v, keys) => plain(v) && Reflect.ownKeys(v).length === keys.length && keys.every(k => {
  const d = Object.getOwnPropertyDescriptor(v, k);return d?.enumerable === true && Object.hasOwn(d, 'value');
});
const dataArray = v => Array.isArray(v) && Object.getPrototypeOf(v) === Array.prototype && v.length <= maxCases && Reflect.ownKeys(v).length === v.length+1 && Array.from({length:v.length},(_,i)=>Object.getOwnPropertyDescriptor(v,String(i))).every(d=>d?.enumerable===true && Object.hasOwn(d,'value'));
const sha = v => typeof v === 'string' && v.length === 64 && /^[0-9a-f]{64}$/.test(v);
const revision = v => typeof v === 'string' && [40,64].includes(v.length) && /^[0-9a-f]+$/.test(v);
const count = (v, max) => Number.isSafeInteger(v) && v >= 0 && v <= max;
const counts = (v, max) => exact(v,categories) && categories.every(k => count(v[k],max));
const hash = text => createHash('sha256').update(text).digest('hex');
const contextValid = v => exact(v,contextKeys) && revision(v.sourceRevision) && sha(v.settingsDigest) && ['recognizer','model','modelVersion','locale','cohortId'].every(k => validRef(v[k]));
const policyValid = p => exact(p,['minCases','minSuccessPct','maxWER','maxClinicalErrors']) && count(p.minCases,maxCases) && p.minCases > 0 && Number.isFinite(p.minSuccessPct) && p.minSuccessPct > 0 && p.minSuccessPct <= 100 && Number.isFinite(p.maxWER) && p.maxWER >= 0 && counts(p.maxClinicalErrors,1_000_000);
const zeroCounts = () => Object.fromEntries(categories.map(k => [k,0]));
function tokens(text) {
  if(typeof text !== 'string' || text.length > 20000 || !text.isWellFormed() || /[\u0000-\u0008\u000b\u000c\u000e-\u001f\u007f-\u009f]|\p{Cf}/u.test(text))throw new TypeError('invalid benchmark text');
  // Conservative, published normalization: NFC and whitespace only. Preserve case,
  // punctuation, decimals, units and negation; do not apply compatibility normalization.
  const normalized=text.normalize('NFC').trim(), result=normalized ? normalized.split(/\s+/u) : [];
  if(result.length > maxTokens)throw new TypeError('benchmark token limit');
  return result;
}
function align(reference,hypothesis) {
  // ponytail: bounded O(N*M) alignment, two typed rows; larger corpora need a qualified scorer.
  // Each cell holds cost, I, D, S. Ties prefer substitution, then deletion, then insertion.
  let previous=new Uint32Array((hypothesis.length+1)*4), current=new Uint32Array(previous.length);
  for(let j=0;j<=hypothesis.length;j++){previous[j*4]=j;previous[j*4+1]=j;}
  for(let i=1;i<=reference.length;i++){
    current[0]=i;current[1]=0;current[2]=i;current[3]=0;
    for(let j=1;j<=hypothesis.length;j++){
      const at=j*4, diagonal=at-4, same=reference[i-1]===hypothesis[j-1];
      let from=previous, source=diagonal, change=same?0:3, cost=previous[diagonal]+(same?0:1);
      if(previous[at]+1<cost){source=at;change=2;cost=previous[at]+1;}
      if(current[diagonal]+1<cost){from=current;source=diagonal;change=1;cost=current[diagonal]+1;}
      current[at]=cost;
      for(let k=1;k<=3;k++)current[at+k]=from[source+k]+(change===k?1:0);
    }
    [previous,current]=[current,previous];
  }
  const at=hypothesis.length*4, N=reference.length, I=previous[at+1], D=previous[at+2], S=previous[at+3];
  return {N,I,D,S,WER:N?(I+D+S)/N:null};
}
export function wordErrors(reference,hypothesis) {return align(tokens(reference),tokens(hypothesis));}

/** Packet kinds are labels, not authenticated authority. Reference hashes cover raw UTF-8.
 * A result is success + transcript + review, or failed/timeout with no transcript/review.
 * Review is {status:'unknown'} or exact reviewed evidence bound to both text hashes.
 * WER/maxWER are ratios, successPct/minSuccessPct are percentages. Category counts
 * are human annotations and can overlap; critical errors always hold. Scorer correctness
 * does not establish that source audio, annotations or service provenance are authentic.
 */
export function evaluateBenchmark(packet) {
  const result={outcome:'hold',authorisesAction:false,nativeAcceptance:false,kind:null,inputDigest:null,cases:null,allReferenceWords:null,successPct:null,successfulWordErrors:null,clinicalErrors:null,criticalErrors:null,blockers:[]};
  const stop=code=>{result.blockers.push(code);return result;};
  const block=code=>{if(!result.blockers.includes(code))result.blockers.push(code);};
  if(!exact(packet,['kind','context','policy','expectedCases','results']) || !['synthetic','service-benchmark'].includes(packet.kind) || !contextValid(packet.context))return stop('invalid_packet');
  if(!policyValid(packet.policy))return stop('invalid_policy');
  if(!dataArray(packet.expectedCases) || packet.expectedCases.length < 1 || !dataArray(packet.results))return stop('invalid_cohort');
  const expected=new Map(), prepared=[];let allReferenceWords=0,comparisons=0;
  for(const row of packet.expectedCases){
    if(!exact(row,['caseId','audioSha256','referenceSha256','reference']) || !validRef(row.caseId) || !sha(row.audioSha256) || !sha(row.referenceSha256))return stop('invalid_cohort');
    if(expected.has(row.caseId))return stop('cohort_coverage');
    let words;try{words=tokens(row.reference);}catch{return stop('invalid_cohort');}
    if(hash(row.reference)!==row.referenceSha256)return stop('reference_binding');
    expected.set(row.caseId,{...row,words});allReferenceWords+=words.length;
  }
  const seen=new Set();
  for(const row of packet.results){
    const status=plain(row)?Object.getOwnPropertyDescriptor(row,'status')?.value:undefined;
    if(!['success','failed','timeout'].includes(status) || !exact(row,status==='success'?[...bindingKeys,'transcript','review']:bindingKeys) || !validRef(row.caseId) || !sha(row.audioSha256) || !sha(row.referenceSha256) || !contextValid(row.context))return stop('invalid_result');
    if(seen.has(row.caseId) || !expected.has(row.caseId))return stop('cohort_coverage');
    seen.add(row.caseId);const source=expected.get(row.caseId);
    if(row.audioSha256!==source.audioSha256 || row.referenceSha256!==source.referenceSha256)return stop('case_binding');
    if(!contextKeys.every(k=>row.context[k]===packet.context[k]))return stop('context_binding');
    let words=null;
    if(row.status==='success'){
      try{words=tokens(row.transcript);}catch{return stop('invalid_result');}
      comparisons+=source.words.length*words.length;
      if(comparisons>maxComparisons)return stop('comparison_limit');
      const review=row.review;
      if(!(exact(review,['status']) && review.status==='unknown') && !(exact(review,['status','reviewerRef','independent','referenceSha256','transcriptSha256','criticalErrors','errors']) && review.status==='reviewed' && validRef(review.reviewerRef) && typeof review.independent==='boolean' && sha(review.referenceSha256) && sha(review.transcriptSha256) && count(review.criticalErrors,10000) && counts(review.errors,10000)))return stop('review_invalid');
    }
    prepared.push({row,source,words});
  }
  if(seen.size!==expected.size)return stop('cohort_coverage');
  result.kind=packet.kind;result.inputDigest=artifactDigest(packet);
  result.cases={expected:expected.size,success:0,failed:0,timeout:0,reviewed:0};
  result.allReferenceWords=allReferenceWords;result.successfulWordErrors={N:0,I:0,D:0,S:0,WER:null};
  const clinicalErrors=zeroCounts();let criticalErrors=0;
  for(const {row,source,words} of prepared){
    result.cases[row.status]++;
    if(row.status!=='success')continue;
    const score=align(source.words,words);
    for(const k of ['N','I','D','S'])result.successfulWordErrors[k]+=score[k];
    const review=row.review;
    if(review.status==='unknown'){block('review_missing');continue;}
    if(!review.independent){block('review_not_independent');continue;}
    if(review.referenceSha256!==source.referenceSha256 || review.transcriptSha256!==hash(row.transcript)){block('review_binding');continue;}
    result.cases.reviewed++;criticalErrors+=review.criticalErrors;
    for(const k of categories)clinicalErrors[k]+=review.errors[k];
  }
  const {N,I,D,S}=result.successfulWordErrors;
  result.successfulWordErrors.WER=N?(I+D+S)/N:null;
  result.successPct=result.cases.success*100/result.cases.expected;
  if(result.cases.reviewed===result.cases.success){result.clinicalErrors=clinicalErrors;result.criticalErrors=criticalErrors;}
  if(criticalErrors>0)block('critical_errors');
  if(result.cases.expected<packet.policy.minCases)block('sample_threshold');
  if(result.cases.success*100<packet.policy.minSuccessPct*result.cases.expected)block('success_threshold');
  if(!N)block('no_scored_reference');else if(result.successfulWordErrors.WER>packet.policy.maxWER)block('wer_threshold');
  if(categories.some(k=>clinicalErrors[k]>packet.policy.maxClinicalErrors[k]))block('clinical_threshold');
  if(!result.blockers.length)result.outcome=packet.kind==='synthetic'?'synthetic_criteria_met':'eligible_for_owner_decision';
  return result;
}

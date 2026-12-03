/* Non-delivery technical request pilot. Assessment and mapping are read-only. */
import {effectsDigest} from '../review-intelligence/assessment-effects.mjs';
const text=x=>typeof x==='string'&&x.trim().length>0;
const equal=(a,b)=>effectsDigest(a)===effectsDigest(b);
export function requestFingerprint(row){return effectsDigest(Object.fromEntries(['RequestKey','RequestDedupeKey','ReviewContextKey','AssessmentKey','ExpectationVersionKey','RequirementKey','ScopeKey','DueDate'].map(k=>[k,row[k]])));}
export function planTechnicalRequest({parents,ownerIdentityRef,requestKey,startAt}){
 const{expectation:e,context:c,assessment:a,mapping:m,evidence:v,requirement:r}=parents;
 if(e?.RecordNature!=='synthetic-fixture'||e.ApprovalState!=='synthetic-fixture'||e.PublisherObligation!==false
  ||e.SourceKind!=='SyntheticFixture'||!e.ScopeKey?.startsWith('scope:synthetic-'))throw Error('SYNTHETIC_EXPECTATION_REQUIRED');
 if(a?.Applicability!=='Unknown'||a.Outcome!=='Unknown'||m?.MappingState!=='Proposed')throw Error('UNKNOWN_ASSESSMENT_AND_PROPOSED_MAPPING_REQUIRED');
 if(e.RequirementKey!==r?.RequirementKey||e.ScopeKey!==c?.ScopeKey||a.RequirementKey!==r.RequirementKey
  ||a.ReviewContextKey!==c.ReviewContextKey||m.RequirementKey!==r.RequirementKey
  ||m.ReviewContextKey!==c.ReviewContextKey||m.EvidenceVersionKey!==v?.EvidenceVersionKey)throw Error('EXACT_REQUEST_GRAPH_REQUIRED');
 for(const row of [e,c,a,m,v,r])if(!Number.isInteger(row.Id)||row.Id<1)throw Error('EXACT_NATIVE_PARENT_ID_REQUIRED');
 for(const value of [e.ExpectationVersionKey,c.ReviewContextKey,a.AssessmentKey,m.MappingKey,v.EvidenceVersionKey,v.ExactVersion,r.EditionKey,r.CaptureKey,r.SourceSHA256])if(!text(value))throw Error('EXACT_SOURCE_VERSION_REQUIRED');
 if(!/^[a-f0-9]{64}$/.test(r.SourceSHA256))throw Error('EXACT_SOURCE_HASH_REQUIRED');
 const guid='[a-f0-9]{8}-(?:[a-f0-9]{4}-){3}[a-f0-9]{12}';
 if(!text(ownerIdentityRef)||!new RegExp('^aad:'+guid+':'+guid+'$','i').test(ownerIdentityRef))throw Error('VERIFIED_TECHNICAL_OWNER_REQUIRED');
 if(!text(requestKey)||!requestKey.startsWith('request:')||!requestKey.includes(':technical-')||requestKey.length>190)throw Error('SEPARATE_TECHNICAL_REQUEST_KEY_REQUIRED');
 if(typeof startAt!=='string'||!/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$/.test(startAt)||!Number.isFinite(Date.parse(startAt))||new Date(startAt).toISOString()!==startAt.replace('Z','.000Z'))throw Error('EXACT_START_INSTANT_REQUIRED');
 const due=new Date(Date.parse(startAt)+86400000).toISOString().slice(0,10)+'T00:00:00Z';
 const request={Title:'Synthetic technical response workflow; no clinical acceptance',RequestKey:requestKey,RequestDedupeKey:'dedupe:'+requestKey,ReviewContextKey:c.ReviewContextKey,AssessmentKey:a.AssessmentKey,ExpectationVersionKey:e.ExpectationVersionKey,RequirementKey:r.RequirementKey,ScopeKey:e.ScopeKey,ResponsibleRoleRef:ownerIdentityRef,DelegateRoleRefsJSON:'[]',RequestedAt:startAt,DueDate:due,RequestState:'open',ClosureDetailsJSON:null,ReviewContextLinkId:c.Id,AssessmentLinkId:a.Id,RequirementLinkId:r.Id,ExpectationVersionLinkId:e.Id};request.RequestFingerprint=requestFingerprint(request);
 const actor='agent:cli-technical-validation',assignmentKey=requestKey+':assigned',states=['received','reviewed','accepted'];
 const assignment={AssignmentEventKey:assignmentKey,RequestKey:requestKey,OwnerIdentityRef:ownerIdentityRef,DelegateRoleRefs:[],EffectiveAt:startAt,PreviousAssignmentEventKey:null,Reason:'Owner-only technical custody for a synthetic request. No service appointment or message delivery.'};
 const eventPlans=[{EventKey:assignmentKey,EventKind:'Assignment',AssignmentEventKey:assignmentKey,RequestKey:requestKey,OwnerIdentityRef:ownerIdentityRef,DelegateRoleRefsJSON:'[]',EffectiveAt:startAt,OccurredAt:startAt,ActorIdentityRef:actor,ActorRoleRef:'synthetic:technical-validator',Reason:assignment.Reason,PreviousEventKey:null,EventPayloadJSON:JSON.stringify(assignment)}];
 for(const[index,state]of states.entries()){const key=requestKey+':'+state,previous=index?requestKey+':'+states[index-1]:null,at=new Date(Date.parse(startAt)+(index+1)*1000).toISOString().replace('.000Z','Z');const contract={ResponseEventKey:key,RequestKey:requestKey,EvidenceVersionKey:v.EvidenceVersionKey,MappingKey:m.MappingKey,State:state,OccurredAt:at,ActorIdentityRef:actor,PreviousResponseEventKey:previous,TechnicalOnly:true,HumanReviewClaimed:false};if(state!=='received')Object.assign(contract,{DecisionRef:requestKey+':technical-review',Rationale:'Technical verification of the exact synthetic evidence representation and links only. No clinical sufficiency, service approval or requirement-met decision.'});eventPlans.push({Title:'Synthetic technical response: '+state,EventKey:key,EventKind:'Response',RequestKey:requestKey,ResponseEventKey:key,ResponseState:state,MappingKey:m.MappingKey,EvidenceVersionKey:v.EvidenceVersionKey,OccurredAt:at,ActorIdentityRef:actor,ActorRoleRef:'synthetic:technical-validator',PreviousEventKey:previous,DecisionRef:contract.DecisionRef??null,Rationale:contract.Rationale??null,SourceLocator:'Synthetic technical case; exact evidence identity retained in EventPayloadJSON.',EventPayloadJSON:JSON.stringify(contract),MappingLinkId:m.Id,EvidenceVersionLinkId:v.Id});}
 eventPlans[0].Title='Synthetic technical request assignment';
 const closure={CompletedAt:new Date(Date.parse(startAt)+4000).toISOString().replace('.000Z','Z'),CompletedByIdentityRef:actor,CompletionDecisionRef:requestKey+':technical-review',CompletionRationale:'Technical receipt/review/link verification complete for the synthetic request only. Assessment remains Unknown and mapping Proposed.',TechnicalOnly:true,HumanReviewClaimed:false};
 return{kind:'synthetic-technical-request-lifecycle',request,eventPlans,closure,completedRequest:{...request,RequestState:'completed',ClosureDetailsJSON:JSON.stringify(closure)},assessmentWrites:0,mappingWrites:0,deliveryEnabled:false};
}
export function classifyRequestReplay(payload,rows,keyField){
 if(!Array.isArray(rows)||!['RequestKey','EventKey'].includes(keyField)||!text(payload?.[keyField]))throw Error('COMPLETE_REQUEST_KEY_QUERY_REQUIRED');
 if(!rows.length)return{result:'create-once',writes:1};
 if(rows.length!==1||rows[0][keyField]!==payload[keyField])throw Error('REQUEST_KEY_CARDINALITY_CONFLICT');
 for(const[key,value]of Object.entries(payload)){
  const actual=rows[0][key];if(actual===undefined)throw Error('REQUEST_FIELD_MISSING:'+key);
  const json=key.endsWith('JSON')&&value!==null;
  if(!equal(json?JSON.parse(actual):actual,json?JSON.parse(value):value))throw Error('CONDITIONAL_REQUEST_CONFLICT:'+key);
 }
 return{result:'unchanged-replay',writes:0};
}

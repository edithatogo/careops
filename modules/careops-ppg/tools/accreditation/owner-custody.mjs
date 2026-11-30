/* Plan technical custody for the verified owner of an explicitly synthetic case.
   Pure validation only; no authentication, IO or operational authority grant. */
import {projectNativeVersionHistory} from './expectation-version.mjs';
const guid=value=>typeof value==='string'&&/^[a-f0-9]{8}-(?:[a-f0-9]{4}-){3}[a-f0-9]{12}$/i.test(value);
const same=(a,b)=>typeof a==='string'&&typeof b==='string'&&a.toLowerCase()===b.toLowerCase();
const canonical=value=>Array.isArray(value)?'['+value.map(canonical).join(',')+']':value&&typeof value==='object'?'{'+Object.keys(value).sort().map(key=>JSON.stringify(key)+':'+canonical(value[key])).join(',')+'}':JSON.stringify(value);
export function planOwnerCustody({expectation,account,nativeUser,identityProof,instruction,fields,bindings}){
 if(!expectation||expectation.RecordNature!=='synthetic-fixture'||expectation.ApprovalState!=='synthetic-fixture'
  ||expectation.SourceKind!=='SyntheticFixture'||expectation.PublisherObligation!==false
  ||typeof expectation.ScopeKey!=='string'||!expectation.ScopeKey.startsWith('scope:synthetic-'))throw Error('SYNTHETIC_TECHNICAL_SCOPE_REQUIRED');
 if(identityProof?.identityMetadataMatches!==true||!guid(account?.tenantId)||!guid(account?.objectId)
  ||!same(nativeUser?.Email,account?.username)||!Number.isInteger(nativeUser?.Id)||nativeUser.Id<1)throw Error('CURRENT_OWNER_IDENTITY_UNVERIFIED');
 if(instruction?.ownerOnlyConfirmed!==true||instruction?.technicalOnly!==true
  ||instruction.quote!=='Just keep this with me at the moment.'||typeof instruction.sourceKey!=='string'
  ||!instruction.sourceKey.trim()||typeof instruction.date!=='string'||!/^\d{4}-\d{2}-\d{2}$/.test(instruction.date)
  ||!Number.isFinite(Date.parse(instruction.date+'T00:00:00Z'))
  ||new Date(instruction.date+'T00:00:00Z').toISOString().slice(0,10)!==instruction.date)throw Error('EXPLICIT_OWNER_SCOPE_DIRECTION_REQUIRED');
 if(!Array.isArray(fields)||!guid(bindings?.expectationsListId)||!guid(bindings?.requirementsListId)
  ||!Number.isInteger(expectation.Id)||expectation.Id<1||!Number.isInteger(expectation.RequirementLinkId)||expectation.RequirementLinkId<1)throw Error('EXACT_CUSTODY_BINDINGS_REQUIRED');
 for(const name of ['ExpectationVersionKey','RequirementKey'])if(typeof expectation[name]!=='string'||!expectation[name].trim()||expectation[name].length>255)throw Error('EXACT_CUSTODY_PARENT_KEY_REQUIRED');
 const key=fields.filter(f=>f.InternalName==='ResponsibilityKey');
 if(key.length!==1||key[0].TypeAsString!=='Text'||key[0].Indexed!==true||key[0].EnforceUniqueValues!==true)throw Error('CUSTODY_STABLE_KEY_UNQUALIFIED');
 for(const [name,value]of [['ResponsibilityType','evidence-custodian'],['AssignmentState','current-confirmed'],['IdentityKind','person']]){
  const f=fields.find(x=>x.InternalName===name),choices=f?.Choices?.results??f?.Choices;
  if(f?.TypeAsString!=='Choice'||!Array.isArray(choices)||!choices.includes(value))throw Error('CUSTODY_CHOICE_SCHEMA_DIFFERS');
 }
 if(fields.find(f=>f.InternalName==='IdentityRef')?.TypeAsString!=='Text')throw Error('TEXT_IDENTITY_REFERENCE_REQUIRED');
 for(const [name,target,keyName]of [['ExpectationVersionLink',bindings.expectationsListId,'ExpectationVersionKey'],['RequirementLink',bindings.requirementsListId,'RequirementKey']]){
  const f=fields.find(x=>x.InternalName===name);
  if(f?.TypeAsString!=='Lookup'||typeof f.LookupList!=='string'||!same(f.LookupList.replace(/[{}]/g,''),target)
   ||f.LookupField!==keyName||f.Indexed!==true)throw Error('CUSTODY_LOOKUP_SCHEMA_DIFFERS');
 }
 const identityRef='aad:'+account.tenantId.toLowerCase()+':'+account.objectId.toLowerCase();
 const payload={Title:'Owner-only technical evidence custodian (synthetic case)',ResponsibilityKey:'responsibility:'+expectation.ExpectationVersionKey+':owner-custody',ExpectationVersionKey:expectation.ExpectationVersionKey,RequirementKey:expectation.RequirementKey,ScopeKey:expectation.ScopeKey,ResponsibilityType:'evidence-custodian',AssignmentState:'current-confirmed',IdentityRef:identityRef,IdentityKind:'person',UnknownReason:null,EffectiveFrom:instruction.date+'T00:00:00Z',EffectiveTo:null,SourceItemKey:instruction.sourceKey,SourceVersion:'direct-user-instruction-v1',SourceLocator:'Current chat owner-only direction on '+instruction.date+': "'+instruction.quote+'" Technical custody of this synthetic expectation only, until that scope changes. No clinical/service accountability, historical role or substantive assessment approval is asserted.',AuthorIdentityRef:identityRef,ExpectationVersionLinkId:expectation.Id,RequirementLinkId:expectation.RequirementLinkId};
 if(payload.ResponsibilityKey.length>255)throw Error('CUSTODY_KEY_TOO_LONG');
 for(const name of Object.keys(payload))if(!fields.some(f=>f.InternalName===name||name.endsWith('Id')&&f.InternalName===name.slice(0,-2)&&f.TypeAsString==='Lookup'))throw Error('CUSTODY_FIELD_MISSING:'+name);
 return payload;
}
export function classifyCustodyReplay(payload,rows){
 if(!Array.isArray(rows))throw Error('COMPLETE_CUSTODY_QUERY_REQUIRED');
 if(rows.length===0)return {result:'create-once',writes:1};
 if(rows.length!==1||rows[0].ResponsibilityKey!==payload.ResponsibilityKey)throw Error('CUSTODY_KEY_CARDINALITY_CONFLICT');
 for(const [key,value]of Object.entries(payload))if(canonical(rows[0][key])!==canonical(value))throw Error('CONDITIONAL_CUSTODY_CONFLICT:'+key);
 return {result:'unchanged-replay',writes:0};
}

// Append maintenance provenance without replacing the user's instruction or
// changing any role, identity, effective period, source or parent association.
export function planCustodyClarification({expected,current,clarification}){
 classifyCustodyReplay(expected,[current]);
 if(expected.ResponsibilityType!=='evidence-custodian'||expected.IdentityKind!=='person'
  ||expected.AssignmentState!=='current-confirmed'||!expected.ScopeKey?.startsWith('scope:synthetic-')
  ||expected.SourceVersion!=='direct-user-instruction-v1'||typeof expected.SourceLocator!=='string'
  ||!expected.SourceLocator.trim())throw Error('TECHNICAL_CUSTODY_SCOPE_REQUIRED');
 if(!Number.isInteger(current.Id)||current.Id<1||!/^"[1-9]\d*"$/.test(current.__metadata?.etag??''))throw Error('CONDITIONAL_CUSTODY_PREIMAGE_REQUIRED');
 if(typeof clarification!=='string'||clarification!==clarification.trim()||!clarification
  ||clarification.length>1000||/[\u0000-\u001f\u007f]/.test(clarification))throw Error('TECHNICAL_CLARIFICATION_REQUIRED');
 const sourceLocator=expected.SourceLocator+' Technical maintenance: '+clarification;
 return {itemId:current.Id,ifMatch:current.__metadata.etag,patch:{SourceLocator:sourceLocator},payload:{...expected,SourceLocator:sourceLocator}};
}

export function verifyCustodyHistoryAppend({before,after,siteUrl}){
 const original=projectNativeVersionHistory(before,{siteUrl});
 const history=projectNativeVersionHistory(after,{siteUrl});
 if(original.length!==1||history.length!==2)throw Error('EXACT_TWO_STATE_HISTORY_REQUIRED');
 const previous=history.find(r=>r.VersionId===original[0].VersionId);
 const current=history.find(r=>r.IsCurrentVersion===true);
 if(!previous||previous.VersionLabel!=='1.0'||current?.VersionLabel!=='2.0')throw Error('CUSTODY_HISTORY_LABELS');
 const expected=structuredClone(original[0]),actual=structuredClone(previous);
 for(const key of ['IsCurrentVersion','OData__x005f_IsCurrentVersion']){
  if(expected[key]!==true||actual[key]!==false)throw Error('CUSTODY_HISTORY_CURRENT_FLAG');
  expected[key]=false;
 }
 // These two live storage metrics were observed identical on both history
 // entries after the append. Retain them in the export, but do not claim them
 // immutable version content. No stored role, source, author or body is omitted.
 for(const row of [...original,...history]){
  if(!Number.isInteger(row.SMTotalSize?.LookupId)||row.SMTotalSize.LookupId<0
   ||row.SMTotalSize.LookupValue!==''||typeof row.SMLastModifiedDate!=='string'
   ||!Number.isFinite(Date.parse(row.SMLastModifiedDate)))throw Error('CUSTODY_STORAGE_METRIC_SHAPE');
 }
 for(const key of ['SMTotalSize','SMLastModifiedDate']){
  if(canonical(previous[key])!==canonical(current[key]))throw Error('CUSTODY_STORAGE_METRIC_NOT_SHARED');
  delete expected[key];delete actual[key];
 }
 if(canonical(expected)!==canonical(actual))throw Error('ORIGINAL_CUSTODY_HISTORY_CHANGED');
 return {originalVersionPreserved:true,labels:['1.0','2.0'],liveStorageMetricsComparedSeparately:true};
}

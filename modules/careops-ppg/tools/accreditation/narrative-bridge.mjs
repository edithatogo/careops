/* Bridge legacy typed narrative fields without rewriting their body/history. */
import{effectsDigest}from'../review-intelligence/assessment-effects.mjs';
import{projectNativeVersionHistory}from'./expectation-version.mjs';
const equal=(a,b)=>effectsDigest(a)===effectsDigest(b);
const text=x=>typeof x==='string'&&!!x.trim();
const identity=['NarrativeKey','NarrativeVersionKey','AssessmentKey','RequirementKey','ScopeKey','ReviewContextKey'];
function decode(row){
 for(const key of [...identity,'NarrativeBody','EditedByIdentityRef','EditedAt'])if(!text(row?.[key]))throw Error('LEGACY_NARRATIVE_PROVENANCE_INCOMPLETE:'+key);
 if(row.HumanEdited!==true||!row.ScopeKey.startsWith('scope:synthetic-')||!Number.isFinite(Date.parse(row.EditedAt)))throw Error('QUALIFIED_SYNTHETIC_NARRATIVE_REQUIRED');
 const record=Object.fromEntries(identity.map(k=>[k,row[k]]));Object.assign(record,{Body:row.NarrativeBody,HumanEdited:row.HumanEdited,EditedByIdentityRef:row.EditedByIdentityRef,EditedAt:row.EditedAt,SupersedesVersionKey:row.SupersedesVersionKey});
 for(const[name,key]of[['Citations','CitationsJSON'],['GapRefs','GapRefsJSON'],['ImprovementRefs','ImprovementRefsJSON']]){if(typeof row[key]!=='string')throw Error('EXPLICIT_NARRATIVE_COLLECTION_REQUIRED');const values=JSON.parse(row[key]);if(!Array.isArray(values))throw Error('NARRATIVE_COLLECTION_SHAPE');record[name]=values;}
 const raw=record.Citations;
 if(raw.some(c=>c?.kind!==undefined)){
  if(raw.some(c=>!['requirement-source','synthetic-evidence'].includes(c?.kind)))throw Error('UNRESOLVED_LEGACY_CITATION_KIND');
  const sources=raw.filter(c=>c.kind==='requirement-source');
  for(const c of sources)if(['requirementKey','editionKey','captureKey','fileUniqueId','locator'].some(k=>!text(c[k]))||!Number.isInteger(c.itemId)||c.itemId<1||c.requirementKey!==row.RequirementKey)throw Error('LEGACY_REQUIREMENT_SOURCE_INCOMPLETE');
  const evidence=raw.filter(c=>c.kind==='synthetic-evidence');
  for(const c of evidence)if(!/^[a-f0-9]{64}$/.test(c.sha256??''))throw Error('LEGACY_EVIDENCE_HASH_REQUIRED');
  record.CitationProvenanceJSON=row.CitationsJSON;
  record.RequirementSourceReferences=structuredClone(sources);
  record.Citations=evidence.map(c=>({MappingKey:c.mappingKey,EvidenceVersionKey:c.evidenceVersionKey,Locator:c.locator,SourceSHA256:c.sha256}));
 }
 if(!record.Citations.length||record.Citations.some(c=>!c||['MappingKey','EvidenceVersionKey','Locator'].some(k=>!text(c[k])))||[...record.GapRefs,...record.ImprovementRefs].some(v=>!text(v)))throw Error('EXACT_NARRATIVE_REFERENCE_REQUIRED');
 if(record.SupersedesVersionKey!==null&&!text(record.SupersedesVersionKey))throw Error('EXPLICIT_NARRATIVE_PREDECESSOR_REQUIRED');
 return record;
}
export function planNarrativeBridge({current,history,siteUrl,successorKey,editedAt}){
 const rows=projectNativeVersionHistory(history,{siteUrl});
 if(!Number.isInteger(current?.Id)||!/^"[1-9]\d*"$/.test(current.__metadata?.etag??''))throw Error('CONDITIONAL_NARRATIVE_PREIMAGE_REQUIRED');
 const label=current.OData__UIVersionString??current.VersionLabel;
 if(typeof label!=='string'||!/^\d+\.0$/.test(label))throw Error('QUALIFIED_MAJOR_VERSION_HISTORY_REQUIRED');
 const major=Number(label.split('.')[0]);
 if(!Number.isSafeInteger(major)||major<1||major>1000||rows.length!==major
  ||Array.from({length:major},(_,i)=>(i+1)+'.0').some(v=>!rows.some(r=>r.VersionLabel===v)))throw Error('COMPLETE_NATIVE_NARRATIVE_HISTORY_REQUIRED');
 const groups=new Map();for(const row of rows){if(!text(row.NarrativeVersionKey))throw Error('UNRESOLVED_NATIVE_NARRATIVE_VERSION');const previous=groups.get(row.NarrativeVersionKey);if(!previous||previous.VersionId<row.VersionId)groups.set(row.NarrativeVersionKey,row);}
 const trail=[],seen=new Set();let key=current.NarrativeVersionKey;while(key!==null){if(!text(key)||seen.has(key)||!groups.has(key))throw Error('NARRATIVE_HISTORY_BOUNDARY');seen.add(key);const row=groups.get(key);trail.unshift({record:decode(row),sourceNativeVersionId:row.VersionId,sourceNativeVersionLabel:row.VersionLabel});key=row.SupersedesVersionKey;}
 if(seen.size!==groups.size)throw Error('ORPHAN_NARRATIVE_VERSION');
 const records=trail.map((entry,index)=>({...entry.record,VersionNumber:index+1}));for(const record of records){for(const name of ['NarrativeKey','AssessmentKey','RequirementKey','ScopeKey','ReviewContextKey'])if(record[name]!==current[name])throw Error('NARRATIVE_IDENTITY_CHANGED');}
 for(let i=1;i<records.length;i++)if(Date.parse(records[i].EditedAt)<Date.parse(records[i-1].EditedAt))throw Error('NARRATIVE_CHRONOLOGY_REVERSED');
 const latest=records.at(-1),{VersionNumber:versionNumber,...latestFields}=latest;
 if(!equal(latestFields,decode(current)))throw Error('CURRENT_NARRATIVE_DIFFERS_FROM_HISTORY');
 if(current.ContractNarrativeJSON!==null&&current.ContractNarrativeJSON!==''&&(!text(current.ContractNarrativeJSON)||!equal(JSON.parse(current.ContractNarrativeJSON),latest)))throw Error('EXISTING_NARRATIVE_CONTRACT_CONFLICT');
 if(!text(successorKey)||successorKey.length>255||groups.has(successorKey)||!successorKey.startsWith(current.NarrativeKey+':'))throw Error('SEPARATE_NARRATIVE_SUCCESSOR_KEY_REQUIRED');
 if(typeof editedAt!=='string'||!/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$/.test(editedAt)||!Number.isFinite(Date.parse(editedAt))||new Date(editedAt).toISOString()!==editedAt.replace('Z','.000Z')||Date.parse(editedAt)<Date.parse(latest.EditedAt))throw Error('EXACT_NARRATIVE_EDIT_TIME_REQUIRED');
 const successor={...structuredClone(latest),NarrativeVersionKey:successorKey,VersionNumber:latest.VersionNumber+1,SupersedesVersionKey:latest.NarrativeVersionKey,EditedByIdentityRef:'agent:cli-technical-migration',EditedAt:editedAt,TechnicalOnly:true,HumanReviewClaimed:false,PreservedFromNarrativeVersionKey:latest.NarrativeVersionKey};
 return{records,qualifiedSources:trail.map(({record,...source})=>({...source,narrativeVersionKey:record.NarrativeVersionKey})),retainedNativeRepresentations:rows.map(r=>({nativeVersionId:r.VersionId,label:r.VersionLabel,narrativeVersionKey:r.NarrativeVersionKey,editProvenanceComplete:r.HumanEdited===true&&text(r.EditedAt)&&text(r.EditedByIdentityRef)})),bridgePatch:{ContractNarrativeJSON:JSON.stringify(latest)},bridgeIfMatch:current.__metadata.etag,successor};
}
export function nativeNarrativePayload(record,lookupIds,{title}){
 const result={Title:title,...Object.fromEntries(identity.map(k=>[k,record[k]])),NarrativeBody:record.Body,HumanEdited:record.HumanEdited,EditedByIdentityRef:record.EditedByIdentityRef,EditedAt:record.EditedAt,SupersedesVersionKey:record.SupersedesVersionKey,CitationsJSON:record.CitationProvenanceJSON??JSON.stringify(record.Citations),GapRefsJSON:JSON.stringify(record.GapRefs),ImprovementRefsJSON:JSON.stringify(record.ImprovementRefs),ContractNarrativeJSON:JSON.stringify(record)};
 for(const name of ['ReviewContextLinkId','AssessmentLinkId','RequirementLinkId']){if(!Number.isInteger(lookupIds[name])||lookupIds[name]<1)throw Error('EXACT_NARRATIVE_LOOKUP_REQUIRED');result[name]=lookupIds[name];}return result;
}
export function classifyNarrativeReplay(payload,rows){if(!Array.isArray(rows)||!text(payload.NarrativeVersionKey))throw Error('COMPLETE_NARRATIVE_KEY_QUERY_REQUIRED');if(!rows.length)return{result:'create-once',writes:1};if(rows.length!==1||rows[0].NarrativeVersionKey!==payload.NarrativeVersionKey)throw Error('NARRATIVE_KEY_CARDINALITY_CONFLICT');for(const[key,value]of Object.entries(payload)){if(rows[0][key]===undefined)throw Error('NARRATIVE_FIELD_MISSING:'+key);const json=key.endsWith('JSON')&&value!==null;if(!equal(json?JSON.parse(rows[0][key]):rows[0][key],json?JSON.parse(value):value))throw Error('CONDITIONAL_NARRATIVE_CONFLICT:'+key);}return{result:'unchanged-replay',writes:0};}
export function verifyNarrativeHistoryPreserved({before,after,siteUrl}){
 const old=projectNativeVersionHistory(before,{siteUrl}),now=projectNativeVersionHistory(after,{siteUrl});
 if(now.length!==old.length+1)throw Error('NARRATIVE_HISTORY_APPEND_COUNT');
 for(const history of [old,now]){
  if(Array.from({length:history.length},(_,i)=>(i+1)+'.0').some(label=>!history.some(r=>r.VersionLabel===label))
   ||history.filter(r=>r.IsCurrentVersion===true).length!==1
   ||history.find(r=>r.IsCurrentVersion===true)?.VersionLabel!==history.length+'.0'
   ||history.find(r=>r.IsCurrentVersion===true)?.OData__x005f_IsCurrentVersion!==true)throw Error('NARRATIVE_HISTORY_CURRENT_IDENTITY');
 }
 for(const row of [...old,...now])if(!Number.isInteger(row.SMTotalSize?.LookupId)||row.SMTotalSize.LookupId<0||row.SMTotalSize.LookupValue!==''||!text(row.SMLastModifiedDate)||!Number.isFinite(Date.parse(row.SMLastModifiedDate)))throw Error('NARRATIVE_STORAGE_METRIC_SHAPE');
 for(const key of ['SMTotalSize','SMLastModifiedDate'])if(now.some(r=>!equal(r[key],now[0][key])))throw Error('NARRATIVE_LIVE_METRICS_NOT_SHARED');
 for(const previous of old){const actual=now.find(r=>r.VersionId===previous.VersionId);if(!actual)throw Error('NARRATIVE_HISTORY_VERSION_LOST');const expected=structuredClone(previous),stored=structuredClone(actual);for(const key of ['IsCurrentVersion','OData__x005f_IsCurrentVersion'])if(expected[key]===true){if(stored[key]!==false)throw Error('NARRATIVE_CURRENT_FLAG_TRANSITION');expected[key]=false;}for(const key of ['SMTotalSize','SMLastModifiedDate']){delete expected[key];delete stored[key];}if(!equal(expected,stored))throw Error('ORIGINAL_NARRATIVE_HISTORY_CHANGED');}
 return{originalNativeVersionsPreserved:old.length,newNativeVersions:1,liveStorageMetricsComparedSeparately:true};
}

/* Pure bounded synthetic expectation-version planning. No authentication or IO. */
const text=value=>typeof value==='string'&&value.trim().length>0;
const canonical=value=>Array.isArray(value)?'['+value.map(canonical).join(',')+']':value&&typeof value==='object'?'{'+Object.keys(value).sort().map(key=>JSON.stringify(key)+':'+canonical(value[key])).join(',')+'}':JSON.stringify(value);
const destinationField=(fields,name)=>fields.some(field=>field.InternalName===name
 ||(name.endsWith('Id')&&field.InternalName===name.slice(0,-2)&&field.TypeAsString==='Lookup'));
export function planSyntheticExpectationVersion({source,fields,writableFields,versionKey,sourceVersion,demonstration,rationale}){
 if(!source||source.RecordNature!=='synthetic-fixture'||source.ApprovalState!=='synthetic-fixture'||source.SourceKind!=='SyntheticFixture'||source.Provenance!=='local-expectation'||source.PublisherObligation!==false)throw Error('SYNTHETIC_EXPECTATION_REQUIRED');
 if(['ApproverIdentityRef','ApprovalReference','ApprovedAt'].some(key=>source[key]!==null&&source[key]!==undefined&&source[key]!==''))throw Error('PRESERVE_APPROVAL_RECORD');
 if(!Array.isArray(fields)||!Array.isArray(writableFields)||new Set(writableFields).size!==writableFields.length)throw Error('EXACT_FIELD_INVENTORY_REQUIRED');
 for(const [name,unique] of [['ExpectationKey',false],['ExpectationVersionKey',true]]){
  const found=fields.filter(field=>field.InternalName===name);
  if(found.length!==1||found[0].EnforceUniqueValues!==unique||found[0].Indexed!==true)throw Error('VERSION_KEY_SCHEMA_UNQUALIFIED');
 }
 for(const value of [source.ExpectationKey,source.ExpectationVersionKey,source.RequirementKey,source.ScopeKey,source.SourceItemKey,source.SourceVersion,versionKey,sourceVersion,demonstration,rationale])if(!text(value))throw Error('EXACT_VERSION_INPUT_REQUIRED');
 if(versionKey===source.ExpectationVersionKey||sourceVersion===source.SourceVersion)throw Error('NEW_VERSION_IDENTITY_REQUIRED');
 if(source.SupersedesVersionKey===versionKey||source.SupersedesVersionKey===source.ExpectationVersionKey)throw Error('SOURCE_VERSION_CHAIN_CONFLICT');
 for(const name of writableFields)if(!destinationField(fields,name))throw Error('DESTINATION_FIELD_MISSING');
 const payload=Object.fromEntries(writableFields.filter(key=>Object.hasOwn(source,key)).map(key=>[key,structuredClone(source[key])]));
 Object.assign(payload,{ExpectationVersionKey:versionKey,SourceVersion:sourceVersion,SupersedesVersionKey:source.ExpectationVersionKey,ExpectedDemonstration:demonstration,Rationale:rationale});
 for(const name of Object.keys(payload))if(!destinationField(fields,name))throw Error('DESTINATION_FIELD_MISSING');
 for(const key of ['ExpectationKey','RequirementKey','ScopeKey','SourceItemKey','RecordNature','ApprovalState','PublisherObligation'])if(payload[key]!==source[key])throw Error('STABLE_EXPECTATION_IDENTITY_CHANGED');
 return payload;
}
export function classifyExpectationReplay(payload,rows){
 if(!Array.isArray(rows))throw Error('COMPLETE_VERSION_QUERY_REQUIRED');
 if(rows.length===0)return {result:'create-once',writes:1};
 if(rows.length!==1||rows[0].ExpectationVersionKey!==payload.ExpectationVersionKey)throw Error('VERSION_KEY_CARDINALITY_CONFLICT');
 for(const [key,value] of Object.entries(payload))if(canonical(rows[0][key])!==canonical(value))throw Error('CONDITIONAL_EXPECTATION_VERSION_CONFLICT:'+key);
 return {result:'unchanged-replay',writes:0};
}
export function projectNativeVersionHistory(rows,{siteUrl}){
 if(!Array.isArray(rows)||rows.length===0)throw Error('COMPLETE_NATIVE_HISTORY_REQUIRED');
 const ids=new Set(),labels=new Set();
 for(const row of rows){
  if(!row||typeof row!=='object'||Array.isArray(row)||!Number.isInteger(row.VersionId)||row.VersionId<1
   ||typeof row.VersionLabel!=='string'||!/^\d+\.\d+$/.test(row.VersionLabel)
   ||ids.has(row.VersionId)||labels.has(row.VersionLabel))throw Error('NATIVE_HISTORY_VERSION_IDENTITY_REQUIRED');
  ids.add(row.VersionId);labels.add(row.VersionLabel);
 }
 const site=new URL(siteUrl);
 const withoutMetadata=value=>Array.isArray(value)?value.map(withoutMetadata):value&&typeof value==='object'
  ?Object.fromEntries(Object.entries(value).filter(([key])=>key!=='__metadata').map(([key,item])=>[key,withoutMetadata(item)])):value;
 return rows.map(row=>{
  const result=structuredClone(row);
  for(const name of ['CreatedBy','Fields','FileVersion']){
   const value=result[name];
   if(value&&Object.keys(value).length===1&&value.__deferred){
    if(Object.keys(value.__deferred).join(',')!=='uri'||typeof value.__deferred.uri!=='string')throw Error('NATIVE_NAVIGATION_SHAPE');
    const uri=new URL(value.__deferred.uri);
    if(uri.origin!==site.origin||uri.username||uri.password||uri.search||uri.hash
     ||!uri.pathname.startsWith(site.pathname+'/_api/')||!uri.pathname.endsWith('/'+name))throw Error('NATIVE_NAVIGATION_OUTSIDE_TARGET');
    // These three unexpanded navigation placeholders are not stored version
    // fields and are absent from nometadata exports. Author/Editor lookup
    // values, version IDs/labels and every stored field remain compared.
    delete result[name];
   }
  }
  return withoutMetadata(result);
 });
}

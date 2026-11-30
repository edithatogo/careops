/* Restore business versions to isolated lists through caller-owned exact bindings.
   Never impersonates original platform authors/times. No authentication or retries. */
const equal=(actual,expected)=>Object.entries(expected).every(([k,v])=>actual[k]===v);
const canonical=x=>JSON.stringify(x,(_,v)=>v&&typeof v==='object'&&!Array.isArray(v)?Object.fromEntries(Object.entries(v).sort(([a],[b])=>a.localeCompare(b))):v);
export async function restoreHistory({register,readAll,createBatch,readVersions,read,merge,journal}) {
 const records=register.records,keys=new Set(records.map(r=>r.keyValue));
 if(keys.size!==records.length||(records.length&&new Set(records.map(r=>r.keyField)).size!==1))throw Error('COMPLETE_UNIQUE_RECORDS_REQUIRED');
 if(!records.length){if((await readAll()).length)throw Error('PRESERVE_UNEXPECTED_TARGET');return{mapping:[],created:0,preserved:0,records:0,versions:0,originalPlatformStampsRecreated:false};}
 const keyField=records[0].keyField;
 for(const r of records){if(!r.versions.length||r.versions.some((v,i)=>v.sourceVersionLabel!==`${i+1}.0`||v.record[keyField]!==r.keyValue))throw Error('CONTIGUOUS_STABLE_HISTORY_REQUIRED');}
 let items=await readAll();
 const index=rows=>{const m=new Map(rows.map(r=>[r[keyField],r]));if(m.size!==rows.length||rows.some(r=>!keys.has(r[keyField])))throw Error('PRESERVE_UNEXPECTED_TARGET');return m;};
 let byKey=index(items);const missing=records.filter(r=>!byKey.has(r.keyValue));
 for(let offset=0;offset<missing.length;offset+=20){const chunk=missing.slice(offset,offset+20);await journal({phase:'create-intent',keys:chunk.map(r=>r.keyValue)});await createBatch(chunk.map(r=>r.versions[0].record));items=await readAll();byKey=index(items);if(chunk.some(r=>!equal(byKey.get(r.keyValue)??{},r.versions[0].record)))throw Error('CREATE_UNCERTAIN_READ_BEFORE_RESUME');await journal({phase:'create-verified',keys:chunk.map(r=>r.keyValue)});}
 const mapping=[];
 for(const r of records){const item=byKey.get(r.keyValue);let versions=await readVersions(item.Id);const validPrefix=()=>versions.length<=r.versions.length&&versions.every((v,i)=>v.sourceVersionLabel===r.versions[i].sourceVersionLabel&&canonical(v.record)===canonical(r.versions[i].record));if(!versions.length||!validPrefix())throw Error('PRESERVE_CHANGED_TARGET_HISTORY');
  for(let n=versions.length;n<r.versions.length;n++){const current=await read(item.Id);if(!equal(current.fields,r.versions[n-1].record)||!current.etag||current.etag==='*')throw Error('EXACT_UNCHANGED_PREIMAGE_REQUIRED');await journal({phase:'version-intent',key:r.keyValue,label:r.versions[n].sourceVersionLabel,etag:current.etag});await merge(item.Id,r.versions[n].record,current.etag);versions=await readVersions(item.Id);if(versions.length!==n+1||!validPrefix())throw Error('VERSION_READBACK_MISMATCH');await journal({phase:'version-verified',key:r.keyValue,label:r.versions[n].sourceVersionLabel});}
  const final=await read(item.Id);if(!equal(final.fields,r.versions.at(-1).record))throw Error('LATEST_READBACK_MISMATCH');mapping.push({keyValue:r.keyValue,targetItemId:item.Id,sourcePlatform:r.sourcePlatform,versions});
 }
 return {mapping,created:missing.length,preserved:records.length-missing.length,records:records.length,versions:mapping.reduce((n,r)=>n+r.versions.length,0),originalPlatformStampsRecreated:false};
}

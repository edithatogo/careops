// SPDX-License-Identifier: Apache-2.0
export const rowFields=['SourceKey','DatasetId','PublisherDataSetId','MeasureCode','ReportedMeasureCode','ReportingUnitCode','ValueJson','LowerValueJson','UpperValueJson','SuppressionsJson','CaveatsJson','SourceRecordJson','BatchId','ObservationKey'];
export function nativeRow(row){const {DataSetId,...rest}=row;return {...rest,PublisherDataSetId:DataSetId};}
export function validateExisting(existing,desired){
 const map=new Map();
 for(const row of existing){if(!row.ObservationKey||map.has(row.ObservationKey))throw Error('DESTINATION_IDENTITY_DRIFT');map.set(row.ObservationKey,row);}
 const wanted=new Set();
 for(const row of desired){
  if(!row.ObservationKey||wanted.has(row.ObservationKey))throw Error('SOURCE_IDENTITY_DRIFT');wanted.add(row.ObservationKey);
  const old=map.get(row.ObservationKey);if(old)for(const field of rowFields)if(old[field]!==row[field])throw Error('EXISTING_SOURCE_FIELD_DRIFT_'+field);
 }
 return map;
}
export async function writeGroups(missing,writeChunk,progress=()=>{},pause=()=>new Promise(r=>setTimeout(r,1000)),parallelBatches=4){
 if(!Number.isInteger(parallelBatches)||parallelBatches<1||parallelBatches>4)throw Error('INVALID_BATCH_CONCURRENCY');
 let created=0;
 const group=100*parallelBatches;
 for(let offset=0;offset<missing.length;offset+=group){
  const chunks=[];for(let n=offset;n<Math.min(offset+group,missing.length);n+=100)chunks.push(missing.slice(n,n+100));
  const outcomes=await Promise.allSettled(chunks.map(writeChunk));
  const failures=outcomes.filter(x=>x.status==='rejected').map(x=>x.reason);
  if(failures.length){
   const error=failures[0],throttled=failures.filter(e=>[429,503].includes(e.details?.status));
   if(throttled.length)error.details={status:429,retryAfter:throttled.flatMap(e=>Array.isArray(e.details.retryAfter)?e.details.retryAfter.length?e.details.retryAfter:[null]:[e.details.retryAfter??null])};
   throw error;
  }
  created+=chunks.reduce((n,x)=>n+x.length,0);progress(created);await pause();
 }
 return created;
}

// Shared by the actual MYH0010 worker and its failure/recovery checks.
// A failed/uncertain write never reaches the manifest or Complete checkpoint.
export async function deliverPrepared({batch,desired,uploadArtifacts,readRows,writeChunk,publishManifest,commitCapture,progress,pause,parallelBatches=4,onStage=async()=>{}}){
 await onStage({acquisition:'verified',original:'pending',parquet:'pending',sharepoint_list:'pending',manifest:'pending',checkpoint:'pending'});
 const artifacts=await uploadArtifacts();
 await onStage({original:'verified',parquet:'verified',sharepoint_list:'reconciling'});
 const before=await readRows(),index=validateExisting(before,desired);
 const missing=desired.filter(r=>!index.has(r.ObservationKey));
 const created=await writeGroups(missing,writeChunk,progress,pause,parallelBatches);
 const after=await readRows(),readback=validateExisting(after,desired);
 if(desired.some(r=>!readback.has(r.ObservationKey))||after.filter(r=>r.BatchId===batch).length!==desired.length)throw Error('INCOMPLETE_ROW_READBACK');
 const oldNotes=new Map(before.map(r=>[r.ObservationKey,{ID:r.ID,Notes:r.Notes}]));
 if(after.some(r=>oldNotes.has(r.ObservationKey)&&(r.ID!==oldNotes.get(r.ObservationKey).ID||r.Notes!==oldNotes.get(r.ObservationKey).Notes)))throw Error('LOCAL_EDIT_OR_ID_DRIFT');
 await onStage({sharepoint_list:'verified'});
 await publishManifest(artifacts);
 await onStage({manifest:'verified'});
 await commitCapture(artifacts);
 await onStage({checkpoint:'verified'});
 return {created,readback:desired.length};
}
const ordered=value=>Array.isArray(value)?value.map(ordered):value&&typeof value==='object'?Object.fromEntries(Object.keys(value).sort().map(k=>[k,ordered(value[k])])):value;
export function validateCompletedManifest(old,expected){
 for(const key of ['dataset_id','batch_id','source_url','source_version','schema_version','row_count','status','native_verified'])if(JSON.stringify(ordered(old[key]))!==JSON.stringify(ordered(expected[key])))throw Error('MANIFEST_DRIFT_'+key);
 for(const dest of ['parquet','original'])for(const key of ['path','sha256'])if(old.destinations?.[dest]?.[key]!==expected.destinations?.[dest]?.[key])throw Error('MANIFEST_DESTINATION_DRIFT');
 for(const key of ['id','verified_rows'])if(old.destinations?.sharepoint_list?.[key]!==expected.destinations?.sharepoint_list?.[key])throw Error('MANIFEST_LIST_DRIFT');
}

export function nativeThrottleHold(details,now=Date.now()){
 if(![429,503].includes(details?.status))return null;
 const values=Array.isArray(details.retryAfter)?details.retryAfter:[details.retryAfter];
 const times=values.map(v=>typeof v==='string'&&/^\d+$/.test(v.trim())?now+Number(v.trim())*1000:typeof v==='string'?Date.parse(v):NaN);
 if(!times.length||times.some(t=>!Number.isFinite(t)||!Number.isFinite(new Date(t).getTime())))return {manualHold:true,reason:'NATIVE_RETRY_AFTER_UNQUALIFIED',at:new Date(now).toISOString()};
 return {until:new Date(Math.max(...times,now)).toISOString(),reason:'NATIVE_RETRY_AFTER',at:new Date(now).toISOString()};
}

export function throttlePending(hold,now=Date.now()){
 if(hold===null)return false;
 if(hold?.manualHold===true)return true;
 const until=typeof hold?.until==='string'?Date.parse(hold.until):NaN;
 if(!Number.isFinite(until))throw Error('THROTTLE_STATE_INVALID');
 return until>now;
}

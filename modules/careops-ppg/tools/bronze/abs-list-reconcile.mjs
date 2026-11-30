// SPDX-License-Identifier: Apache-2.0
// Pure full-source reconciliation; Notes are never source-owned fields.
import {writeGroups}from './reconcile.mjs';
export function reconcileAbsRows(existing,desired,{requireComplete=false,before=[]}={}){
 const wanted=new Map(),found=new Map();
 for(const row of desired){
  if(!row.ObservationKey||wanted.has(row.ObservationKey)||Object.hasOwn(row,'Notes')||Object.hasOwn(row,'ID'))throw Error('ABS_DESIRED_IDENTITY_OR_OWNERSHIP_DRIFT');
  wanted.set(row.ObservationKey,row);
 }
 if(!wanted.size)throw Error('FULL_ABS_SOURCE_ROWS_REQUIRED');
 for(const row of existing){
  const source=wanted.get(row.ObservationKey);
  if(!source||found.has(row.ObservationKey)||!Number.isSafeInteger(row.ID)||row.ID<1)throw Error('ABS_DESTINATION_IDENTITY_DRIFT');
  for(const [field,value]of Object.entries(source))if(row[field]!==value)throw Error('ABS_NATIVE_SOURCE_FIELD_DRIFT_'+field);
  found.set(row.ObservationKey,row);
 }
 const prior=new Map();
 for(const row of before){if(prior.has(row.ObservationKey))throw Error('ABS_PREIMAGE_IDENTITY_DRIFT');prior.set(row.ObservationKey,row);}
 for(const [key,row]of prior){const after=found.get(key);if(!after||after.ID!==row.ID||after.Notes!==row.Notes)throw Error('ABS_USER_NOTES_OR_ID_DRIFT');}
 const missing=desired.filter(row=>!found.has(row.ObservationKey));
 if(requireComplete&&missing.length)throw Error('ABS_INCOMPLETE_NATIVE_READBACK');
 return {verified:found.size,missing};
}

export async function deliverAbsRows({desired,readRows,writeChunk,pause,allowCreate=true}){
 if(!desired.length||typeof pause!=='function'||typeof readRows!=='function'||typeof writeChunk!=='function')throw Error('QUALIFIED_ABS_DELIVERY_INPUTS_REQUIRED');
 const {BronzeDatasetId:dataset,BatchId:batch}=desired[0];
 if(!dataset||!batch||desired.some(r=>r.BronzeDatasetId!==dataset||r.BatchId!==batch))throw Error('ONE_ABS_DATASET_BATCH_REQUIRED');
 const before=await readRows(),initial=reconcileAbsRows(before,desired);
 if(!allowCreate&&initial.missing.length)throw Error('ABS_COMPLETE_ROWS_MISSING');
 // One serial group at a time; writeGroups propagates uncertain errors and
 // never retries. The caller must journal and inspect every mutation response.
 const created=await writeGroups(initial.missing,writeChunk,()=>{},pause,1);
 const after=await readRows(),verified=reconcileAbsRows(after,desired,{requireComplete:true,before});
 return {created,verified:verified.verified};
}

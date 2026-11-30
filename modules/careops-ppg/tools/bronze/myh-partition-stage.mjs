// SPDX-License-Identifier: Apache-2.0
import fs from 'node:fs';import path from 'node:path';
import{sha}from './sharepoint-client.mjs';import{canonical,hash,controlSchema}from './myh-partition-scope.mjs';
export function validatePlan(c,plan){
 const resumed=plan.originals[1]?.role==='registry_resume',parts=plan.originals.slice(resumed?2:1,-1);
 if(plan.kind!=='aihw_partition_delivery_plan_v1'||plan.dataset_id!==c.dataset_id||plan.contract_sha256!==hash(c)||plan.snapshot_sha256!==hash(plan.snapshot)||plan.capture_key!==hash([c.dataset_id,plan.batch_id,plan.originals.map(p=>({role:p.role,http:p.http}))])||!Number.isSafeInteger(plan.row_count)||plan.row_count<1||plan.originals.length!==plan.partition_count+2+Number(resumed)||plan.dataset_count!==plan.snapshot.datasets.length)throw Error('EXACT_SOURCE_PLAN_REQUIRED');
 if(plan.originals[0].role!=='registry_before'||plan.originals.at(-1).role!=='registry_after'||parts.some(p=>p.role!=='reported_measure')||new Set(parts.map(p=>p.reported_measure_code)).size!==plan.partition_count)throw Error('COMPLETE_SOURCE_RESPONSE_INVENTORY_REQUIRED');
 if(!/^[a-f0-9]{64}$/.test(plan.batch_id)||canonical(plan.source_version)!==canonical(plan.snapshot.source_version)||plan.partition_count!==Object.keys(plan.snapshot.partitions).length||canonical(parts.map(p=>p.reported_measure_code).sort())!==canonical(Object.keys(plan.snapshot.partitions).sort()))throw Error('SOURCE_VERSION_OR_PARTITION_SCOPE_DRIFT');
 for(const p of plan.originals){const expected=p.role==='reported_measure'?'https://myhospitalsapi.aihw.gov.au/api/v1/reported-measures/'+p.reported_measure_code+'/data-items':c.discovery_url;if(p.http.url!==expected)throw Error('EXACT_PUBLISHER_REQUEST_REQUIRED');}
}
export async function stageIndex(files,b,c,plan,{allowCreate=true}={}){
 validatePlan(c,plan);const originals=[];
 for(const p of plan.originals){
  const local=path.resolve(p.original),h=p.http;
  if(!local.startsWith(b.dataRoot+'/originals/'+h.sha256+'/')||h.status!==200||!Number.isSafeInteger(h.bytes)||h.bytes<1)throw Error('LOCAL_ORIGINAL_SCOPE_DRIFT');
  const raw=fs.readFileSync(local);if(sha(raw)!==h.sha256||raw.length!==h.bytes)throw Error('LOCAL_ORIGINAL_BYTE_DRIFT');
  const stored=await files.ensureFile('original-'+h.sha256+'.json.source',raw,allowCreate);
  originals.push({role:p.role,...(p.reported_measure_code?{reported_measure_code:p.reported_measure_code}:{}),source_http:h,path:stored.path,file_id:stored.pin.UniqueId,sha256:stored.sha256,bytes:stored.bytes});
 }
 const index={kind:'aihw_publisher_original_index_v1',original_response:false,dataset_id:c.dataset_id,capture_key:plan.capture_key,batch_id:plan.batch_id,source_url:c.endpoint,source_version:plan.source_version,contract_sha256:hash(c),snapshot_sha256:plan.snapshot_sha256,selected_datasets:plan.snapshot.datasets,partition_count:plan.partition_count,dataset_count:plan.dataset_count,row_count:plan.row_count,publisher_originals:originals};
 const bytes=Buffer.from(canonical(index)+'\n'),stored=await files.ensureFile('index-'+plan.capture_key+'.index.json.source',bytes,allowCreate);
 return {index,indexFile:{path:stored.path,file_id:stored.pin.UniqueId,sha256:stored.sha256,bytes:stored.bytes},fields:{SourceKey:'index:'+plan.capture_key,BatchId:plan.batch_id,CapturePath:stored.path,CaptureFileId:stored.pin.UniqueId,CaptureSHA256:stored.sha256,CaptureByteCount:stored.bytes,RecordCount:plan.row_count,SourceLink:c.endpoint,...controlSchema(c,plan)}};
}
export function validateControl(capture,staged){
 for(const[k,v]of Object.entries(staged.fields))if(capture[k]!==v)throw Error('CONTROL_SOURCE_FIELD_DRIFT_'+k);
 if(!['Acquired','CapturedAwaitingBronzeWorker','Complete'].includes(capture.ProcessingState))throw Error('CONTROL_STATE_HOLD');
}

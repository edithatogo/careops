// SPDX-License-Identifier: Apache-2.0
import fs from 'node:fs';import {randomUUID}from 'node:crypto';
import {sha,readMaximumListId}from './sharepoint-client.mjs';import {rowFields,nativeRow,validateExisting,writeGroups}from './reconcile.mjs';
const hex=x=>typeof x==='string'&&/^[a-f0-9]{64}$/.test(x);
export function loadRows(file,c,m){
 const bytes=fs.readFileSync(file);if(sha(bytes)!==m.artifacts['sharepoint-rows.jsonl'])throw Error('LOCAL_LIST_PAYLOAD_DRIFT');
 const rows=bytes.toString('utf8').trim().split('\n').map(line=>nativeRow(JSON.parse(line)));
 if(rows.length!==m.row_count||!rows.length)throw Error('FULL_SOURCE_ROW_COUNT_REQUIRED');
 for(const r of rows){
  if(JSON.stringify(Object.keys(r).sort())!==JSON.stringify([...rowFields].sort())||r.DatasetId!==c.dataset_id||r.MeasureCode!==c.measure_code||r.BatchId!==m.batch_id||!hex(r.SourceKey)||r.ObservationKey!==sha(Buffer.from(r.BatchId+r.SourceKey))||!Number.isSafeInteger(r.PublisherDataSetId))throw Error('SOURCE_ROW_SCOPE_DRIFT');
  const source=JSON.parse(r.SourceRecordJson);
  if(source.measure_code!==r.MeasureCode||source.data_set_id!==r.PublisherDataSetId||source.reported_measure_code!==r.ReportedMeasureCode||source.reporting_unit_summary.reporting_unit_code!==r.ReportingUnitCode)throw Error('FULL_SOURCE_RECORD_DRIFT');
 }
 validateExisting([],rows);return rows;
}
export async function readBatchRows(native,b,batch,window=4000){
 if(!hex(batch)||!Number.isInteger(window)||window<1||window>4000)throw Error('BOUNDED_ID_READ_REQUIRED');
 const base="lists(guid'"+b.objects.rows.id+"')";
 const last=()=>readMaximumListId(native,base+'/items','MAXIMUM_ID_READ_DRIFT');
 const maximum=await last(),found=[],seen=new Set();
 for(let first=1;first<=maximum;first+=window){
  const end=first+window,filter=encodeURIComponent('ID ge '+first+' and ID lt '+end);
  const rows=await native.all(base+'/items?$filter='+filter+'&$top=500&$orderby=ID asc&$select=ID,Notes,'+rowFields.join(','));
  if(rows.length>window)throw Error('ID_WINDOW_OVERFLOW');
  for(const r of rows){
   if(!Number.isSafeInteger(r.ID)||r.ID<first||r.ID>=end||seen.has(r.ID)||r.DatasetId!==b.datasetId||!hex(r.BatchId)||!hex(r.ObservationKey)||!hex(r.SourceKey))throw Error('NATIVE_ROW_RANGE_OR_SCOPE_DRIFT');
   seen.add(r.ID);if(r.BatchId===batch)found.push(r);
  }
 }
 if(await last()!==maximum)throw Error('LIST_CHANGED_DURING_READ');return found;
}
export async function reconcileRows(native,b,desired,root,{allowCreate=true,pauseMs=15000,onStage=async()=>{}}={}){
 if(!desired.length||!Number.isInteger(pauseMs)||pauseMs<1000||pauseMs>60000)throw Error('FULL_ROWS_AND_QUALIFIED_PACING_REQUIRED');
 const batch=desired[0].BatchId;if(desired.some(r=>r.BatchId!==batch||r.DatasetId!==b.datasetId))throw Error('INDEPENDENT_SOURCE_BATCH_REQUIRED');
 const before=await readBatchRows(native,b,batch),index=validateExisting(before,desired),wanted=new Set(desired.map(r=>r.ObservationKey));
 if(before.some(r=>!wanted.has(r.ObservationKey)))throw Error('UNEXPECTED_BATCH_ROW');
 const missing=desired.filter(r=>!index.has(r.ObservationKey));if(!allowCreate&&missing.length)throw Error('COMPLETE_REPLAY_ROWS_MISSING');
 await onStage('reconciling');
 async function writeChunk(records){
  const boundary='batch_'+randomUUID(),change='changeset_'+randomUUID(),base="lists(guid'"+b.objects.rows.id+"')",body=['--'+boundary,'Content-Type: multipart/mixed; boundary='+change,''];
  records.forEach((r,i)=>body.push('--'+change,'Content-Type: application/http','Content-Transfer-Encoding: binary','Content-ID: '+(i+1),'','POST '+native.c.siteUrl+'/_api/web/'+base+'/items HTTP/1.1','Accept: application/json;odata=nometadata','Content-Type: application/json;odata=nometadata','',JSON.stringify({Title:r.SourceKey,...r}),''));body.push('--'+change+'--','--'+boundary+'--','');
  const response=await native.req('POST',native.c.siteUrl+'/_api/$batch',body.join('\r\n'),{headers:{'Content-Type':'multipart/mixed; boundary='+boundary}}),text=typeof response==='string'?response:JSON.stringify(response),statuses=[...text.matchAll(/HTTP\/1\.1 (\d{3})/g)].map(m=>Number(m[1]));
  if(statuses.length!==records.length||statuses.some(n=>n<200||n>=300)){
   fs.writeFileSync(root+'/batch-failure-'+Date.now()+'.txt',text,{flag:'wx',mode:0o600});const error=Error('BATCH_UNCERTAIN_RECONCILE_BEFORE_RESEND');
   if(statuses.some(n=>[429,503].includes(n)))error.details={status:429,retryAfter:[...text.matchAll(/retry-after:\s*([^\r\n]+)/gi)].map(m=>m[1].trim())};throw error;
  }
 }
 const created=await writeGroups(missing,writeChunk,n=>console.log(JSON.stringify({phase:'list-write',created:n})),()=>new Promise(r=>setTimeout(r,pauseMs)),1);
 const after=await readBatchRows(native,b,batch),verified=validateExisting(after,desired);
 if(after.length!==desired.length||desired.some(r=>!verified.has(r.ObservationKey)))throw Error('INCOMPLETE_LIST_READBACK');
 const notes=new Map(before.map(r=>[r.ObservationKey,r]));
 if(after.some(r=>notes.has(r.ObservationKey)&&(notes.get(r.ObservationKey).ID!==r.ID||notes.get(r.ObservationKey).Notes!==r.Notes)))throw Error('LOCAL_NOTES_OR_ID_DRIFT');
 await onStage('verified');return {id:b.objects.rows.id,verified_rows:desired.length,created};
}

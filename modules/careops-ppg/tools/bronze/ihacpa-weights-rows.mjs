// SPDX-License-Identifier: Apache-2.0
import fs from 'node:fs';import{randomUUID}from 'node:crypto';import{writeGroups}from './reconcile.mjs';
import{weightScope,weightRowFields,nativeWeightRows}from './ihacpa-weights-scope.mjs';
export function validateRows(existing,desired,sourceFields){
 const map=new Map();for(const row of existing){if(!/^[a-f0-9]{64}$/.test(row.ObservationKey)||map.has(row.ObservationKey))throw Error('WEIGHT_DESTINATION_IDENTITY_DRIFT');map.set(row.ObservationKey,row);}
 const wanted=new Set();for(const row of desired){if(wanted.has(row.ObservationKey)||!/^[a-f0-9]{64}$/.test(row.ObservationKey))throw Error('WEIGHT_SOURCE_IDENTITY_DRIFT');wanted.add(row.ObservationKey);const old=map.get(row.ObservationKey);if(old)for(const key of sourceFields)if(old[key]!==row[key])throw Error('WEIGHT_SOURCE_FIELD_DRIFT_'+key);}
 return map;
}
export async function reconcileWeights(c,b,config,payload,root,{allowCreate=true,pauseMs=15000}={}){
 const sourceFields=weightRowFields(config),desired=nativeWeightRows(config,payload),scope=weightScope(b.datasetId);
 if(b.objects.rows.title!==scope.titles[0]||!desired.length||desired.some(r=>r.BatchId!==desired[0].BatchId))throw Error('EXACT_WEIGHT_SOURCE_SCOPE');
 const base="lists(guid'"+b.objects.rows.id+"')",read=()=>c.all(base+'/items?$top=2000&$orderby=ID asc&$select=ID,Notes,'+sourceFields.join(',')),before=await read(),index=validateRows(before,desired,sourceFields),missing=desired.filter(r=>!index.has(r.ObservationKey));
 if(!allowCreate&&missing.length)throw Error('WEIGHT_COMPLETE_REPLAY_ROWS_MISSING');
 async function writeChunk(records){
  const boundary='batch_'+randomUUID(),change='changeset_'+randomUUID(),cr='\r\n',body=['--'+boundary,'Content-Type: multipart/mixed; boundary='+change,''];
  records.forEach((record,i)=>body.push('--'+change,'Content-Type: application/http','Content-Transfer-Encoding: binary','Content-ID: '+(i+1),'','POST '+c.c.siteUrl+'/_api/web/'+base+'/items HTTP/1.1','Accept: application/json;odata=nometadata','Content-Type: application/json;odata=nometadata','',JSON.stringify({Title:String(record.CodeText??record.CategoryText).slice(0,255),...record}),''));body.push('--'+change+'--','--'+boundary+'--','');
  const response=await c.req('POST',c.c.siteUrl+'/_api/$batch',body.join(cr),{headers:{'Content-Type':'multipart/mixed; boundary='+boundary}}),text=typeof response==='string'?response:JSON.stringify(response),statuses=[...text.matchAll(/HTTP\/1\.1 (\d{3})/g)].map(m=>Number(m[1]));
  if(statuses.length!==records.length||statuses.some(x=>x<200||x>=300)){const error=Error('WEIGHT_BATCH_INCOMPLETE_RECONCILE_BEFORE_RESEND');if(statuses.includes(429)||statuses.includes(503))error.details={status:statuses.includes(429)?429:503,retryAfter:[...text.matchAll(/retry-after:\s*([^\r\n]+)/gi)].map(m=>m[1].trim())};fs.writeFileSync(root+'/batch-failure-'+Date.now()+'.txt',text,{flag:'wx',mode:0o600});throw error;}
 }
 const created=await writeGroups(missing,writeChunk,n=>console.log(JSON.stringify({phase:'weight-list-write',created:n})),()=>new Promise(r=>setTimeout(r,pauseMs)),1),after=await read(),verified=validateRows(after,desired,sourceFields);
 if(desired.some(r=>!verified.has(r.ObservationKey))||after.filter(r=>r.BatchId===desired[0].BatchId).length!==desired.length)throw Error('WEIGHT_INCOMPLETE_LIST_READBACK');
 const notes=new Map(before.map(r=>[r.ObservationKey,{ID:r.ID,Notes:r.Notes}]));if(after.some(r=>notes.has(r.ObservationKey)&&(r.ID!==notes.get(r.ObservationKey).ID||r.Notes!==notes.get(r.ObservationKey).Notes)))throw Error('WEIGHT_LOCAL_EDIT_OR_ID_DRIFT');
 return {id:b.objects.rows.id,verified_rows:desired.length,created};
}

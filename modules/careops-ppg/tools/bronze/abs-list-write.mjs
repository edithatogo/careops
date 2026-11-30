// SPDX-License-Identifier: Apache-2.0
import{randomUUID}from 'node:crypto';
export function absBatchWriter(native,b){
 if(!/^abs_(?:erp_sa2|lfs_monthly|census2021_age_sa2|census2021_occupation_sa2)$/.test(b.datasetId)||!/^https:\/\/[^\s]+$/.test(native.c.siteUrl)||!/^[a-f0-9-]{36}$/i.test(b.objects?.rows?.id??''))throw Error('EXACT_ABS_WRITER_BINDING_REQUIRED');
 return async rows=>{
  if(!Array.isArray(rows)||!rows.length||rows.length>100||rows.some(r=>r.BronzeDatasetId!==b.datasetId||Object.hasOwn(r,'Notes')||Object.hasOwn(r,'ID'))||new Set(rows.map(r=>r.ObservationKey)).size!==rows.length||new Set(rows.map(r=>r.BatchId)).size!==1)throw Error('EXACT_ABS_WRITE_GROUP_REQUIRED');
  const boundary='batch_'+randomUUID(),change='changeset_'+randomUUID(),body=['--'+boundary,'Content-Type: multipart/mixed; boundary='+change,''];
  rows.forEach((row,i)=>body.push('--'+change,'Content-Type: application/http','Content-Transfer-Encoding: binary','Content-ID: '+(i+1),'',"POST "+native.c.siteUrl+"/_api/web/lists(guid'"+b.objects.rows.id+"')/items HTTP/1.1",'Accept: application/json;odata=nometadata','Content-Type: application/json;odata=nometadata','',JSON.stringify(row),''));
  body.push('--'+change+'--','--'+boundary+'--','');
  // native.req retains the qualified identity/target guards and one-send journal.
  const response=await native.req('POST',native.c.siteUrl+'/_api/$batch',body.join('\r\n'),{headers:{'Content-Type':'multipart/mixed; boundary='+boundary}});
  const text=typeof response==='string'?response:JSON.stringify(response),statuses=[...text.matchAll(/HTTP\/1\.1 (\d{3})/g)].map(m=>Number(m[1]));
  if(statuses.length!==rows.length||statuses.some(n=>n<200||n>=300)){
   const error=Error('ABS_BATCH_UNCERTAIN_RECONCILE_BEFORE_RESEND');
   if(statuses.some(n=>[429,503].includes(n)))error.details={status:429,retryAfter:[...text.matchAll(/retry-after:\s*([^\r\n]+)/gi)].map(m=>m[1].trim())};
   throw error;
  }
 };
}

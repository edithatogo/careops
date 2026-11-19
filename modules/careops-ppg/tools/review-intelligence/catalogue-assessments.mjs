/* Inject a qualified same-client transport. No authentication or profile mutation. */
import {randomUUID} from 'node:crypto';
const FIELDS = new Set(['Title','AssessmentKey','DocumentUID','SourceDocumentId','AssessmentState',
 'SourceMembership','SourceCount','ExistingOutgoingCount','ExistingIncomingCount','EvidenceManifest',
 'AssessmentComplete','CurrentAuthorityVerified']);
const guid = /^[a-f0-9]{8}-(?:[a-f0-9]{4}-){3}[a-f0-9]{12}$/i;
export function createBatch(site, listId, rows) {
 const parsed=new URL(site);
 if(parsed.protocol!=='https:'||parsed.username||parsed.password||parsed.search||parsed.hash||!guid.test(listId)||!Array.isArray(rows)||!rows.length||rows.length>20)throw Error('INVALID_BOUND_TARGET_OR_BATCH');
 const keys=new Set();
 for(const row of rows){
  if(!row.AssessmentKey||keys.has(row.AssessmentKey)||row.AssessmentComplete!==false||row.CurrentAuthorityVerified!==false||Object.keys(row).some(k=>!FIELDS.has(k)))throw Error('UNSAFE_PROGRESS_PAYLOAD');
  keys.add(row.AssessmentKey);
 }
 const boundary='batch_'+randomUUID();const parts=[];
 for(const row of rows){const change='changeset_'+randomUUID();parts.push('--'+boundary,'Content-Type: multipart/mixed; boundary='+change,'','--'+change,'Content-Type: application/http','Content-Transfer-Encoding: binary','','POST '+site+"/_api/web/lists(guid'"+listId+"')/items HTTP/1.1",'Content-Type: application/json;odata=nometadata','Accept: application/json;odata=nometadata','',JSON.stringify(row),'--'+change+'--');}
 parts.push('--'+boundary+'--','');return {url:site+'/_api/$batch',body:parts.join('\r\n'),contentType:'multipart/mixed; boundary='+boundary};
}
export async function persistProgress({site,listId,payloads,read,send,journal}) {
 if(!Array.isArray(payloads)||new Set(payloads.map(x=>x.AssessmentKey)).size!==payloads.length)throw Error('DUPLICATE_EXPECTED_KEYS');
 const actual=await read();if(!Array.isArray(actual)||new Set(actual.map(x=>x.AssessmentKey)).size!==actual.length)throw Error('DUPLICATE_NATIVE_KEYS');
 const byKey=new Map(actual.map(x=>[x.AssessmentKey,x]));const pending=[];
 for(const row of payloads){const current=byKey.get(row.AssessmentKey);if(!current)pending.push(row);else if(Object.entries(row).some(([k,v])=>current[k]!==v))throw Error('PRESERVE_CHANGED_NATIVE_ROW');}
 let created=0;
 for(let start=0;start<pending.length;start+=20){const rows=pending.slice(start,start+20),batch=createBatch(site,listId,rows);await journal({phase:'intent',keys:rows.map(x=>x.AssessmentKey),created});
  // send is exactly once. Uncertain results propagate; a later invocation starts with read/reconcile.
  const response=await send(batch);const statuses=[...String(response).matchAll(/HTTP\/1\.[01] (\d{3})/g)].map(x=>Number(x[1]));
  if(statuses.length!==rows.length||statuses.some(x=>x!==201))throw Error('BATCH_RESULT_UNCERTAIN_READ_BEFORE_RESUME');
  const observed=await read();const index=new Map(observed.map(x=>[x.AssessmentKey,x]));
  if(index.size!==observed.length||rows.some(row=>Object.entries(row).some(([k,v])=>index.get(row.AssessmentKey)?.[k]!==v)))throw Error('BATCH_READBACK_MISMATCH');
  created+=rows.length;await journal({phase:'verified',keys:rows.map(x=>x.AssessmentKey),created});
 }
 return {created,preserved:payloads.length-pending.length,expected:payloads.length};
}

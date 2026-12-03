// SPDX-License-Identifier: Apache-2.0
// Timestamp-only admission of retained, otherwise identical activity facts.
import fs from 'node:fs';
import path from 'node:path';
export function validateTarget(pin,t){
 const u=new URL(t.listUrl);
 if(Object.keys(t).sort().join('|')!=='listUrl|title'||t.title!=='DORA Activity Registry'
  ||u.protocol!=='https:'||u.search||u.hash||u.username||u.password
  ||!/^\/personal\/[^/]+\/_api\/web\/lists\(guid'[0-9a-f-]{36}'\)$/.test(u.pathname)
  ||!pin.resources.includes(u.origin)||!pin.readUrlPrefixes.some(p=>t.listUrl.startsWith(p)))throw Error('Exact pinned existing DoRA register required');
 return t;
}
export function validatePlan(plan){
 if(plan.format!=='dora-observation-only-v1'||!/^[a-f0-9]{64}$/.test(plan.source_sha256)
   ||!Array.isArray(plan.rows)||plan.rows.length!==442)throw Error('Complete retained activity packet required');
 const keys=new Set();
 for(const row of plan.rows){
  if(Object.keys(row).sort().join('|')!=='facts|observed_utc|source_key'
   ||!/^dora-activity:[a-f0-9-]{36}:\d+$/.test(row.source_key)||keys.has(row.source_key)
   ||!Number.isFinite(Date.parse(row.observed_utc))||row.facts.DORAActivityKey!==row.source_key
   ||Object.keys(row.facts).length!==25||'DORAObservedUTC'in row.facts)throw Error('Bound unique activity facts required');
  keys.add(row.source_key);
 }
 return plan;
}
function normal(v,type){
 if(['Text','Note','Choice'].includes(type))return v==null?'':String(v);
 if(type==='URL')return v?.Url??v??'';
 if(['Number','Integer'].includes(type))return v==null||v===''?null:Number(v);
 if(type==='DateTime')return v==null||v===''?null:new Date(v).toISOString();
 throw Error('Unqualified source field type');
}
export function request(row,current,schema){
 for(const [k,v]of Object.entries(row.facts))if(normal(current[k],schema[k]?.TypeAsString)!==normal(v,schema[k]?.TypeAsString))throw Error('Source facts changed; no metadata write');
 if(schema.DORAObservedUTC?.TypeAsString!=='Note'||schema.DORAObservedUTC.ReadOnlyField!==false
  ||schema.DORAObservedUTC.RichText!==false||schema.DORAObservedUTC.AppendOnly!==false
  ||!Number.isFinite(Date.parse(current.DORAObservedUTC)))throw Error('Qualified writable plain-text observation date required');
 if(Date.parse(current.DORAObservedUTC)>=Date.parse(row.observed_utc))return null;
 if(!Number.isSafeInteger(current.Id)||current.Id<1||!/^(?:W\/)?"[^"\r\n]+"$/.test(current.__metadata?.etag??''))throw Error('Exact item and fresh ETag required');
 return {method:'POST',path:'/items('+current.Id+')',body:{DORAObservedUTC:row.observed_utc},headers:{'IF-MATCH':current.__metadata.etag,'X-HTTP-Method':'MERGE'}};
}
export async function runGuarded({args,auth,request:transport,pin}){
 const [targetFile,planFile,directory]=args,t=validateTarget(pin,JSON.parse(fs.readFileSync(targetFile))),plan=validatePlan(JSON.parse(fs.readFileSync(planFile)));
 fs.mkdirSync(directory,{mode:0o700});
 const save=(file,value)=>{const fd=fs.openSync(path.join(directory,file),'wx',0o600);try{fs.writeFileSync(fd,JSON.stringify(value));fs.fsyncSync(fd);}finally{fs.closeSync(fd);}};
 const token=await auth.ensureAccessToken(new URL(t.listUrl).origin,{log:async()=>{},logToStderr:async()=>{}},false);
 const call=async(method,suffix,body,headers={})=>{
  const r=await transport.req({method,url:t.listUrl+suffix,data:body?JSON.stringify(body):undefined,headers:{Authorization:'Bearer '+token,Accept:'application/json;odata=verbose','Content-Type':'application/json;odata=nometadata',...headers},timeout:20000,maxRedirects:0,responseType:'text'});
  if(r.status<200||r.status>=300)throw Error('Native operation failed');
  const d=r.data?typeof r.data==='string'?JSON.parse(r.data):r.data:{};return d.d??d;
 };
 const meta=await call('GET','?$select=Id,Title,EnableVersioning,ItemCount');save('metadata.json',meta);
 if(meta.Id.toLowerCase()!==t.listUrl.match(/guid'([^']+)'/)[1]||meta.Title!==t.title||meta.EnableVersioning!==true||meta.ItemCount!==442)throw Error('Exact complete versioned DoRA register required');
 const fields=await call('GET','/fields');save('schema.json',fields);if(fields.__next)throw Error('Incomplete schema');const schema=Object.fromEntries(fields.results.map(f=>[f.InternalName,f]));
 let writes=0,unchanged=0;
 for(let i=0;i<plan.rows.length;i++){
  const row=plan.rows[i],prefix=String(i+1).padStart(3,'0');
  const found=await call('GET','/items?'+new URLSearchParams({'$filter':"DORAActivityKey eq '"+row.source_key+"'",'$top':'2'}));
  if(found.__next||found.results.length!==1)throw Error('Unique retained source identity required');
  const before=found.results[0];save(prefix+'-before.json',before);const write=request(row,before,schema);
  if(!write){unchanged++;save(prefix+'-result.json',{outcome:'already_observed',writes:0});continue;}
  save(prefix+'-intent.json',{source_sha256:plan.source_sha256,source_key:row.source_key,...write,retries:0,redirects:0});writes++;
  let error=null;try{await call(write.method,write.path,write.body,write.headers);}catch{error='transport_or_native_failure';}
  const after=await call('GET','/items('+before.Id+')');save(prefix+'-after.json',after);
  if(Date.parse(after.DORAObservedUTC)!==Date.parse(row.observed_utc))throw Error('Uncertain observation write; never resend');
  const system=new Set(['__metadata','Modified','EditorId','EditorStringId','OData__UIVersionString','OData__UIVersion']);
  for(const k of new Set([...Object.keys(before),...Object.keys(after)]))if(k!=='DORAObservedUTC'&&!system.has(k)&&JSON.stringify(before[k])!==JSON.stringify(after[k]))throw Error('Unrelated stored field changed');
  save(prefix+'-result.json',{outcome:'observation_present',writes:1,transport_error:error});
  if((i+1)%25===0)console.log(JSON.stringify({verified:i+1,writes,unchanged}));
 }
 save('acceptance.json',{status:'PASS_DORA_OBSERVATION_ONLY',rows:442,writes,unchanged,source_fact_changes:0,relationship_changes:0,schedule_changes:0});console.log(JSON.stringify({rows:442,writes,unchanged}));
}

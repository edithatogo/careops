// SPDX-License-Identifier: Apache-2.0
// Existing guarded QH workload; immutable archive plus one create-only study row.
import fs from 'node:fs';
import {createHash} from 'node:crypto';
import {policy as evaluate} from './source_assertion_store.mjs';
import {selectedArchiveFolder} from './activity_observation_archive.mjs';
const hash=b=>createHash('sha256').update(b).digest('hex');
const policy=(op,payload)=>evaluate(op,payload,'scripts.study_source_admission');
export function validate(pin,plan){
 policy('validate',plan);
 const t=pin.studyAdmissionTarget,u=new URL(t?.site??'https://invalid.example');
 if(!t||u.protocol!=='https:'||u.username||u.password||u.search||u.hash
  ||!u.hostname.endsWith('.sharepoint.com')||!pin.resources.includes(u.origin)||!/^\/personal\/[A-Za-z0-9_-]+$/.test(u.pathname)
  ||!selectedArchiveFolder(pin,t.archiveFolder)
  ||!t.title||!t.listUrl.startsWith(t.site+"/_api/web/lists(guid'")
  ||!/^https:\/\/[^?#]+\/_api\/web\/lists\(guid'[0-9a-f-]{36}'\)$/.test(t.listUrl)
  ||!pin.readUrlPrefixes.includes(t.listUrl)
  ||plan.archive_folder_url!==t.site+t.archiveFolder.split('/').map(encodeURIComponent).join('/'))throw Error('Exact existing Studies/archive target required');
 return t;
}
export async function execute({target:t,plan,send,save}){
 policy('validate',plan);
 const base=t.listUrl;
 const call=async(method,url,data,binary=false)=>{
  try{return await send({method,url,data,headers:{Accept:'application/json;odata=verbose','Content-Type':Buffer.isBuffer(data)?'application/octet-stream':'application/json;odata=nometadata'},responseType:binary?'arraybuffer':'json',maxRedirects:0,timeout:30000});}
  catch(e){if(e.response?.status)return {status:e.response.status,data:e.response.data};throw Error('Unknown native outcome; reconcile only');}
 };
 const get=async(url,name)=>{const r=await call('GET',url);if(r.status!==200)throw Error('Exact native read failed');const d=r.data.d??r.data;save(name,d);return d;};
 const metadata=await get(base+'?$select=Id,Title,EnableVersioning','metadata.json');
 if(metadata.Title!==t.title||metadata.EnableVersioning!==true||metadata.Id.toLowerCase()!==base.match(/guid'([^']+)'/)[1].toLowerCase())throw Error('Exact versioned Studies list required');
 const schema=await get(base+'/fields','schema.json');
 if(schema.__next||!Array.isArray(schema.results))throw Error('Incomplete schema');policy('schema',schema.results);
 const lookup=base+'/items?'+new URLSearchParams({'$filter':"SourceKey eq '"+plan.after.SourceKey+"'",'$top':'2'});
 const same=r=>Object.entries(plan.after).every(([k,v])=>(r[k]??'')===v);
 const read=async name=>{const d=await get(lookup,name);if(d.__next||!Array.isArray(d.results)||d.results.length>1)throw Error('Duplicate or incomplete source identity');return d.results[0]??null;};
 let current=await read('preimage.json');if(current&&!same(current))throw Error('Existing study differs; preserve edits');
 const folder=new URL(t.site).pathname+t.archiveFolder;
 const folderEndpoint=t.site+"/_api/web/GetFolderByServerRelativePath(DecodedUrl='"+folder+"')";
 const parent=await get(folderEndpoint+'?$select=ServerRelativeUrl,UniqueId,Exists','archive-parent.json');
 if(parent.Exists!==true||parent.ServerRelativeUrl!==folder||!parent.UniqueId)throw Error('Exact existing archive folder required');
 const archiveURL=t.site+"/_api/web/GetFileByServerRelativePath(DecodedUrl=@f)/$value?@f='"+encodeURIComponent(folder+'/'+plan.archive.name)+"'";
 const bytes=Buffer.from(plan.archive.base64,'base64');
 const check=r=>r.status===200&&Buffer.from(r.data).length===bytes.length&&hash(Buffer.from(r.data))===plan.archive.sha256;
 let archived=await call('GET',archiveURL,undefined,true),archiveWrites=0;
 if(archived.status===404){
  save('archive-send-intent.json',{name:plan.archive.name,bytes:bytes.length,sha256:plan.archive.sha256,retries:0,overwrite:false});
  const posted=await call('POST',folderEndpoint+"/Files/Add(url='"+plan.archive.name+"',overwrite=false)",bytes);archiveWrites=1;
  save('archive-response.json',{status:posted.status});archived=await call('GET',archiveURL,undefined,true);
 }
 if(!check(archived))throw Error('Archive readback uncertain/different; never resend');
 save('archive-readback.json',{status:200,bytes:bytes.length,sha256:hash(Buffer.from(archived.data))});
 if(current)return {outcome:'unchanged_replay',writes:0,archive_writes:archiveWrites,item_id:current.Id};
 // Recheck exact absence after archival, before the only list mutation.
 current=await read('pre-send-lookup.json');if(current){if(!same(current))throw Error('Concurrent source conflict');return {outcome:'unchanged_replay',writes:0,archive_writes:archiveWrites,item_id:current.Id};}
 save('send-intent.json',{target:t,body:plan.after,retries:0});
 const posted=await call('POST',base+'/items',JSON.stringify(plan.after));save('response.json',{status:posted.status});
 current=await read('postimage.json');
 if(!current||!same(current))throw Error('Study create unverified; reconcile only');
 return {outcome:'study_present',writes:1,archive_writes:archiveWrites,item_id:current.Id};
}
export async function runGuarded({args,pin,auth,request}){
 const [planFile,directory]=args,plan=JSON.parse(fs.readFileSync(planFile)),t=validate(pin,plan);
 fs.mkdirSync(directory,{mode:0o700});
 const save=(n,v)=>{const fd=fs.openSync(directory+'/'+n,'wx',0o600);try{fs.writeFileSync(fd,JSON.stringify(v,null,2));fs.fsyncSync(fd);}finally{fs.closeSync(fd);}};
 try{
  const token=await auth.ensureAccessToken(new URL(t.site).origin,{log:async()=>{},logToStderr:async()=>{}},false);
  const result=await execute({target:t,plan,save,send:c=>request.req({...c,headers:{...c.headers,Authorization:'Bearer '+token}})});save('result.json',result);console.log(JSON.stringify(result));
 }catch(e){save('result.json',{outcome:'stopped_reconcile_only',message:e.message,retry_allowed:false});throw Error('Study admission stopped; inspect private receipts before any continuation');}
}

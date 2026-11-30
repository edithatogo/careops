// SPDX-License-Identifier: Apache-2.0
import fs from 'node:fs';
import path from 'node:path';
import {createHash} from 'node:crypto';
import {validLibraryFolder} from './activity_observation_archive.mjs';
const hash=b=>createHash('sha256').update(b).digest('hex');
export function validate(pin,plan,bytes){
 const t=pin.monthlyDocumentTarget;
 if(!t||JSON.stringify(t)!==JSON.stringify(plan.target))throw Error('Exact document target pin required');
 const site=new URL(t.site);
 if(site.protocol!=='https:'||site.username||site.password||site.search||site.hash||site.port
  ||!site.hostname.endsWith('.sharepoint.com')||!pin.resources.includes(site.origin)
  ||!/^\/personal\/[A-Za-z0-9_-]+$/.test(site.pathname)||pin.reportingSite!==t.site)throw Error('Exact private reporting site required');
 if(!validLibraryFolder(pin.reportingFolder)||t.folder!==site.pathname+pin.reportingFolder
  ||!/^structured-report-2026-09-docx-benchmark-r[235]\.(?:docx|manifest\.json)$/.test(t.name)||!/^[a-f0-9-]{36}$/i.test(t.folderId))throw Error('Existing reporting folder and selected benchmark revision required');
 if(hash(bytes)!==plan.sha256||bytes.length!==plan.bytes||!Buffer.isBuffer(bytes)||bytes.length>1000000||(t.name.endsWith('.docx')&&bytes.subarray(0,2).toString()!=='PK'))throw Error('Exact bounded DOCX bytes required');
 if(t.name.endsWith('.manifest.json')){
  const m=JSON.parse(bytes);
  if(m.format!=='rims-monthly-docx-revision-v1'||m.records!==14||m.reporting_month!=='2026-09'||m.readback_verified!==true||!/^[a-f0-9]{64}$/.test(m.output_sha256)||!m.source_context||!m.predecessor_edited_sha256)throw Error('Complete verified benchmark revision manifest required');
 }
 return t;
}
export async function runGuarded({args,pin,auth,request}){
 const [planPath,file,journal]=args;const plan=JSON.parse(fs.readFileSync(planPath));const bytes=fs.readFileSync(file);const t=validate(pin,plan,bytes);
 fs.mkdirSync(journal); // Existing journal refuses replay before a request.
 const save=(n,v)=>fs.writeFileSync(path.join(journal,n+'.json'),JSON.stringify(v),{flag:'wx',mode:0o600});
 const token=await auth.ensureAccessToken(new URL(t.site).origin,{log:async()=>{},logToStderr:async()=>{}},false);
 const folder="/_api/web/GetFolderByServerRelativePath(DecodedUrl='"+encodeURI(t.folder)+"')";
 const call=async(method,suffix,data,binary=false,allowMissing=false)=>{
  try{return await request.req({method,url:t.site+suffix,data,headers:{Authorization:'Bearer '+token,Accept:'application/json;odata=nometadata','Content-Type':'application/octet-stream'},responseType:binary?'arraybuffer':'json',maxRedirects:0,timeout:60000});}
  catch(e){if(allowMissing&&e.response?.status===404)return {status:404,data:null};throw Error('Native operation stopped HTTP '+(e.response?.status??'unknown')+'; reconcile journal, never resend');}
 };
 const parent=await call('get',folder+'?$select=UniqueId,ServerRelativeUrl,Exists');save('parent',parent.data);if(parent.data.UniqueId!==t.folderId||parent.data.ServerRelativeUrl!==t.folder||parent.data.Exists!==true)throw Error('Folder identity drift');
 const existing=await call('get',"/_api/web/GetFileByServerRelativePath(DecodedUrl='"+encodeURI(t.folder+'/'+t.name)+"')?$select=UniqueId,ETag,Length",undefined,false,true);
 save('destination-before',{status:existing.status,data:existing.data});
 if(existing.status!==404)throw Error('Existing revision preserved; select a new revision');
 save('upload-intent',{target:t,sha256:plan.sha256,overwrite:false,retries:0});
 const sent=await call('post',folder+"/Files/Add(url='"+t.name+"',overwrite=false)",bytes);save('upload',{status:sent.status,data:sent.data});
 const url="/_api/web/GetFileByServerRelativePath(DecodedUrl='"+encodeURI(t.folder+'/'+t.name)+"')/$value";
 const read=await call('get',url,undefined,true);const actual=Buffer.from(read.data);if(hash(actual)!==plan.sha256)throw Error('Stored bytes differ');
 fs.writeFileSync(path.join(journal,t.name.endsWith('.docx')?'readback.docx':'readback.json'),actual,{flag:'wx',mode:0o600});save('acceptance',{bytes:actual.length,sha256:hash(actual),readbackVerified:true});
}

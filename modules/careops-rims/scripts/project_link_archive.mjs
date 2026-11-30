// SPDX-License-Identifier: Apache-2.0
// Same qualified immutable-file transport as the accepted ARDC archive.
import fs from 'node:fs';
import path from 'node:path';
import {createHash} from 'node:crypto';
import {folderIdentity,selectedArchiveFolder} from './activity_observation_archive.mjs';
const hash=b=>createHash('sha256').update(b).digest('hex');
export function validate(pin,plan,directory){
 const t=pin.projectLinkArchiveTarget;
 if(!t||JSON.stringify(t)!==JSON.stringify(plan.target)||plan.format!=='project-link-archive-plan-v1')throw Error('Exact project archive pin required');
 const u=new URL(t.site);
 if(u.protocol!=='https:'||u.username||u.password||u.search||u.hash||!pin.resources.includes(u.origin)
  ||!/^\/personal\/[A-Za-z0-9_-]+$/.test(u.pathname)
  ||!selectedArchiveFolder(pin,t.parent)
  ||!/^project-links-[a-f0-9]{24}$/.test(t.child))throw Error('Exact existing archive root required');
 const bytes=fs.readFileSync(path.join(directory,'complete.json')),m=JSON.parse(bytes);
 if(hash(bytes)!==plan.marker_sha256||m.format!=='rims-project-link-archive-commit-v1'||m.complete!==true
  ||m.source_records!==442||m.source_projects!==375||m.legacy_records!==1||m.reviewed_bridges!==0
  ||m.source_identity_adjudication!==false||m.files.length!==2
  ||JSON.stringify(m.files.map(f=>f.name))!==JSON.stringify(['journal.json','projection.json']))throw Error('Complete unreviewed source journal required');
 for(const f of m.files){
  const local=path.join(directory,f.name);
  if(fs.lstatSync(local).isSymbolicLink()||f.bytes<1||f.bytes>20000000)throw Error('Bounded regular archive file required');
  const raw=fs.readFileSync(local);if(raw.length!==f.bytes||hash(raw)!==f.sha256)throw Error('Archive bytes differ');
 }
 const p=JSON.parse(fs.readFileSync(path.join(directory,'projection.json')));
 const source=p.records.filter(r=>r.identity_scope==='dora-source');
 if(source.length!==442||source.some(r=>r.status!=='candidate'||r.output_kind!=='dora')
  ||Object.values(p.bridges).some(r=>r.length)||new Set(source.map(r=>r.output_id)).size!==442
  ||JSON.stringify(source.map(r=>r.output_id).sort())!==JSON.stringify(m.source_keys))throw Error('Candidate/confirmed boundary differs');
 return m;
}
export async function runGuarded({args,auth,request,pin}){
 const [planFile,artifactDirectory,evidenceDirectory]=args,plan=JSON.parse(fs.readFileSync(planFile));
 const manifest=validate(pin,plan,artifactDirectory),t=plan.target;
 fs.mkdirSync(evidenceDirectory,{mode:0o700});
 const intentRoot=path.join(artifactDirectory,'native-send-intents');fs.mkdirSync(intentRoot,{recursive:true,mode:0o700});
 const claim=(suffix,value)=>{const file=path.join(intentRoot,hash(Buffer.from(t.site+suffix))+'.json'),fd=fs.openSync(file,'wx',0o600);try{fs.writeFileSync(fd,JSON.stringify(value));fs.fsyncSync(fd);}finally{fs.closeSync(fd);}};
 const save=(name,data)=>{const fd=fs.openSync(path.join(evidenceDirectory,name),'wx',0o600);try{fs.writeFileSync(fd,JSON.stringify(data));fs.fsyncSync(fd);}finally{fs.closeSync(fd);}};
 const token=await auth.ensureAccessToken(new URL(t.site).origin,{log:async()=>{},logToStderr:async()=>{}},false);
 const fullParent=new URL(t.site).pathname+t.parent,folder=fullParent+'/'+t.child;
 const endpoint=p=>"/_api/web/GetFolderByServerRelativePath(DecodedUrl='"+p+"')";
 const send=async(method,suffix,data,binary=false)=>{
  try{
   const response=await request.req({method,url:t.site+suffix,data,headers:{Authorization:'Bearer '+token,Accept:'application/json;odata=nometadata','Content-Type':Buffer.isBuffer(data)?'application/octet-stream':'application/json;odata=nometadata'},responseType:binary?'arraybuffer':'json',timeout:60000,maxRedirects:0});
   return {status:response.status,data:response.data};
  }catch(e){if(e.response?.status)return {status:e.response.status,data:null};throw Error('Transport outcome unknown; retain journal and reconcile only');}
 };
 const parent=await send('GET',endpoint(fullParent)+'?$select=ServerRelativeUrl,UniqueId,Exists');save('parent.json',parent);
 if(!folderIdentity(parent,fullParent))throw Error('Existing exact archive parent not qualified');
 const prior=await send('GET',endpoint(folder)+'?$select=ServerRelativeUrl,UniqueId,Exists');save('folder-before.json',prior);
 let folderId=folderIdentity(prior,folder);
 if(folderId===null){
  save('folder-intent.json',{folder,overwrite:false,retries:0});
  claim('/_api/web/folders:'+folder,{folder,retries:0});
  const created=await send('POST','/_api/web/folders',JSON.stringify({ServerRelativeUrl:folder}));save('folder-create.json',{status:created.status});
  const check=await send('GET',endpoint(folder)+'?$select=ServerRelativeUrl,UniqueId,Exists');save('folder-after.json',check);
  folderId=folderIdentity(check,folder);
  if(!folderId)throw Error('Folder creation unverified; never resubmit');
 }
 if(!/^[a-f0-9-]{36}$/i.test(folderId??''))throw Error('Existing folder identity required');
 let creates=0,reused=0;
 const write=async(name,bytes)=>{
  const prefix=name.replace(/\.json$/,''),url="/_api/web/GetFileByServerRelativePath(DecodedUrl=@f)/$value?@f='"+encodeURIComponent(folder+'/'+name)+"'";
  const existing=await send('GET',url,undefined,true);
  if(existing.status===200){if(hash(Buffer.from(existing.data))!==hash(bytes))throw Error('Immutable native filename collision');reused++;save(prefix+'-result.json',{status:'unchanged',sha256:hash(bytes),writes:0});return;}
  if(existing.status!==404)throw Error('Exact native absence unverified');
  save(prefix+'-intent.json',{name,bytes:bytes.length,sha256:hash(bytes),overwrite:false,retries:0});
  const destination=endpoint(folder)+"/Files/Add(url='"+name+"',overwrite=false)";
  claim(destination+':'+folderId,{name,folderId,sha256:hash(bytes),retries:0});
  const posted=await send('POST',destination,bytes);creates++;
  save(prefix+'-response.json',{status:posted.status,data:posted.data});
  const after=await send('GET',url,undefined,true);
  save(prefix+'-readback.json',{status:after.status,sha256:after.status===200?hash(Buffer.from(after.data)):null});
  if(after.status!==200||hash(Buffer.from(after.data))!==hash(bytes))throw Error('Native upload uncertain/different; never resend');
  save(prefix+'-result.json',{status:'exact_native_bytes',sha256:hash(bytes),bytes:bytes.length,writes:1});
 };
 for(const file of manifest.files){await write(file.name,fs.readFileSync(path.join(artifactDirectory,file.name)));console.log(JSON.stringify({verified:creates+reused,total:manifest.files.length}));}
 await write('complete.json',fs.readFileSync(path.join(artifactDirectory,'complete.json')));
 save('acceptance.json',{status:'PASS_NATIVE_PROJECT_LINK_ARCHIVE',target:t,records:manifest.source_records,shards:manifest.files.length,creates,reused,all_native_bytes_verified:true,model_admission:false});
 console.log(JSON.stringify({status:'PASS_NATIVE_PROJECT_LINK_ARCHIVE',records:manifest.source_records,creates,reused}));
}

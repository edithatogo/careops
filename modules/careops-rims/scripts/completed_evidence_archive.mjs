// SPDX-License-Identifier: Apache-2.0
// Immutable completed-evidence offload through the retained guarded QH client.
import fs from 'node:fs';
import path from 'node:path';
import {createHash} from 'node:crypto';
import {folderIdentity,selectedArchiveFolder} from './activity_observation_archive.mjs';
const hash=b=>createHash('sha256').update(b).digest('hex');
export function validate(pin,plan,directory){
 const t=pin.completedEvidenceArchiveTarget;
 if(!t||JSON.stringify(t)!==JSON.stringify(plan.target)||plan.format!=='completed-evidence-archive-plan-v1')throw Error('Exact private completed-evidence target required');
 const u=new URL(t.site);
 if(u.protocol!=='https:'||u.username||u.password||u.search||u.hash||!pin.resources.includes(u.origin)
  ||!/^\/personal\/[A-Za-z0-9_-]+$/.test(u.pathname)
  ||!selectedArchiveFolder(pin,t.parent)
  ||!/^completed-evidence-[0-9]{8}-[a-f0-9]{12}$/.test(t.child))throw Error('Existing QH archive target required');
 const raw=fs.readFileSync(path.join(directory,'complete.json')),m=JSON.parse(raw);
 if(hash(raw)!==plan.marker_sha256||m.format!=='rims-completed-evidence-archive-v1'||m.complete!==true||!Array.isArray(m.files)||!m.files.length)throw Error('Hash-bound complete offload inventory required');
 const seen=new Set();
 for(const f of m.files){
  if(!/^(?:evidence-index\.json|portfolio-consumer\.json|semantic-silver-[a-f0-9]{16}\.json|restore\.py|RESTORE\.md|bundle-[0-9]{2}\.tar\.gz\.part-[0-9]{3})$/.test(f.name)||seen.has(f.name)||f.bytes<1||f.bytes>20000000)throw Error('Unique bounded evidence part required');
  seen.add(f.name);const file=path.join(directory,f.name);
  if(fs.lstatSync(file).isSymbolicLink())throw Error('Regular evidence file required');
  const b=fs.readFileSync(file);if(b.length!==f.bytes||hash(b)!==f.sha256)throw Error('Evidence bytes changed');
 }
 if(!seen.has('evidence-index.json'))throw Error('Restoration index required');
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
 save('acceptance.json',{status:'PASS_NATIVE_COMPLETED_EVIDENCE_ARCHIVE',target:t,original_files:manifest.original_files,shards:manifest.files.length,creates,reused,all_native_bytes_verified:true,model_admission:false});
 console.log(JSON.stringify({status:'PASS_NATIVE_COMPLETED_EVIDENCE_ARCHIVE',original_files:manifest.original_files,creates,reused}));
}

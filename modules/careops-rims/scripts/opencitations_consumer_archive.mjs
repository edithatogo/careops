// SPDX-License-Identifier: Apache-2.0
import fs from 'node:fs';import path from 'node:path';import {createHash} from 'node:crypto';
import {folderIdentity,selectedArchiveFolder} from './activity_observation_archive.mjs';
const hash=b=>createHash('sha256').update(b).digest('hex');
export function validate(pin,plan,directory){
 const t=pin.opencitationsConsumerTarget;
 if(!t||JSON.stringify(t)!==JSON.stringify(plan.target)||plan.format!=='opencitations-consumer-archive-plan-v1')throw Error('Exact consumer archive pin required');
 const u=new URL(t.site);
 if(u.protocol!=='https:'||u.username||u.password||u.search||u.hash||!pin.resources.includes(u.origin)
  ||!/^\/personal\/[A-Za-z0-9_-]+$/.test(u.pathname)||!selectedArchiveFolder(pin,t.parent)
  ||!/^opencitations-consumer-[a-f0-9]{24}$/.test(t.child))throw Error('Exact retained source archive required');
 const bytes=fs.readFileSync(path.join(directory,'complete.json')),m=JSON.parse(bytes);
 if(hash(bytes)!==plan.marker_sha256||m.format!=='rims-opencitations-consumer-v1'||m.complete!==true||m.doi_count!==48||m.unique_bindings!==47
  ||m.ambiguous_dois.length!==1||m.incoming_observations!==344||m.metadata_candidates!==46||m.confirmed_relationships!==0||m.canonical_metadata_overwrite!==false||m.provider_calls!==0
  ||JSON.stringify(m.files.map(f=>f.name))!==JSON.stringify(['observations.json','metadata.json','incoming.json']))throw Error('Complete source-only consumer generation required');
 const counts=[48,46,344];
 for(let i=0;i<m.files.length;i++){
  const f=m.files[i],file=path.join(directory,f.name);
  if(fs.lstatSync(file).isSymbolicLink()||f.bytes<1||f.bytes>20000000||f.rows!==counts[i])throw Error('Bounded complete regular source file required');
  const raw=fs.readFileSync(file);if(raw.length!==f.bytes||hash(raw)!==f.sha256)throw Error('Source bytes changed');
  const rows=JSON.parse(raw);if(rows.length!==counts[i]||rows.some(r=>r.ConfirmedRelationship!==false||m.ambiguous_dois.includes(r.DOI)&&r.CanonicalKey!==null))throw Error('Ambiguity/confirmation boundary changed');
 }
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
 save('acceptance.json',{status:'PASS_NATIVE_OPENCITATIONS_CONSUMER_ARCHIVE',target:t,doi_observations:manifest.doi_count,shards:manifest.files.length,creates,reused,all_native_bytes_verified:true,model_admission:false});
 console.log(JSON.stringify({status:'PASS_NATIVE_OPENCITATIONS_CONSUMER_ARCHIVE',doi_observations:manifest.doi_count,creates,reused}));
}

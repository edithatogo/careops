// SPDX-License-Identifier: Apache-2.0
// Immutable, hash-bound ARDC projection archive; never overwrites source files.
import fs from 'node:fs';
import path from 'node:path';
import {createHash} from 'node:crypto';
const hash=b=>createHash('sha256').update(b).digest('hex');
export function validLibraryFolder(folder){
 return typeof folder==='string'&&folder.startsWith('/Documents/')
  &&folder.slice(1).split('/').every(part=>part!==''&&part!=='.'&&part!=='..'
   &&part===part.trim()&&/^[A-Za-z0-9 _.-]+$/.test(part));
}
export function selectedArchiveFolder(pin,folder){
 return validLibraryFolder(folder)&&typeof pin?.archiveFolder==='string'&&pin.archiveFolder===folder;
}
export function folderIdentity(response,expected){
 if(response.status===404)return null;
 if(response.status!==200||response.data?.ServerRelativeUrl!==expected)throw Error('Unexpected folder metadata');
 if(response.data.Exists===false)return null;
 if(response.data.Exists!==true||!/^[a-f0-9-]{36}$/i.test(response.data.UniqueId??''))throw Error('Real existing folder identity required');
 return response.data.UniqueId;
}
export function validate(pin,plan,directory){
 const t=pin.activityArchiveTarget;
 if(!t||JSON.stringify(t)!==JSON.stringify(plan.target)||plan.format!=='ardc-observation-archive-plan-v1')throw Error('Exact private activity archive pin required');
 const u=new URL(t.site);
 if(u.protocol!=='https:'||u.username||u.password||u.search||u.hash||!pin.resources.includes(u.origin)
  ||!/^\/personal\/[A-Za-z0-9_-]+$/.test(u.pathname)
  ||!selectedArchiveFolder(pin,t.parent)
  ||!/^ardc-activity-observations-[a-f0-9]{12}-[a-f0-9]{12}$/.test(t.child))throw Error('Selected existing archive root and immutable generation child required');
 const manifest=JSON.parse(fs.readFileSync(path.join(directory,'projection-manifest.json')));
 if(manifest.format!=='rims-ardc-activity-observations-v1'||manifest.records!==73731
  ||manifest.native_admission!==false||manifest.confirmed_relationships!==0
  ||!Array.isArray(manifest.files)||manifest.files.length!==74)throw Error('Complete unconfirmed activity projection required');
 const seen=new Set();let total=0;
 for(let i=0;i<manifest.files.length;i++){
  const f=manifest.files[i];
  if(f.name!==`ardc-activity-observations-${String(i).padStart(3,'0')}.json`||f.bytes<1||f.bytes>20000000||!/^[a-f0-9]{64}$/.test(f.sha256))throw Error('Exact ordered immutable shard required');
  const local=path.join(directory,f.name);if(fs.lstatSync(local).isSymbolicLink())throw Error('No artifact symlinks');
  const bytes=fs.readFileSync(local);if(bytes.length!==f.bytes||hash(bytes)!==f.sha256)throw Error('Shard bytes differ');
  const data=JSON.parse(bytes);if(data.format!==manifest.format||!Array.isArray(data.rows)||data.rows.length!==f.rows)throw Error('Shard accounting differs');
  for(const r of data.rows){
   if(!/^[0-9]+$/.test(r.SourceID)||r.SourceKey!=='ardc-activity:'+r.SourceID||seen.has(r.SourceKey)
    ||r.AffiliationConfirmed!==false||r.BusinessRelationshipConfirmed!==false
    ||r.CurrentProviderSnapshotVerified!==false||r.OriginalTransportBytesVerified!==false
    ||typeof r.RegistryObjectXML!=='string'||!r.RegistryObjectXML)throw Error('Unconfirmed unique source observations required');
   seen.add(r.SourceKey);total++;
  }
 }
 if(total!==manifest.records||hash(Buffer.from([...seen].sort().join('\n')))!==manifest.source_key_sha256)throw Error('Complete activity key set differs');
 return manifest;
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
 for(const file of manifest.files){await write(file.name,fs.readFileSync(path.join(artifactDirectory,file.name)));console.log(JSON.stringify({verified:creates+reused,total:74}));}
 const marker={format:'rims-ardc-activity-observations-commit-v1',complete:true,records:manifest.records,files:manifest.files,source_key_sha256:manifest.source_key_sha256,baseline_manifest_sha256:manifest.baseline_manifest_sha256,incremental_manifest_sha256:manifest.incremental_manifest_sha256,as_of:manifest.as_of,current_provider_snapshot_verified:false,confirmed_relationships:0,native_model_admission:false};
 await write('complete.json',Buffer.from(JSON.stringify(marker)));
 save('acceptance.json',{status:'PASS_NATIVE_ACTIVITY_PROJECTION_ARCHIVE',target:t,records:73731,shards:74,creates,reused,all_native_bytes_verified:true,model_admission:false});
 console.log(JSON.stringify({status:'PASS_NATIVE_ACTIVITY_PROJECTION_ARCHIVE',records:73731,creates,reused}));
}

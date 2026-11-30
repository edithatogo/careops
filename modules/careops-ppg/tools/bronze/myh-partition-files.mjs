// SPDX-License-Identifier: Apache-2.0
// Read before every create; an uncertain native mutation is never retried here.
import {sha,quote} from './sharepoint-client.mjs';
export function partitionFiles(native,folder){
 function fileRoute(name){
  if(!/^(?:original-[a-f0-9]{64}\.json\.source|index-[a-f0-9]{64}\.index\.json\.source|[a-f0-9]{64}\/(?:records\.parquet|source-context\.json|manifest\.json)|capture-[a-f0-9]{64}\.manifest\.json\.source)$/.test(name))throw Error('OUTSIDE_PARTITION_FILE_SCOPE');
  return "GetFileByServerRelativePath(decodedurl='"+quote(folder+'/'+name)+"')";
 }
 async function getFile(name){
  const route=fileRoute(name);let before;
  try{before=await native.get(route+'?$select=UniqueId,Length,ETag,ServerRelativeUrl');}catch(e){if(e.details?.status===404)return null;throw e;}
  const bytes=await native.get(route+'/$value',{binary:true}),after=await native.get(route+'?$select=UniqueId,Length,ETag,ServerRelativeUrl');
  if(!before.UniqueId||!before.ETag||before.UniqueId!==after.UniqueId||before.ETag!==after.ETag||before.ServerRelativeUrl!==folder+'/'+name||after.ServerRelativeUrl!==before.ServerRelativeUrl||Number(after.Length)!==bytes.length)throw Error('UNSTABLE_FILE_READ');
  return {bytes,pin:after};
 }
 async function ensureFile(name,bytes,allow){
  if(!Buffer.isBuffer(bytes)||bytes.length>134217728)throw Error('QUALIFIED_FILE_BYTES_REQUIRED');
  let found=await getFile(name),created=false;
  if(!found){
   if(!allow)throw Error('COMPLETE_FILE_MISSING');
   const parent=name.includes('/')?folder+'/'+name.slice(0,name.lastIndexOf('/')):folder,leaf=name.split('/').at(-1);
   await native.req('POST',"GetFolderByServerRelativePath(decodedurl='"+quote(parent)+"')/Files/AddUsingPath(decodedurl='"+quote(leaf)+"',overwrite=false)",bytes);
   created=true;found=await getFile(name);
  }
  if(!found||sha(found.bytes)!==sha(bytes))throw Error('NATIVE_FILE_HASH_DRIFT');
  return {path:found.pin.ServerRelativeUrl,sha256:sha(bytes),bytes:bytes.length,created,pin:found.pin};
 }
 async function ensureFolder(batch,allow){
  if(!/^[a-f0-9]{64}$/.test(batch))throw Error('EXACT_BATCH_FOLDER_REQUIRED');
  const expected=folder+'/'+batch,route="GetFolderByServerRelativePath(decodedurl='"+quote(expected)+"')?$select=Exists,UniqueId,ServerRelativeUrl";
  let found;try{found=await native.get(route);}catch(e){if(e.details?.status!==404)throw e;}
  if(!found){if(!allow)throw Error('COMPLETE_FOLDER_MISSING');await native.req('POST',"folders/AddUsingPath(decodedurl='"+quote(expected)+"')");found=await native.get(route);}
  if(!found.Exists||!found.UniqueId||found.ServerRelativeUrl!==expected)throw Error('BATCH_FOLDER_READBACK');return expected;
 }
 return {getFile,ensureFile,ensureFolder};
}

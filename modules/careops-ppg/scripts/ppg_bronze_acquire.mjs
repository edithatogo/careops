// SPDX-License-Identifier: Apache-2.0
// One CLI acquisition; original bytes and a dedicated cloud intake request.
import fs from 'node:fs';import path from 'node:path';import {execFileSync} from 'node:child_process';
import {connect,sha,quote} from '../tools/bronze/sharepoint-client.mjs';
const bindingPath=path.resolve(process.argv[2]??'');if(!process.argv[2])throw Error('PRIVATE_BINDING_REQUIRED');
const b=JSON.parse(fs.readFileSync(bindingPath)),root=path.dirname(bindingPath),c=await connect(b);
if(b.datasetId!=='aihw_myh0010')throw Error('EXACT_DATASET_REQUIRED');
const prepared=JSON.parse(execFileSync(path.resolve('.venv/bin/python'),['scripts/ppg_bronze_myhospitals.py','--contract','config/bronze/aihw_myh0010.json','--output',root+'/prepared'],{encoding:'utf8',timeout:180000}));
const raw=fs.readFileSync(prepared.new_capture),hash=sha(raw),name='capture-'+hash+'.capture.json',folder=b.objects.files.path;
const endpoint="GetFileByServerRelativePath(decodedurl='"+quote(folder+'/'+name)+"')";
let file;try{file=await c.get(endpoint+'?$select=UniqueId,ETag,Length');}catch(e){if(e.details?.status!==404)throw e;}
await c.effects(b.objects.files.id);await c.effects(b.objects.batches.id);
if(!file)await c.req('POST',"GetFolderByServerRelativePath(decodedurl='"+quote(folder)+"')/Files/AddUsingPath(decodedurl='"+quote(name)+"',overwrite=false)",raw);
const bytes=await c.get(endpoint+'/$value',{binary:true});
if(sha(bytes)!==hash)throw Error('ORIGINAL_BYTE_READBACK');
const base="lists(guid'"+b.objects.batches.id+"')",key='capture:'+hash;
let rows=await c.all(base+'/items?$filter='+encodeURIComponent("SourceKey eq '"+key+"'"));if(rows.length>1)throw Error('CAPTURE_IDENTITY_DRIFT');
if(!rows.length){await c.req('POST',base+'/items',{Title:'MYH0010 original capture',SourceKey:key,ObservedAt:new Date().toISOString(),CapturePath:folder+'/'+name,RecordCount:prepared.row_count,SourceLink:JSON.parse(fs.readFileSync('config/bronze/aihw_myh0010.json')).endpoint,ProcessingState:'Acquired'});rows=await c.all(base+'/items?$filter='+encodeURIComponent("SourceKey eq '"+key+"'"));}
if(rows.length!==1||rows[0].CapturePath!==folder+'/'+name)throw Error('CAPTURE_READBACK');
const receipt={at:new Date().toISOString(),captureId:rows[0].ID,originalSHA256:hash,rows:prepared.row_count,state:rows[0].ProcessingState,nativeOriginalVerified:true};
fs.writeFileSync(root+'/acquisition-'+Date.now()+'.json',JSON.stringify(receipt,null,2),{flag:'wx',mode:0o600});console.log(JSON.stringify(receipt));

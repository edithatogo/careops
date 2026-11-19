// SPDX-License-Identifier: Apache-2.0
import fs from 'node:fs';import path from 'node:path';
import{sha}from './sharepoint-client.mjs';import{canonical}from './abs-native-scope.mjs';
export async function stageAbsOriginals(files,c,capture,root,{allowCreate=true}={}){
 const originals={};
 for(const role of ['structure','data']){
  const entry=capture[role],h=entry.http;
  if(!/^[a-f0-9]{64}$/.test(h.sha256)||h.url!==c[role==='data'?'data_url':'structure_url']||h.status!==200||h.transport_complete!==true||!Number.isSafeInteger(h.bytes)||h.bytes<1||!Number.isFinite(Date.parse(h.received_at)))throw Error('ABS_ORIGINAL_HTTP_PROOF_REQUIRED');
  const file=fs.realpathSync(entry.path),directory=path.resolve(root,'originals',h.sha256)+path.sep;
  if(!file.startsWith(directory))throw Error('ABS_ORIGINAL_PATH_DRIFT');
  const bytes=fs.readFileSync(file);if(bytes.length!==h.bytes||sha(bytes)!==h.sha256)throw Error('ABS_ORIGINAL_BYTE_DRIFT');
  const stored=await files.ensureFile('original-'+role+'-'+h.sha256+'.source',bytes,allowCreate);
  originals[role]={path:stored.path,file_id:stored.pin.UniqueId,sha256:h.sha256,bytes:bytes.length};
 }
 const proof=Buffer.from(canonical({dataset_id:c.dataset_id,data:capture.data.http,structure:capture.structure.http})+'\n');
 const receipt=await files.ensureFile('source-http-'+sha(proof)+'.json.source',proof,allowCreate);
 return {originals,http:{path:receipt.path,sha256:sha(proof),bytes:proof.length}};
}

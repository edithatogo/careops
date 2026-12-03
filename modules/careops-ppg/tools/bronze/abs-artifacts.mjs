// SPDX-License-Identifier: Apache-2.0
import fs from 'node:fs';import path from 'node:path';
import{sha}from './sharepoint-client.mjs';import{canonical}from './abs-native-scope.mjs';
export async function stageAbsArtifacts(files,c,m,root,{allowCreate=true}={}){
 if(m.dataset_id!==c.dataset_id||m.contract_sha256!==sha(Buffer.from(canonical(c)))||m.status!=='prepared_local'||m.native_verified!==false||m.source_key_uniqueness_verified!==true||!/^[a-f0-9]{64}$/.test(m.batch_id)||!Array.isArray(m.record_parts)||!m.record_parts.length)throw Error('FULL_PREPARED_ABS_BATCH_REQUIRED');
 const names=[],parts=m.record_parts;let count=0;
 for(const [i,p]of parts.entries()){
  if(p.name!=='records-'+String(i).padStart(6,'0')+'.parquet'||!Number.isSafeInteger(p.rows)||p.rows<1||!Number.isSafeInteger(p.bytes)||p.bytes<1||p.sha256!==m.artifacts[p.name]||!/^[a-f0-9]{64}$/.test(p.content_sha256))throw Error('ABS_PART_INVENTORY_DRIFT');
  count+=p.rows;names.push(p.name);
 }
 names.push('schema-context.json');
 if(count!==m.row_count||canonical(names.sort())!==canonical(Object.keys(m.artifacts).sort()))throw Error('ABS_COMPLETE_INVENTORY_REQUIRED');
 const dir=path.resolve(root,'batches',m.batch_id),stored={};
 // Validate every local byte before the first native create.
 for(const name of names){const p=path.join(dir,name),checksum=m.artifacts[name];if(!/^[a-f0-9]{64}$/.test(checksum)||sha(fs.readFileSync(p))!==checksum)throw Error('ABS_LOCAL_ARTIFACT_DRIFT');const part=parts.find(x=>x.name===name);if(part&&fs.statSync(p).size!==part.bytes)throw Error('ABS_PART_BYTE_COUNT_DRIFT');}
 await files.ensureFolder(m.batch_id,allowCreate);
 for(const name of names){const bytes=fs.readFileSync(path.join(dir,name));if(sha(bytes)!==m.artifacts[name])throw Error('ABS_LOCAL_ARTIFACT_DRIFT');const item=await files.ensureFile(m.batch_id+'/'+name,bytes,allowCreate);stored[name]={path:item.path,sha256:m.artifacts[name],bytes:bytes.length};}
 return {row_count:count,artifacts:stored};
}

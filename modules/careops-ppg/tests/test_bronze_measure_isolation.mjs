// SPDX-License-Identifier: Apache-2.0
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import {spawnSync} from 'node:child_process';
import {fileURLToPath} from 'node:url';
import {verifyObjects} from '../tools/bronze/myhospitals-worker.mjs';
const repo=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
test('a native List from another measure is rejected before effects or delivery',async()=>{
 const objects=Object.fromEntries(['rows','batches','files'].map((key,n)=>[key,{id:'00000000-0000-0000-0000-00000000000'+n,title:'Bronze AIHW MYH0002'+(['',' Batches',' Files'][n]),path:'/fictional/'+key}]));
 const c={get:async()=>({Id:objects.rows.id,Title:'Bronze AIHW MYH0003',RootFolder:{ServerRelativeUrl:objects.rows.path}})};
 await assert.rejects(verifyObjects(c,{objects},'Bronze AIHW MYH0002'),/NATIVE_DATASET_OBJECT_DRIFT/);
 const duplicate=structuredClone(objects);duplicate.files.id=duplicate.rows.id;
 await assert.rejects(verifyObjects(c,{objects:duplicate},'Bronze AIHW MYH0002'),/DISTINCT_DATASET_OBJECTS_REQUIRED/);
});
for(const code of ['myh0002','myh0003','myh0004','myh0005','myh0006','myh0008']){
 test(code+' refuses another dataset binding before any native initialization',()=>{
  const root=fs.mkdtempSync(path.join(os.tmpdir(),'bronze-measure-'));
  try{
   const binding=path.join(root,'binding.json');
   fs.writeFileSync(binding,JSON.stringify({datasetId:'aihw_myh0001',objects:{rows:{},batches:{},files:{}}}));
   const result=spawnSync(process.execPath,['scripts/ppg_bronze_'+code+'_worker.mjs','--binding',binding],{cwd:repo,encoding:'utf8'});
   assert.notEqual(result.status,0);assert.match(result.stderr,/EXACT_MEASURE_BINDING_REQUIRED/);
   assert.deepEqual(fs.readdirSync(root),['binding.json']);
  }finally{fs.rmSync(root,{recursive:true,force:true});}
 });
 test(code+' refuses source contract pin drift before any native initialization',()=>{
  const root=fs.mkdtempSync(path.join(os.tmpdir(),'bronze-measure-'));
  try{
   const binding=path.join(root,'binding.json');
   fs.writeFileSync(binding,JSON.stringify({datasetId:'aihw_'+code,contractSHA256:'invalid-fictional-pin',objects:{rows:{},batches:{},files:{}}}));
   const result=spawnSync(process.execPath,['scripts/ppg_bronze_'+code+'_worker.mjs','--binding',binding],{cwd:repo,encoding:'utf8'});
   assert.notEqual(result.status,0);assert.match(result.stderr,/SOURCE_CONTRACT_PIN_DRIFT/);
   assert.deepEqual(fs.readdirSync(root),['binding.json']);
  }finally{fs.rmSync(root,{recursive:true,force:true});}
 });
}

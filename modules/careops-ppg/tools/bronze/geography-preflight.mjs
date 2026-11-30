// SPDX-License-Identifier: Apache-2.0
// Exact twelve-target absence read; no provisioning, activation or retry.
import fs from 'node:fs';
import {connect,quote,sha} from './sharepoint-client.mjs';
import {geographyDatasets,geographyScope,canonical} from './geography-scope.mjs';
const paths=process.argv.slice(2);
if(paths.length!==geographyDatasets.length)throw Error('SIX_PRIVATE_BINDINGS_REQUIRED');
const bindings=paths.map(p=>JSON.parse(fs.readFileSync(p)));
if(canonical(bindings.map(b=>b.datasetId).sort())!==canonical([...geographyDatasets].sort())||new Set(bindings.map(b=>b.sourceConfig)).size!==1)throw Error('EXACT_DATASETS_AND_EXISTING_WORKLOAD_REQUIRED');
for(const b of bindings){
 const s=geographyScope(b.datasetId);
 if(canonical(b.titles)!==canonical(s.titles)||b.contractSHA256!==sha(fs.readFileSync(s.contractFile))||b.dataRoot!==s.dataRoot||!b.objects||Object.keys(b.objects).length)throw Error('UNALLOCATED_EXACT_SOURCE_STORES_REQUIRED');
}
const c=await connect(bindings[0]),out=[];
for(const b of bindings){
 for(const title of b.titles){
  const found=await c.all('lists?$select=Id,Title,BaseTemplate&$filter='+encodeURIComponent("Title eq '"+quote(title)+"'"));
  if(found.length)throw Error('UNALLOCATED_GEOGRAPHY_STORE_ALREADY_EXISTS');out.push({dataset:b.datasetId,title,absent:true});
 }
}
console.log(JSON.stringify({at:new Date().toISOString(),nativeMutations:0,targets:out},null,2));

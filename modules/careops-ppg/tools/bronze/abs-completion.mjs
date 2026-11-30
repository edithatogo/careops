// SPDX-License-Identifier: Apache-2.0
import{sha}from './sharepoint-client.mjs';import{canonical}from './abs-native-scope.mjs';
export function absCompletion(c,m,b,originals,artifacts,list){
 const folder=b.objects.files.path,inside=p=>typeof p==='string'&&p.startsWith(folder+'/');
 if(c.dataset_id!==b.datasetId||m.dataset_id!==c.dataset_id||m.contract_sha256!==sha(Buffer.from(canonical(c)))||artifacts.row_count!==m.row_count||!Number.isSafeInteger(m.row_count)||m.row_count<1||list.verified!==m.row_count||list.id!==b.objects.rows.id)throw Error('ABS_ALL_STORES_VERIFIED_REQUIRED');
 for(const role of ['data','structure']){
  const stored=originals.originals[role],h=m.primary_capture[role].http;
  if(!inside(stored.path)||stored.sha256!==h.sha256||stored.bytes!==h.bytes)throw Error('ABS_COMPLETE_ORIGINAL_DRIFT');
 }
 if(!inside(originals.http.path)||!/^[a-f0-9]{64}$/.test(originals.http.sha256)||!Number.isSafeInteger(originals.http.bytes)||originals.http.bytes<1)throw Error('ABS_COMPLETE_HTTP_PROOF_REQUIRED');
 if(canonical(Object.keys(artifacts.artifacts).sort())!==canonical(Object.keys(m.artifacts).sort()))throw Error('ABS_COMPLETE_ARTIFACT_INVENTORY_DRIFT');
 for(const [name,value]of Object.entries(artifacts.artifacts))if(value.path!==folder+'/'+m.batch_id+'/'+name||value.sha256!==m.artifacts[name]||!Number.isSafeInteger(value.bytes)||value.bytes<1)throw Error('ABS_COMPLETE_ARTIFACT_DRIFT');
 return {dataset_id:c.dataset_id,batch_id:m.batch_id,status:'complete',native_verified:true,contract_sha256:m.contract_sha256,schema_version:m.schema_version,row_count:m.row_count,source_content_sha256:m.source_content_sha256,structure_semantic_sha256:m.structure_semantic_sha256,originals:originals.originals,source_http:originals.http,artifacts:artifacts.artifacts,sharepoint_list:{id:list.id,verified_rows:list.verified},licence:c.licence,attribution:c.attribution};
}

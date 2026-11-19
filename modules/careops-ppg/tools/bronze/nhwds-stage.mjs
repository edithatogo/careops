import{stageNhwdsNotices}from './nhwds-notices.mjs';
// SPDX-License-Identifier: Apache-2.0
import fs from 'node:fs';import path from 'node:path';import{sha}from './sharepoint-client.mjs';import{nhwdsScope,canonical}from './nhwds-scope.mjs';
export async function stageNhwdsBatch(files,b,m,{allowCreate=true}={}){
 const s=nhwdsScope(b.datasetId),c=s.c;
 if(!/^[a-f0-9]{64}$/.test(m.source_sha256)||b.dataRoot!==s.dataRoot||m.dataset_id!==b.datasetId||m.contract_sha256!==sha(Buffer.from(canonical(c)))||m.batch_id!==sha(Buffer.from(canonical([c,m.source_sha256])))||m.table_count!==c.tables.length||m.status!=='prepared_local'||m.native_verified!==false||!Number.isSafeInteger(m.cell_count)||m.cell_count<1||canonical(Object.keys(m.artifacts).sort())!==canonical(['cells.parquet','page.parquet']))throw Error('EXACT_COMPLETE_NHWDS_BATCH_REQUIRED');
 const root=s.dataRoot,original=path.join(root,'originals',m.source_sha256,'source.html'),raw=fs.readFileSync(original);
 if(sha(raw)!==m.source_sha256)throw Error('NHWDS_ORIGINAL_BYTE_DRIFT');
 const selected=fs.readdirSync(root+'/captures').filter(n=>n.endsWith('.json')).map(n=>JSON.parse(fs.readFileSync(root+'/captures/'+n)).http).filter(h=>h.status===200&&h.url===c.source_url&&h.sha256===m.source_sha256&&h.bytes===raw.length&&Number.isFinite(Date.parse(h.retrieved_at))).sort((a,b)=>Date.parse(a.retrieved_at)-Date.parse(b.retrieved_at));
 if(!selected.length)throw Error('ACTUAL_NHWDS_HTTP_PROOF_REQUIRED');
 const http=Object.fromEntries(Object.entries(selected[0]).filter(([k])=>k!=='revalidation')),dir=root+'/batches/'+m.batch_id;
 for(const[name,checksum]of Object.entries(m.artifacts))if(sha(fs.readFileSync(dir+'/'+name))!==checksum)throw Error('NHWDS_LOCAL_ARTIFACT_DRIFT');
 const notices=await stageNhwdsNotices(files,b,{allowCreate});
 const stored=await files.ensureFile('original-'+m.batch_id+'.html.source',raw,allowCreate),proof=Buffer.from(canonical(http)+'\n'),httpFile=await files.ensureFile('source-http-'+m.batch_id+'.json.source',proof,allowCreate);
 await files.ensureFolder(m.batch_id,allowCreate);const artifacts={};
 for(const[name,checksum]of Object.entries(m.artifacts)){const bytes=fs.readFileSync(dir+'/'+name);if(sha(bytes)!==checksum)throw Error('NHWDS_LOCAL_ARTIFACT_DRIFT');const file=await files.ensureFile(m.batch_id+'/'+name,bytes,allowCreate);artifacts[name]={path:file.path,sha256:checksum,bytes:bytes.length};}
 return {notices,original:{path:stored.path,file_id:stored.pin.UniqueId,sha256:m.source_sha256,bytes:raw.length},source_http:{path:httpFile.path,sha256:sha(proof),metadata:http},artifacts};
}

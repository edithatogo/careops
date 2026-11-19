// SPDX-License-Identifier: Apache-2.0
import fs from 'node:fs';import path from 'node:path';import{nhwdsScope}from './nhwds-scope.mjs';import{sha}from './sharepoint-client.mjs';
export async function stageNhwdsNotices(files,b,{allowCreate=true}={}){
 const s=nhwdsScope(b.datasetId),repo=path.resolve(path.dirname(s.contractFile),'../../..'),root=path.join(repo,'.local/bronze-met-source-refresh-20261107'),receipts=JSON.parse(fs.readFileSync(root+'/terms-verification.json')),inputs=[];
 for(const kind of ['copyright','disclaimer']){
  const url='https://hwd.health.gov.au/using-our-website/'+kind+'.html',matches=receipts.filter(r=>r.url===url);
  if(matches.length!==1||matches[0].status!==200)throw Error('NHWDS_ACTUAL_NOTICE_HTTP_PROOF_REQUIRED');
  const bytes=fs.readFileSync(root+'/'+kind+'.html'),h=matches[0];if(sha(bytes)!==h.sha256||bytes.length!==h.bytes)throw Error('NHWDS_PUBLISHER_NOTICE_DRIFT');inputs.push({kind,bytes,http:h});
 }
 const out=[];
 for(const value of inputs){const stored=await files.ensureFile('notice-'+value.kind+'-'+value.http.sha256+'.html.source',value.bytes,allowCreate);out.push({kind:value.kind,path:stored.path,sha256:value.http.sha256,bytes:value.bytes.length,source_http:value.http});}
 return out;
}

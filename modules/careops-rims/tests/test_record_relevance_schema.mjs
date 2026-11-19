// SPDX-License-Identifier: Apache-2.0
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import {runGuarded} from '../scripts/project_link_schema.mjs';

test('relevance schema preserves existing project fields and an unchanged replay writes nothing',async()=>{
 const root=fs.mkdtempSync(path.join(os.tmpdir(),'rims-relevance-schema-'));
 try{
  const listUrl="https://example.sharepoint.com/sites/test/_api/web/lists(guid'00000000-0000-4000-8000-000000000001')";
  const fields=['RelevanceJournal','RelevanceProjection'];
  const target={listUrl,itemId:1,journalField:fields[0],projectionField:fields[1]};
  const pin={resources:['https://example.sharepoint.com'],readUrlPrefixes:[listUrl]};
  const initial={journal:'[]',projection:'{"decisions":[]}'};
  const files=['target.json','initial.json'].map(n=>path.join(root,n));
  fs.writeFileSync(files[0],JSON.stringify(target));fs.writeFileSync(files[1],JSON.stringify(initial));
  let writes=0;
  const schema=[];
  const item={Id:1,Title:'Existing evidence',ProjectLinkJournal:'retained',ProjectLinkProjection:'retained',__metadata:{etag:'"1"'}};
  const request={req:async c=>{
   assert.equal(c.maxRedirects,0);
   const response=body=>({status:200,data:JSON.stringify({d:body})});
   if(c.method==='GET'){
    if(c.url===listUrl+'?$select=Id,Title,EnableVersioning')return response({Id:'00000000-0000-4000-8000-000000000001',Title:'RIMS Outcome Evidence',EnableVersioning:true});
    if(c.url===listUrl+'/fields')return response({results:schema});
    if(c.url.includes('/fields/getbyinternalnameortitle'))return response(schema.find(f=>c.url.includes("('"+f.InternalName+"')")));
    assert.equal(c.url,listUrl+'/items(1)');return response(item);
   }
   ++writes;
   const data=JSON.parse(c.data);
   if(c.url.endsWith('/fields/createfieldasxml')){
    const name=/Name="([^"]+)"/.exec(data.parameters.SchemaXml)[1];assert.ok(fields.includes(name));
    schema.push({InternalName:name,TypeAsString:'Note',RichText:false,AppendOnly:false,ReadOnlyField:false});
    return response({});
   }
   assert.equal(c.headers['IF-MATCH'],'"1"');
   assert.deepEqual(Object.keys(data).sort(),[...fields].sort());Object.assign(item,data);return {status:204,data:''};
  }};
  const auth={ensureAccessToken:async()=> 'fictional-test-token'};
  await runGuarded({args:[...files,path.join(root,'first')],auth,request,pin,fields});
  assert.equal(writes,3);assert.equal(item.ProjectLinkJournal,'retained');
  await runGuarded({args:[...files,path.join(root,'replay')],auth,request,pin,fields});
  assert.equal(writes,3);assert.equal(JSON.parse(fs.readFileSync(path.join(root,'replay/result.json'))).writes,0);
  await assert.rejects(runGuarded({args:[...files,path.join(root,'bad')],auth,request,pin,fields:['OutcomeJournal','OutcomeProjection']}),/approved field pair/);
  assert.equal(writes,3);
 }finally{fs.rmSync(root,{recursive:true,force:true});}
});

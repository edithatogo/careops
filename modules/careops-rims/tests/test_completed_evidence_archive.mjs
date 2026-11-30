// SPDX-License-Identifier: Apache-2.0
import {test} from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import {createHash} from 'node:crypto';
import {validate} from '../scripts/completed_evidence_archive.mjs';
const hash=b=>createHash('sha256').update(b).digest('hex');
test('new dated generation retains exact target and hash guards',()=>{
 const dir=fs.mkdtempSync(path.join(os.tmpdir(),'rims-archive-'));
 try{
  const index=Buffer.from('{}');fs.writeFileSync(path.join(dir,'evidence-index.json'),index);
  const consumer=Buffer.from(JSON.stringify({format:'rims-live-portfolio-source-consumer-v1',confirmed_business_links:false}));
  fs.writeFileSync(path.join(dir,'portfolio-consumer.json'),consumer);
  const marker=Buffer.from(JSON.stringify({format:'rims-completed-evidence-archive-v1',complete:true,files:[{name:'evidence-index.json',bytes:index.length,sha256:hash(index)},{name:'portfolio-consumer.json',bytes:consumer.length,sha256:hash(consumer)}]}));
  fs.writeFileSync(path.join(dir,'complete.json'),marker);
  const target={site:'https://example.sharepoint.com/personal/example_operator',parent:'/Documents/Fictional archive',child:'completed-evidence-20261107-abcdef123456'};
  const pin={resources:['https://example.sharepoint.com'],archiveFolder:target.parent,completedEvidenceArchiveTarget:target};
  const plan={format:'completed-evidence-archive-plan-v1',target,marker_sha256:hash(marker)};
  assert.equal(validate(pin,plan,dir).complete,true);
  assert.throws(()=>validate({...pin,archiveFolder:'/Documents/Other'},plan,dir),/archive target/);
  assert.throws(()=>validate({...pin,archiveFolder:undefined},plan,dir),/archive target/);
  assert.throws(()=>validate(pin,{...plan,target:{...target,child:'completed-evidence-20261107-abcdef123457'}},dir),/Exact private/);
  fs.writeFileSync(path.join(dir,'evidence-index.json'),'changed');
  assert.throws(()=>validate(pin,plan,dir),/bytes changed/);
 }finally{fs.rmSync(dir,{recursive:true});}
});

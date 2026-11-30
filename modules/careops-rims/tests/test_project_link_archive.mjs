// SPDX-License-Identifier: Apache-2.0
import test from 'node:test';import assert from 'node:assert/strict';import fs from 'node:fs';import os from 'node:os';import path from 'node:path';import {createHash} from 'node:crypto';
import {validate} from '../scripts/project_link_archive.mjs';
const hash=b=>createHash('sha256').update(b).digest('hex');
function fixture(){
 const dir=fs.mkdtempSync(path.join(os.tmpdir(),'rims-project-archive-'));
 const target={site:'https://example.invalid/personal/example_operator',parent:'/Documents/Fictional archive',child:'project-links-'+'a'.repeat(24)};
 const rows=Array.from({length:442},(_,i)=>({output_id:'dora:'+String(i).padStart(3,'0'),output_kind:'dora',status:'candidate',identity_scope:'dora-source'}));
 fs.writeFileSync(path.join(dir,'journal.json'),'{}');fs.writeFileSync(path.join(dir,'projection.json'),JSON.stringify({records:rows,bridges:{dora:[]}}));
 const marker={format:'rims-project-link-archive-commit-v1',complete:true,source_records:442,source_projects:375,legacy_records:1,reviewed_bridges:0,source_identity_adjudication:false,source_keys:rows.map(r=>r.output_id),files:['journal.json','projection.json'].map(name=>{const b=fs.readFileSync(path.join(dir,name));return {name,bytes:b.length,sha256:hash(b)}})};
 const b=Buffer.from(JSON.stringify(marker));fs.writeFileSync(path.join(dir,'complete.json'),b);
 return {dir,pin:{resources:['https://example.invalid'],archiveFolder:target.parent,projectLinkArchiveTarget:target},plan:{format:'project-link-archive-plan-v1',target,marker_sha256:hash(b)}};
}
test('exact complete candidate archive and immutable-byte refusal',()=>{const f=fixture();try{assert.equal(validate(f.pin,f.plan,f.dir).source_records,442);fs.appendFileSync(path.join(f.dir,'journal.json'),' ');assert.throws(()=>validate(f.pin,f.plan,f.dir),/bytes differ/)}finally{fs.rmSync(f.dir,{recursive:true})}});
test('changed completion marker or native target refused before auth',()=>{const f=fixture();try{assert.throws(()=>validate(f.pin,{...f.plan,target:{...f.plan.target,child:'other'}},f.dir),/pin/);assert.throws(()=>validate({...f.pin,archiveFolder:'/Documents/Other'},f.plan,f.dir),/archive root/);fs.appendFileSync(path.join(f.dir,'complete.json'),' ');assert.throws(()=>validate(f.pin,f.plan,f.dir),/unreviewed/)}finally{fs.rmSync(f.dir,{recursive:true})}});

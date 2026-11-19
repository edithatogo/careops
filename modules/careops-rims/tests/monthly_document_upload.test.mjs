import test from 'node:test';
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {validate} from '../scripts/monthly_document_upload.mjs';
test('exact target/hash required; drift refused',()=>{
 const bytes=Buffer.from('PKfixture');const target={site:'https://example.sharepoint.com/personal/example_operator',folder:'/personal/example_operator/Documents/Fictional reporting',name:'structured-report-2026-09-docx-benchmark-r2.docx',folderId:'11111111-1111-1111-1111-111111111111'};
 const pin={monthlyDocumentTarget:target,reportingSite:target.site,reportingFolder:'/Documents/Fictional reporting',resources:['https://example.sharepoint.com']};const plan={target,bytes:bytes.length,sha256:createHash('sha256').update(bytes).digest('hex')};assert.equal(validate(pin,plan,bytes),target);assert.throws(()=>validate(pin,{...plan,sha256:'0'.repeat(64)},bytes));assert.throws(()=>validate(pin,{...plan,target:{...target,name:'issued.docx'}},bytes));assert.throws(()=>validate({...pin,reportingSite:undefined},plan,bytes));assert.throws(()=>validate({...pin,reportingFolder:'/Documents/Other'},plan,bytes));assert.throws(()=>validate({...pin,reportingFolder:'/Documents/../Other'},plan,bytes));
});
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import {runGuarded} from '../scripts/monthly_document_upload.mjs';
test('existing edited destination stops before intent and POST',async()=>{
 const dir=fs.mkdtempSync(path.join(os.tmpdir(),'monthly-upload-'));
 try{
 const bytes=Buffer.from('PKfixture');const target={site:'https://example.sharepoint.com/personal/example_operator',folder:'/personal/example_operator/Documents/Fictional reporting',name:'structured-report-2026-09-docx-benchmark-r2.docx',folderId:'11111111-1111-1111-1111-111111111111'};
 const plan={target,bytes:bytes.length,sha256:createHash('sha256').update(bytes).digest('hex')};fs.writeFileSync(path.join(dir,'plan'),JSON.stringify(plan));fs.writeFileSync(path.join(dir,'file'),bytes);const methods=[];
 await assert.rejects(runGuarded({args:[path.join(dir,'plan'),path.join(dir,'file'),path.join(dir,'journal')],pin:{monthlyDocumentTarget:target,reportingSite:target.site,reportingFolder:'/Documents/Fictional reporting',resources:['https://example.sharepoint.com']},auth:{ensureAccessToken:async()=> 'fixture-token'},request:{req:async o=>{methods.push(o.method);return {status:200,data:methods.length===1?{UniqueId:target.folderId,ServerRelativeUrl:target.folder,Exists:true}:{UniqueId:'existing'}};}}}),/Existing revision preserved/);
 assert.deepEqual(methods,['get','get']);assert.equal(fs.existsSync(path.join(dir,'journal','upload-intent.json')),false);
 }finally{fs.rmSync(dir,{recursive:true,force:true});}
});

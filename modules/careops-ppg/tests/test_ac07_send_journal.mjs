import {test} from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import {createAc07SendJournal} from '../tools/accreditation/ac07-send-journal.mjs';

function setup(){const dir=fs.mkdtempSync(path.join(os.tmpdir(),'ac07-journal-')),file=path.join(dir,'send.json'),options={path:file,stage:'record',targetId:'11111111-1111-4111-8111-111111111111',payloadSHA256:'a'.repeat(64),expectedUrl:'https://example.test/site/_api/exact'};return{dir,file,options,request:{method:'POST',url:options.expectedUrl,actualSHA256:options.payloadSHA256,maxRedirects:0}};}
test('durably records exactly one send and verified reconciliation',()=>{const x=setup();try{const j=createAc07SendJournal(x.options);assert.equal(JSON.parse(fs.readFileSync(x.file)).phase,'prepared');j.markSent(x.request);assert.equal(JSON.parse(fs.readFileSync(x.file)).phase,'sent');assert.throws(()=>j.markSent(x.request),/ONE_SEND/);assert.throws(()=>j.markReconciled({verified:false,status:201}),/RECONCILIATION/);j.markReconciled({verified:true,status:201});assert.equal(JSON.parse(fs.readFileSync(x.file)).phase,'reconciled');j.close();assert.throws(()=>createAc07SendJournal(x.options),{code:'EEXIST'});}finally{fs.rmSync(x.dir,{recursive:true,force:true});}});
test('rejects changed request without recording a send',()=>{for(const change of [r=>r.method='GET',r=>r.url+='-other',r=>r.actualSHA256='b'.repeat(64),r=>r.maxRedirects=1]){const x=setup();try{const j=createAc07SendJournal(x.options);change(x.request);assert.throws(()=>j.markSent(x.request),/ONE_SEND/);assert.equal(JSON.parse(fs.readFileSync(x.file)).phase,'prepared');j.close();}finally{fs.rmSync(x.dir,{recursive:true,force:true});}}});
test('an interrupted prepared journal cannot be replaced or retried',()=>{const x=setup();try{const j=createAc07SendJournal(x.options);j.close();assert.throws(()=>createAc07SendJournal(x.options),{code:'EEXIST'});assert.equal(JSON.parse(fs.readFileSync(x.file)).sends,0);}finally{fs.rmSync(x.dir,{recursive:true,force:true});}});

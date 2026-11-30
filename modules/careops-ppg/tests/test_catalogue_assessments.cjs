const test=require('node:test');const assert=require('node:assert/strict');
const site='https://example.test/sites/workbench',listId='00000000-0000-4000-8000-000000000001';
const row={Title:'Fictional',AssessmentKey:'key',AssessmentComplete:false,CurrentAuthorityVerified:false};
test('batch is bounded to the exact list and refuses unsafe progress',async()=>{
 const {createBatch}=await import('../tools/review-intelligence/catalogue-assessments.mjs');
 const b=createBatch(site,listId,[row]);assert.ok(b.body.includes("lists(guid'"+listId+"')/items"));
 for(const invalid of [[row,row],[{...row,AssessmentComplete:true}],[{...row,Unknown:'x'}]])assert.throws(()=>createBatch(site,listId,invalid));
 assert.throws(()=>createBatch('http://example.test',listId,[row]));
});
test('native replay is zero-write; edited row preserved',async()=>{
 const {persistProgress}=await import('../tools/review-intelligence/catalogue-assessments.mjs');let sends=0;
 const options={site,listId,payloads:[row],read:async()=>[{...row,Id:1}],send:async()=>{sends++;},journal:async()=>{}};
 assert.equal((await persistProgress(options)).created,0);assert.equal(sends,0);
 await assert.rejects(persistProgress({...options,read:async()=>[{...row,Title:'Human edit'}]}),/PRESERVE/);assert.equal(sends,0);
});
test('uncertain batch does not retry or checkpoint; success requires readback',async()=>{
 const {persistProgress}=await import('../tools/review-intelligence/catalogue-assessments.mjs');let sends=0;const journal=[];
 const options={site,listId,payloads:[row],read:async()=>[],send:async()=>{sends++;throw Error('lost acknowledgement');},journal:async x=>journal.push(x)};
 await assert.rejects(persistProgress(options),/lost acknowledgement/);assert.equal(sends,1);assert.equal(journal.length,1);assert.equal(journal[0].phase,'intent');
 let reads=0;
 const r=await persistProgress({...options,read:async()=>++reads===1?[]:[row],send:async()=> 'HTTP/1.1 201 Created'});assert.equal(r.created,1);
 await assert.rejects(persistProgress({...options,send:async()=> 'HTTP/1.1 201 Created'}),/READBACK/);
});

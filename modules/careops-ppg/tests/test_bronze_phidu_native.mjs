// SPDX-License-Identifier: Apache-2.0
import test from 'node:test';import assert from 'node:assert/strict';import fs from 'node:fs';import{createHash}from 'node:crypto';
import{scope,validatePrepared,validateCapture}from '../tools/bronze/phidu-worker.mjs';
const ordered=x=>Array.isArray(x)?x.map(ordered):x&&typeof x==='object'?Object.fromEntries(Object.keys(x).sort().map(k=>[k,ordered(x[k])])):x;
const hash=x=>createHash('sha256').update(JSON.stringify(ordered(x))).digest('hex');
const c=JSON.parse(fs.readFileSync('config/bronze/phidu_pha_qld.json')),sha='a'.repeat(64),checksum='b'.repeat(64);
function prepared(){return {dataset_id:c.dataset_id,contract_sha256:hash(c),source_sha256:sha,batch_id:hash([c,sha]),source_url:c.download_url,native_verified:false,status:'prepared_local',licence:c.licence,macros_executed:false,formulas_executed:false,external_links_followed:false,
 source_sheet_schema:c.sheet_schemas[0].id,sheet_count:c.sheet_schemas[0].sheets.length,row_count:5,context_records:2,
 record_parts:[{name:'records-000000.parquet',rows:5,sha256:checksum,bytes:42}],context_parts:[{name:'context-000000.parquet',rows:2,sha256:checksum,bytes:21}],artifacts:{'records-000000.parquet':checksum,'context-000000.parquet':checksum,'workbook-context.json':checksum}};}
test('all declared physical partitions must reconcile; unsafe/missing parts hold',()=>{
 assert.equal(validatePrepared(prepared(),c).row_count,5);
 for(const change of [m=>m.record_parts[0].rows=4,m=>m.record_parts[0].name='../other.parquet',m=>delete m.artifacts['context-000000.parquet'],m=>m.macros_executed=true,m=>m.licence={title:'Apache-2.0'},m=>m.sheet_count=999,m=>m.record_parts[0].bytes=134217729]){
  const m=structuredClone(prepared());change(m);assert.throws(()=>validatePrepared(m,c));
 }
});
test('source products, capture paths and both PHA variants stay distinct',()=>{
 assert.notEqual(scope('phidu_pha_qld').dataRoot,scope('phidu_lga_qld').dataRoot);assert.throws(()=>scope('phidu_all'));
 const m=prepared(),capture={BatchId:m.batch_id,CaptureSHA256:sha,SourceKey:'original:'+m.batch_id,CapturePath:'/owned/original-'+m.batch_id+'.xlsx.source',SourceLink:c.download_url,CaptureByteCount:100,RecordCount:5,SourceSheetSchema:m.source_sheet_schema,SheetCount:m.sheet_count};
 validateCapture(capture,c,'/owned');
 assert.throws(()=>validateCapture({...capture,CapturePath:'/elsewhere/original.xlsx.source'},c,'/owned'));
 assert.throws(()=>validateCapture({...capture,SourceLink:'https://fictional.invalid/input.xlsx'},c,'/owned'));
 assert.throws(()=>validateCapture({...capture,RecordCount:0},c,'/owned'));
 for(const variant of c.sheet_schemas)validateCapture({...capture,SourceSheetSchema:variant.id,SheetCount:variant.sheets.length},c,'/owned');
});

// SPDX-License-Identifier: Apache-2.0
import test from 'node:test';import assert from 'node:assert/strict';import{nhwdsScope,canonical}from '../tools/bronze/nhwds-scope.mjs';import{sha}from '../tools/bronze/sharepoint-client.mjs';import{deliverNhwdsPrepared}from '../tools/bronze/nhwds-delivery.mjs';
test('NHWDS rejects changed capture or missing admitted original before uploads',async()=>{
 const s=nhwdsScope('nhwds_nursing_summary'),b={datasetId:s.c.dataset_id,objects:{files:{path:'/fictional'}}},m={batch_id:'a'.repeat(64),source_sha256:'b'.repeat(64),cell_count:1};
 const capture={ID:1,ProcessingState:'CapturedAwaitingBronzeWorker',SourceKey:'original:'+m.batch_id,BatchId:m.batch_id,CapturePath:'/fictional/original-'+m.batch_id+'.html.source',CaptureSHA256:m.source_sha256,CaptureFileId:'file-id',CaptureByteCount:10,RecordCount:1,SourceLink:s.c.source_url,SourceSheetSchema:'nhwds_html_cell_page',SheetCount:s.c.tables.length,SourceSheetName:'HTML summary tables',SourceContractSHA256:sha(Buffer.from(canonical(s.c))),WorkbookExecutionPolicy:'opaque_no_execution'};
 let reads=0,writes=0;const native={get:async()=>{reads++;throw Object.assign(Error('404'),{details:{status:404}});},req:async()=>{writes++;throw Error('unexpected write');}};
 await assert.rejects(deliverNhwdsPrepared(native,b,m,{...capture,SourceLink:'https://fictional.invalid'}),/CAPTURE_FIELD_DRIFT/);assert.equal(reads,0);
 await assert.rejects(deliverNhwdsPrepared(native,b,m,capture),/ADMITTED_ORIGINAL/);assert.equal(writes,0);
});

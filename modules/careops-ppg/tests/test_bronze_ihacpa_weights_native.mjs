// SPDX-License-Identifier: Apache-2.0
import test from 'node:test';import assert from 'node:assert/strict';
import{weightDatasets,weightScope,weightRowFields,nativeWeightRows}from '../tools/bronze/ihacpa-weights-scope.mjs';
import{validatePrepared,validateCapture}from '../tools/bronze/ihacpa-weights-worker.mjs';
import{validateRows}from '../tools/bronze/ihacpa-weights-rows.mjs';
import{sha}from '../tools/bronze/sharepoint-client.mjs';
const order=x=>Array.isArray(x)?x.map(order):x&&typeof x==='object'?Object.fromEntries(Object.keys(x).sort().map(k=>[k,order(x[k])])):x,hash=x=>sha(Buffer.from(JSON.stringify(order(x)))),hex='a'.repeat(64);
test('nine separate scopes and full source payload preserve blank distinctions',()=>{
 assert.equal(weightDatasets.length,9);assert.equal(new Set(weightDatasets.map(x=>weightScope(x).dataRoot)).size,9);
 assert.equal(new Set(weightDatasets.flatMap(x=>weightScope(x).titles)).size,27);assert.throws(()=>weightScope('ihacpa_nwau_weights'));
 const c=weightScope(weightDatasets[0]).c,fields=weightRowFields(c),row=Object.fromEntries(fields.map(k=>[k,'Value']));Object.assign(row,{ObservationKey:hex,SourceKey:'b'.repeat(64),BatchId:'c'.repeat(64),SourceRow:8,SourceSheet:c.data_sheet,FinancialYear:c.financial_year,ClassificationText:c.classification});
 const source=Object.entries(c.record_columns).map(([column,field])=>({column,field,text:field==='CodeText'?'001A':field==='DescriptionText'?'Exact source description':' '}));for(const p of source)row[p.field]=p.text;row.SourceRecordJson=JSON.stringify(source);
 const [native]=nativeWeightRows(c,[row]);assert.equal(native.CodeText,'001A');assert.equal(native.SameDayPaymentText,null);assert.equal(native.SourceRecordJson,row.SourceRecordJson);
 assert.equal(validateRows([{ID:4,Notes:'Preserve me',...native}],[native],fields).size,1);
 assert.throws(()=>validateRows([{...native,SourceRecordJson:'changed'}],[native],fields));
 assert.throws(()=>nativeWeightRows(c,[{...row,CodeText:'Different'}]));assert.throws(()=>nativeWeightRows(c,[{...row,SourceSheet:'Sibling'}]));
});
test('native delivery requires every artifact, source scope and original identity',()=>{
 const c=weightScope(weightDatasets[6]).c,m={dataset_id:c.dataset_id,contract_sha256:hash(c),batch_id:hash([c,hex]),source_sha256:hex,source_url:c.download_url,source_sheet:c.data_sheet,financial_year:c.financial_year,classification:c.classification,status:'prepared_local',native_verified:false,licence:c.licence,row_count:17,context_cells:14122,macros_executed:false,formulas_executed:false,external_links_followed:false,artifacts:Object.fromEntries(['records.parquet','context.parquet','workbook-context.json','pending-list.json'].map(n=>[n,hex]))};
 assert.equal(validatePrepared(m,c),m);assert.throws(()=>validatePrepared({...m,row_count:0},c));assert.throws(()=>validatePrepared({...m,source_sheet:'Other'},c));assert.throws(()=>validatePrepared({...m,artifacts:{'records.parquet':hex}},c));
 const folder='/own/library',x={BatchId:m.batch_id,CaptureSHA256:hex,SourceKey:'original:'+m.batch_id,CapturePath:folder+'/original-'+m.batch_id+'.xlsx.source',SourceLink:c.download_url,SourceSheetSchema:'emergency_udg',SheetCount:9,CaptureByteCount:140297,RecordCount:17};
 validateCapture(x,c,folder);assert.throws(()=>validateCapture({...x,SourceSheetSchema:'emergency_aecc'},c,folder));assert.throws(()=>validateCapture({...x,CaptureByteCount:32000001},c,folder));assert.throws(()=>validateCapture(x,c,'/another/library'));
});

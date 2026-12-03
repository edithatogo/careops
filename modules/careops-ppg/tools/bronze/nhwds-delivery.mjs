// SPDX-License-Identifier: Apache-2.0
import{nhwdsScope,canonical}from './nhwds-scope.mjs';import{sha}from './sharepoint-client.mjs';import{nhwdsFiles}from './nhwds-files.mjs';import{stageNhwdsBatch}from './nhwds-stage.mjs';
function fields(c,m,proof){return {SourceKey:'original:'+m.batch_id,BatchId:m.batch_id,CapturePath:proof.original.path,CaptureSHA256:m.source_sha256,CaptureFileId:proof.original.file_id,CaptureByteCount:proof.original.bytes,RecordCount:m.cell_count,SourceLink:c.source_url,SourceSheetSchema:'nhwds_html_cell_page',SheetCount:c.tables.length,SourceSheetName:'HTML summary tables',SourceContractSHA256:sha(Buffer.from(canonical(c))),WorkbookExecutionPolicy:'opaque_no_execution'};}
function validateCapture(capture,expected){for(const[k,v]of Object.entries(expected))if(capture[k]!==v)throw Error('NHWDS_CAPTURE_FIELD_DRIFT_'+k);if(!Number.isSafeInteger(capture.ID)||capture.ID<1)throw Error('NHWDS_CAPTURE_ID_REQUIRED');}
export async function stageNhwdsCapture(native,b,m){
 const s=nhwdsScope(b.datasetId),base="lists(guid'"+b.objects.batches.id+"')/items",key='original:'+m.batch_id;
 if(!/^[a-f0-9]{64}$/.test(m.batch_id))throw Error('NHWDS_EXACT_BATCH_REQUIRED');
 const query=base+'?$filter='+encodeURIComponent("SourceKey eq '"+key+"'"),prior=await native.all(query);if(prior.length>1)throw Error('NHWDS_DUPLICATE_CAPTURE');
 const proof=await stageNhwdsBatch(nhwdsFiles(native,b.objects.files.path),b,m,{allowCreate:prior[0]?.ProcessingState!=='Complete'}),expected=fields(s.c,m,proof);
 if(!prior.length)await native.req('POST',base,{Title:b.datasetId+' source capture',...expected,ObservedAt:proof.source_http.metadata.retrieved_at,ProcessingState:'Acquired'});
 const after=await native.all(query);if(after.length!==1)throw Error('NHWDS_CAPTURE_CREATE_READBACK_REQUIRED');validateCapture(after[0],expected);
 if(!['Acquired','CapturedAwaitingBronzeWorker','Complete'].includes(after[0].ProcessingState))throw Error('NHWDS_CAPTURE_STATE_HOLD');return after[0];
}
export async function deliverNhwdsPrepared(native,b,m,capture,{verifyOnly=false}={}){
 const s=nhwdsScope(b.datasetId),folder=b.objects.files.path;
 if(capture.BatchId!==m.batch_id||capture.ProcessingState!==(verifyOnly?'Complete':'CapturedAwaitingBronzeWorker'))throw Error('NHWDS_DELIVERY_STATE_REQUIRED');
 const staticFields={SourceKey:'original:'+m.batch_id,BatchId:m.batch_id,CapturePath:folder+'/original-'+m.batch_id+'.html.source',CaptureSHA256:m.source_sha256,RecordCount:m.cell_count,SourceLink:s.c.source_url,SourceSheetSchema:'nhwds_html_cell_page',SheetCount:s.c.tables.length,SourceSheetName:'HTML summary tables',SourceContractSHA256:sha(Buffer.from(canonical(s.c))),WorkbookExecutionPolicy:'opaque_no_execution'};
 validateCapture(capture,staticFields);
 const files=nhwdsFiles(native,folder),original=await files.getFile('original-'+m.batch_id+'.html.source');
 if(!original||original.pin.UniqueId!==capture.CaptureFileId||original.bytes.length!==capture.CaptureByteCount||sha(original.bytes)!==capture.CaptureSHA256)throw Error('NHWDS_ADMITTED_ORIGINAL_IDENTITY_DRIFT');
 const proof=await stageNhwdsBatch(files,b,m,{allowCreate:!verifyOnly}),expected=fields(s.c,m,proof);validateCapture(capture,expected);
 const manifest={dataset_id:b.datasetId,batch_id:m.batch_id,status:'complete',native_verified:true,source_sha256:m.source_sha256,source_url:s.c.source_url,contract_sha256:m.contract_sha256,cell_count:m.cell_count,table_count:m.table_count,...proof,licence:s.c.licence,html_executed:false};
 const name=m.batch_id+'/manifest.json',old=await files.getFile(name);
 if(old){if(canonical(JSON.parse(old.bytes))!==canonical(manifest))throw Error('NHWDS_IMMUTABLE_MANIFEST_DRIFT');}
 else{if(verifyOnly)throw Error('NHWDS_COMPLETE_MANIFEST_MISSING');await files.ensureFile(name,Buffer.from(JSON.stringify(manifest,null,2)+'\n'),true);}
 const uri="lists(guid'"+b.objects.batches.id+"')/items("+capture.ID+")",raw=await native.get(uri,{headers:{Accept:'application/json;odata=verbose'}}),before=raw.d??raw;validateCapture(before,expected);
 if(!verifyOnly){if(before.ProcessingState!=='CapturedAwaitingBronzeWorker'||!before.__metadata?.etag)throw Error('NHWDS_ADMITTED_ETAG_REQUIRED');await native.req('POST',uri,{ProcessingState:'Complete',ManifestPath:folder+'/'+name,ParquetPath:folder+'/'+m.batch_id,CompletedAt:new Date().toISOString()},{headers:{'X-HTTP-Method':'MERGE','IF-MATCH':before.__metadata.etag}});}
 const after=await native.get(uri);validateCapture(after,expected);
 if(after.ProcessingState!=='Complete'||after.ManifestPath!==folder+'/'+name||after.ParquetPath!==folder+'/'+m.batch_id||!Number.isFinite(Date.parse(after.CompletedAt)))throw Error('NHWDS_COMPLETE_CHECKPOINT_DRIFT');
 return {dataset_id:b.datasetId,batch_id:m.batch_id,cells:m.cell_count,verified:true,verify_only:verifyOnly};
}

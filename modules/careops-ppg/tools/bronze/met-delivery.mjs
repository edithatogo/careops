// SPDX-License-Identifier: Apache-2.0
import{metScope,canonical}from './met-scope.mjs';import{sha}from './sharepoint-client.mjs';import{metFiles}from './met-files.mjs';import{stageMetBatch}from './met-stage.mjs';
function fields(c,m,proof){return {SourceKey:'original:'+m.batch_id,BatchId:m.batch_id,CapturePath:proof.original.path,CaptureSHA256:m.source_sha256,CaptureFileId:proof.original.file_id,CaptureByteCount:proof.original.bytes,RecordCount:m.cell_count,SourceLink:c.download_url,SourceSheetSchema:'met_cell_package',SheetCount:c.sheets.length,SourceSheetName:c.sheets[0],SourceContractSHA256:sha(Buffer.from(canonical(c))),WorkbookExecutionPolicy:'opaque_no_execution'};}
function validateCapture(capture,expected){for(const[k,v]of Object.entries(expected))if(capture[k]!==v)throw Error('MET_CAPTURE_FIELD_DRIFT_'+k);if(!Number.isSafeInteger(capture.ID)||capture.ID<1)throw Error('MET_CAPTURE_ID_REQUIRED');}
export async function stageMetCapture(native,b,m){
 const s=metScope(b.datasetId),base="lists(guid'"+b.objects.batches.id+"')/items",key='original:'+m.batch_id;
 if(!/^[a-f0-9]{64}$/.test(m.batch_id))throw Error('MET_EXACT_BATCH_REQUIRED');
 const query=base+'?$filter='+encodeURIComponent("SourceKey eq '"+key+"'"),prior=await native.all(query);if(prior.length>1)throw Error('MET_DUPLICATE_CAPTURE');
 const proof=await stageMetBatch(metFiles(native,b.objects.files.path),b,m,{allowCreate:prior[0]?.ProcessingState!=='Complete'}),expected=fields(s.c,m,proof);
 if(!prior.length)await native.req('POST',base,{Title:b.datasetId+' source capture',...expected,ObservedAt:proof.source_http.metadata.retrieved_at,ProcessingState:'Acquired'});
 const after=await native.all(query);if(after.length!==1)throw Error('MET_CAPTURE_CREATE_READBACK_REQUIRED');validateCapture(after[0],expected);
 if(!['Acquired','CapturedAwaitingBronzeWorker','Complete'].includes(after[0].ProcessingState))throw Error('MET_CAPTURE_STATE_HOLD');return after[0];
}
export async function deliverMetPrepared(native,b,m,capture,{verifyOnly=false}={}){
 const s=metScope(b.datasetId),folder=b.objects.files.path;
 if(capture.BatchId!==m.batch_id||capture.ProcessingState!==(verifyOnly?'Complete':'CapturedAwaitingBronzeWorker'))throw Error('MET_DELIVERY_STATE_REQUIRED');
 const staticFields={SourceKey:'original:'+m.batch_id,BatchId:m.batch_id,CapturePath:folder+'/original-'+m.batch_id+'.xlsx.source',CaptureSHA256:m.source_sha256,RecordCount:m.cell_count,SourceLink:s.c.download_url,SourceSheetSchema:'met_cell_package',SheetCount:s.c.sheets.length,SourceSheetName:s.c.sheets[0],SourceContractSHA256:sha(Buffer.from(canonical(s.c))),WorkbookExecutionPolicy:'opaque_no_execution'};
 validateCapture(capture,staticFields);
 const files=metFiles(native,folder),original=await files.getFile('original-'+m.batch_id+'.xlsx.source');
 if(!original||original.pin.UniqueId!==capture.CaptureFileId||original.bytes.length!==capture.CaptureByteCount||sha(original.bytes)!==capture.CaptureSHA256)throw Error('MET_ADMITTED_ORIGINAL_IDENTITY_DRIFT');
 const proof=await stageMetBatch(files,b,m,{allowCreate:!verifyOnly}),expected=fields(s.c,m,proof);validateCapture(capture,expected);
 const manifest={dataset_id:b.datasetId,batch_id:m.batch_id,status:'complete',native_verified:true,source_sha256:m.source_sha256,source_url:m.source_url,contract_sha256:m.contract_sha256,cell_count:m.cell_count,package_parts:m.package_parts,...proof,licence:s.c.licence,attribution:s.c.attribution,workbook_executed:false};
 const name=m.batch_id+'/manifest.json',old=await files.getFile(name);
 if(old){if(canonical(JSON.parse(old.bytes))!==canonical(manifest))throw Error('MET_IMMUTABLE_MANIFEST_DRIFT');}
 else{if(verifyOnly)throw Error('MET_COMPLETE_MANIFEST_MISSING');await files.ensureFile(name,Buffer.from(JSON.stringify(manifest,null,2)+'\n'),true);}
 const uri="lists(guid'"+b.objects.batches.id+"')/items("+capture.ID+")",raw=await native.get(uri,{headers:{Accept:'application/json;odata=verbose'}}),before=raw.d??raw;validateCapture(before,expected);
 if(!verifyOnly){if(before.ProcessingState!=='CapturedAwaitingBronzeWorker'||!before.__metadata?.etag)throw Error('MET_ADMITTED_ETAG_REQUIRED');await native.req('POST',uri,{ProcessingState:'Complete',ManifestPath:folder+'/'+name,ParquetPath:folder+'/'+m.batch_id,CompletedAt:new Date().toISOString()},{headers:{'X-HTTP-Method':'MERGE','IF-MATCH':before.__metadata.etag}});}
 const after=await native.get(uri);validateCapture(after,expected);
 if(after.ProcessingState!=='Complete'||after.ManifestPath!==folder+'/'+name||after.ParquetPath!==folder+'/'+m.batch_id||!Number.isFinite(Date.parse(after.CompletedAt)))throw Error('MET_COMPLETE_CHECKPOINT_DRIFT');
 return {dataset_id:b.datasetId,batch_id:m.batch_id,cells:m.cell_count,verified:true,verify_only:verifyOnly};
}

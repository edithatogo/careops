// SPDX-License-Identifier: Apache-2.0
export async function completeAbsCapture(native,b,capture,manifest){
 const folder=b.objects.files.path,batch=capture.BatchId;
 if(!/^[a-f0-9]{64}$/.test(batch)||!Number.isSafeInteger(capture.ID)||capture.ID<1||manifest.dataset_id!==b.datasetId||manifest.batch_id!==batch||manifest.status!=='complete'||manifest.native_verified!==true||manifest.row_count!==capture.RecordCount||manifest.sharepoint_list?.id!==b.objects.rows.id||manifest.sharepoint_list?.verified_rows!==capture.RecordCount)throw Error('ABS_VERIFIED_MANIFEST_REQUIRED');
 const uri="lists(guid'"+b.objects.batches.id+"')/items("+capture.ID+")",fields=['SourceKey','BatchId','CaptureSHA256','CaptureFileId','CapturePath','CaptureByteCount','RecordCount','SourceLink','SourceContractSHA256','StructureSHA256'];
 if(fields.some(k=>capture[k]===undefined||capture[k]===null))throw Error('ABS_COMPLETE_CAPTURE_FIELDS_REQUIRED');
 const raw=await native.get(uri,{headers:{Accept:'application/json;odata=verbose'}}),before=raw.d??raw;
 for(const key of fields)if(before[key]!==capture[key])throw Error('ABS_CAPTURE_PREIMAGE_DRIFT_'+key);
 if(before.ProcessingState!=='CapturedAwaitingBronzeWorker'||!before.__metadata?.etag)throw Error('ABS_ADMITTED_ETAG_REQUIRED');
 const updates={ProcessingState:'Complete',ManifestPath:folder+'/'+batch+'/manifest.json',ParquetPath:folder+'/'+batch,CompletedAt:new Date().toISOString()};
 await native.req('POST',uri,updates,{headers:{'X-HTTP-Method':'MERGE','IF-MATCH':before.__metadata.etag}});
 const after=await native.get(uri);
 for(const key of fields)if(after[key]!==capture[key])throw Error('ABS_COMPLETE_SOURCE_READBACK_DRIFT');
 for(const [key,value]of Object.entries(updates))if(key!=='CompletedAt'&&after[key]!==value)throw Error('ABS_COMPLETE_CHECKPOINT_READBACK_DRIFT');
 if(!Number.isFinite(Date.parse(after.CompletedAt)))throw Error('ABS_COMPLETE_TIME_READBACK_REQUIRED');return after;
}

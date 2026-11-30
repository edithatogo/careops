// SPDX-License-Identifier: Apache-2.0
import{absFiles}from './abs-files.mjs';import{stageAbsOriginals}from './abs-originals.mjs';import{stageAbsArtifacts}from './abs-artifacts.mjs';
import{deliverAbsBatch}from './abs-list-delivery.mjs';import{absCompletion}from './abs-completion.mjs';import{completeAbsCapture}from './abs-checkpoint.mjs';
import{canonical,absScope}from './abs-native-scope.mjs';
export async function deliverPreparedAbs(native,b,c,m,capture,desired,{pause,verifyOnly=false}={}){
 const scope=absScope(b.datasetId),folder=b.objects.files.path;
 if(canonical(c)!==canonical(scope.c)||b.dataRoot!==scope.dataRoot||b.artifactRoot!==scope.artifactRoot||canonical(b.titles)!==canonical(scope.titles)||desired.length!==m.row_count||desired.some(r=>r.BronzeDatasetId!==b.datasetId||r.BatchId!==m.batch_id||typeof r.SourceRecordJson!=='string'||Object.hasOwn(r,'Notes')||Object.hasOwn(r,'ID'))||capture.BatchId!==m.batch_id||capture.CaptureSHA256!==m.primary_capture.data.http.sha256||capture.StructureSHA256!==m.primary_capture.structure.http.sha256||capture.SourceLink!==c.data_url||capture.SourceKey!=='original:'+m.batch_id)throw Error('EXACT_ABS_PREPARED_DELIVERY_REQUIRED');
 if(capture.ProcessingState!==(verifyOnly?'Complete':'CapturedAwaitingBronzeWorker'))throw Error('ABS_DELIVERY_STATE_REQUIRED');
 const allowCreate=!verifyOnly,files=absFiles(native,folder);
 const originals=await stageAbsOriginals(files,c,m.primary_capture,b.dataRoot,{allowCreate});
 if(originals.originals.data.file_id!==capture.CaptureFileId||originals.originals.data.path!==capture.CapturePath||originals.originals.data.bytes!==capture.CaptureByteCount)throw Error('ABS_CAPTURE_ORIGINAL_IDENTITY_DRIFT');
 const artifacts=await stageAbsArtifacts(files,c,m,b.dataRoot,{allowCreate});
 const list=await deliverAbsBatch(native,b,desired,c.csv_columns,{allowCreate,...(pause?{pause}:{})});
 const manifest=absCompletion(c,m,b,originals,artifacts,{id:b.objects.rows.id,verified:list.verified});
 const name=m.batch_id+'/manifest.json',old=await files.getFile(name);
 if(old){if(canonical(JSON.parse(old.bytes))!==canonical(manifest))throw Error('ABS_IMMUTABLE_MANIFEST_DRIFT');}
 else{if(verifyOnly)throw Error('ABS_COMPLETE_MANIFEST_MISSING');await files.ensureFile(name,Buffer.from(JSON.stringify(manifest,null,2)+'\n'),true);}
 if(!verifyOnly)await completeAbsCapture(native,b,capture,manifest);
 else{
  const after=await native.get("lists(guid'"+b.objects.batches.id+"')/items("+capture.ID+")");
  for(const k of ['SourceKey','BatchId','CaptureSHA256','StructureSHA256','CapturePath','CaptureFileId','CaptureByteCount','RecordCount','SourceLink','SourceContractSHA256'])if(after[k]!==capture[k])throw Error('ABS_COMPLETE_REPLAY_SOURCE_DRIFT');
  if(after.ProcessingState!=='Complete'||after.ManifestPath!==folder+'/'+name||after.ParquetPath!==folder+'/'+m.batch_id)throw Error('ABS_COMPLETE_REPLAY_CHECKPOINT_DRIFT');
 }
 return {dataset_id:b.datasetId,batch_id:m.batch_id,verified_rows:list.verified,created_rows:list.created,verify_only:verifyOnly};
}

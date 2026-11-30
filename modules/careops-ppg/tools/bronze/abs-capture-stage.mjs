// SPDX-License-Identifier: Apache-2.0
import{absFiles}from './abs-files.mjs';import{stageAbsOriginals}from './abs-originals.mjs';import{sha}from './sharepoint-client.mjs';import{canonical,absScope}from './abs-native-scope.mjs';
export async function stageAbsCapture(native,b,c,m){
 const s=absScope(b.datasetId);
 if(canonical(c)!==canonical(s.c)||b.dataRoot!==s.dataRoot||m.dataset_id!==c.dataset_id||m.contract_sha256!==sha(Buffer.from(canonical(c)))||!/^[a-f0-9]{64}$/.test(m.batch_id)||m.status!=='prepared_local'||!Number.isSafeInteger(m.row_count)||m.row_count<1)throw Error('EXACT_ABS_CAPTURE_SOURCE_REQUIRED');
 const base="lists(guid'"+b.objects.batches.id+"')/items",key='original:'+m.batch_id,query=base+'?$filter='+encodeURIComponent("SourceKey eq '"+key+"'");
 const prior=await native.all(query);if(prior.length>1)throw Error('ABS_DUPLICATE_CAPTURE');
 const originals=await stageAbsOriginals(absFiles(native,b.objects.files.path),c,m.primary_capture,b.dataRoot,{allowCreate:prior[0]?.ProcessingState!=='Complete'}),data=originals.originals.data;
 const fields={SourceKey:key,BatchId:m.batch_id,CapturePath:data.path,CaptureSHA256:data.sha256,CaptureFileId:data.file_id,CaptureByteCount:data.bytes,RecordCount:m.row_count,SourceLink:c.data_url,SourceContractSHA256:m.contract_sha256,StructureSHA256:originals.originals.structure.sha256};
 if(!prior.length)await native.req('POST',base,{Title:c.dataset_id+' source capture',...fields,ObservedAt:m.primary_capture.data.http.received_at,ProcessingState:'Acquired'});
 const after=await native.all(query);if(after.length!==1)throw Error('ABS_CAPTURE_CREATE_READBACK_REQUIRED');
 for(const[k,v]of Object.entries(fields))if(after[0][k]!==v)throw Error('ABS_CAPTURE_FIELD_DRIFT_'+k);
 if(!['Acquired','CapturedAwaitingBronzeWorker','Complete'].includes(after[0].ProcessingState))throw Error('ABS_CAPTURE_STATE_HOLD');return after[0];
}

// SPDX-License-Identifier: Apache-2.0
export function planAbsIntake(dataset,manifests,controls,{verifyAll=false}={}){
 const known=new Map(),seen=new Set();
 for(const m of manifests){if(m.dataset_id!==dataset||m.status!=='prepared_local'||known.has(m.batch_id)||!/^[a-f0-9]{64}$/.test(m.batch_id)||!Number.isSafeInteger(m.row_count)||m.row_count<1)throw Error('ABS_INDEPENDENT_PREPARED_HISTORY_REQUIRED');known.set(m.batch_id,m);}
 if(!known.size)throw Error('ABS_PREPARED_HISTORY_REQUIRED');
 const byBatch=new Map();
 for(const c of controls){const m=known.get(c.BatchId);if(!m||seen.has(c.BatchId)||c.SourceKey!=='original:'+c.BatchId||c.RecordCount!==m.row_count||!Number.isSafeInteger(c.ID)||c.ID<1)throw Error('ABS_CONTROL_HISTORY_DRIFT');seen.add(c.BatchId);byBatch.set(c.BatchId,c);}
 return [...known.values()].map(m=>{
  const c=byBatch.get(m.batch_id);let action='stage';
  if(c){if(c.ProcessingState==='Acquired')action='wait-admission';else if(c.ProcessingState==='CapturedAwaitingBronzeWorker')action='deliver';else if(c.ProcessingState==='Complete')action=verifyAll?'verify':'retain-complete';else throw Error('ABS_CONTROL_STATE_HOLD');}
  return {dataset_id:dataset,batch_id:m.batch_id,action,capture_id:c?.ID??null,row_count:m.row_count};
 });
}

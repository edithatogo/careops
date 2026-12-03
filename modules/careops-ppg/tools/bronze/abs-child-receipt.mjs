// SPDX-License-Identifier: Apache-2.0
export function currentAbsChildReceipt(entries,dataset,batch,startedAt){
 if(!Number.isSafeInteger(startedAt)||startedAt<0)throw Error('ABS_CHILD_ATTEMPT_TIME_REQUIRED');
 const matches=entries.filter(e=>Number.isSafeInteger(e.writtenAt)&&e.writtenAt>=startedAt&&e.receipt.dataset_id===dataset&&e.receipt.batch_id===batch);
 if(matches.length>1)throw Error('ABS_CHILD_RECEIPT_AMBIGUOUS');
 return matches[0]?.receipt??null;
}

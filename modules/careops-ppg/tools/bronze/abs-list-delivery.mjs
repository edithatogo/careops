// SPDX-License-Identifier: Apache-2.0
import {setTimeout as delay} from 'node:timers/promises';
import{readAbsBatch}from './abs-list-read.mjs';
import{absBatchWriter}from './abs-list-write.mjs';
import{deliverAbsRows}from './abs-list-reconcile.mjs';
export async function deliverAbsBatch(native,b,desired,columns,{allowCreate=true,pause}={}){
 if(!Array.isArray(desired)||!desired.length||desired.some(r=>r.BronzeDatasetId!==b.datasetId))throw Error('EXACT_ABS_DELIVERY_DATASET_REQUIRED');
 const pauseMs=b.listWritePauseMs??15000;
 if(!Number.isSafeInteger(pauseMs)||pauseMs<15000||pauseMs>300000)throw Error('ABS_LIST_WRITE_PAUSE_OUT_OF_RANGE');
 const batch=desired[0].BatchId,writer=absBatchWriter(native,b);
 return deliverAbsRows({desired,allowCreate,pause:pause??(()=>delay(pauseMs)),writeChunk:writer,readRows:()=>readAbsBatch(native,b,batch,columns)});
}

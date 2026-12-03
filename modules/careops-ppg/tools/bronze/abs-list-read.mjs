// SPDX-License-Identifier: Apache-2.0
// Bounded reads only; no changes to the shared transport page cap.
import {readMaximumListId} from './sharepoint-client.mjs';

export async function readAbsBatch(native,b,batch,columns){
 const hex=x=>typeof x==='string'&&/^[a-f0-9]{64}$/.test(x);
 if(!hex(batch)||!/^abs_(?:erp_sa2|lfs_monthly|census2021_age_sa2|census2021_occupation_sa2)$/.test(b.datasetId)||!Array.isArray(columns)||!columns.length||columns.some(k=>!/^[_A-Za-z][_A-Za-z0-9]*$/.test(k)))throw Error('EXACT_ABS_READ_SCOPE_REQUIRED');
 const base="lists(guid'"+b.objects.rows.id+"')/items",selected=[...new Set(['ID','Notes','BronzeDatasetId','BatchId','SourceKey','ObservationKey','SourceRecordJson',...columns])];
 const maximum=()=>readMaximumListId(native,base,'ABS_MAXIMUM_ID_DRIFT');
 const last=await maximum(),seen=new Set(),observations=new Set(),sourceRows=new Set(),found=[];
 for(let first=1;first<=last;first+=4000){
  const end=first+4000,filter=encodeURIComponent('ID ge '+first+' and ID lt '+end);
  const rows=await native.all(base+'?$filter='+filter+'&$orderby=ID asc&$top=500&$select='+selected.join(','));
  if(rows.length>4000)throw Error('ABS_ID_WINDOW_OVERFLOW');
  for(const r of rows){
   if(!Number.isSafeInteger(r.ID)||r.ID<first||r.ID>=end||seen.has(r.ID)||r.BronzeDatasetId!==b.datasetId||!hex(r.BatchId)||!hex(r.SourceKey)||!hex(r.ObservationKey))throw Error('ABS_NATIVE_ROW_SCOPE_DRIFT');
   const identity=r.BatchId+':'+r.SourceKey;
   if(observations.has(r.ObservationKey)||sourceRows.has(identity))throw Error('ABS_DUPLICATE_OBSERVATION_IDENTITY');
   observations.add(r.ObservationKey);sourceRows.add(identity);seen.add(r.ID);if(r.BatchId===batch)found.push(r);
  }
 }
 if(await maximum()!==last)throw Error('ABS_LIST_CHANGED_DURING_READ');return found;
}

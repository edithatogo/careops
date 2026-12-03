// SPDX-License-Identifier: Apache-2.0
// MYH0010 consumer view advances only to an already reconciled Complete batch.
import {quote} from './sharepoint-client.mjs';
export function completeBatchQuery(batch){
 if(!/^[a-f0-9]{64}$/.test(batch))throw Error('INVALID_COMPLETE_BATCH_ID');
 return `<Where><Eq><FieldRef Name="BatchId"/><Value Type="Text">${batch}</Value></Eq></Where><OrderBy><FieldRef Name="ID" Ascending="TRUE"/></OrderBy>`;
}
export const normalizedQuery=value=>String(value??'').replace(/\s+\/>/g,'/>').replace(/>\s+</g,'><').trim();
export async function publishCompleteView(c,b){
 const base="lists(guid'"+b.objects.rows.id+"')",control="lists(guid'"+b.objects.batches.id+"')";
 const completed=await c.all(control+'/items?$filter='+encodeURIComponent("ProcessingState eq 'Complete'")+'&$orderby=CompletedAt desc,ID desc&$select=ID,BatchId,RecordCount,ManifestPath,CompletedAt');
 if(!completed.length)return {published:false,reason:'NO_COMPLETE_BATCH'};
 const latest=completed[0];
 if(!Number.isSafeInteger(latest.RecordCount)||latest.RecordCount<1||!latest.ManifestPath?.startsWith(b.objects.files.path+'/'))throw Error('COMPLETE_BATCH_PREIMAGE_INVALID');
 const bytes=await c.get("GetFileByServerRelativePath(decodedurl='"+quote(latest.ManifestPath)+"')/$value",{binary:true});
 const manifest=JSON.parse(bytes);
 const list=manifest.destinations?.sharepoint_list??manifest.sharepoint_list;
 if(manifest.dataset_id!==b.datasetId||manifest.batch_id!==latest.BatchId||manifest.row_count!==latest.RecordCount||manifest.status!=='complete'||manifest.native_verified!==true||list?.id!==b.objects.rows.id||list.verified_rows!==latest.RecordCount)throw Error('COMPLETE_MANIFEST_REQUIRED');
 const title='Current complete batch',query=completeBatchQuery(latest.BatchId);
 let views=await c.all(base+'/views?$select=Id,Title,ViewQuery,DefaultView,Paged,RowLimit,ServerRelativeUrl');
 let match=views.filter(v=>v.Title===title);if(match.length>1)throw Error('COMPLETE_VIEW_IDENTITY_DRIFT');
 let writes=0;
 if(!match.length){
  await c.req('POST',base+'/views/add',{parameters:{Title:title,ViewFields:{results:['jsa_osl_6digit_anzsco2022','jsa_osl_6digit_osca2024'].includes(b.datasetId)?['OccupationCode','OccupationTitle','NationalRating','ConfidenceLabelJson','SkillLevelText','MajorGroupText','BatchId','Notes']:b.datasetId==='jsa_osl_unit_group'?['GroupCode','GroupTitle','NationalRating','ShortageDriverJson','SkillLevelText','MajorGroupText','BatchId','Notes']:['qld_hospital_facilities','qld_hospital_metrics','qld_hospital_busyness'].includes(b.datasetId)?['SourceId','FacilityCodeJson','BatchId','Notes','SourceRecordJson']:['ReportingUnitCode','ReportedMeasureCode','PublisherDataSetId','ValueJson','SuppressionsJson','BatchId','Notes']},Query:query,PersonalView:false,SetAsDefaultView:true,Paged:true,RowLimit:100}},{headers:{'Content-Type':'application/json;odata=verbose'}});writes++;
 }else if(normalizedQuery(match[0].ViewQuery)!==normalizedQuery(query)||!match[0].DefaultView||!match[0].Paged||match[0].RowLimit!==100){
  await c.req('POST',base+"/views(guid'"+match[0].Id+"')",{ViewQuery:query,DefaultView:true,Paged:true,RowLimit:100},{headers:{'X-HTTP-Method':'MERGE','IF-MATCH':'*'}});writes++;
 }
 views=await c.all(base+'/views?$select=Id,Title,ViewQuery,DefaultView,Paged,RowLimit,ServerRelativeUrl');match=views.filter(v=>v.Title===title);
 if(match.length!==1||normalizedQuery(match[0].ViewQuery)!==normalizedQuery(query)||!match[0].DefaultView||!match[0].Paged||match[0].RowLimit!==100)throw Error('COMPLETE_VIEW_READBACK');
 return {published:true,batchId:latest.BatchId,rows:latest.RecordCount,viewId:match[0].Id,url:new URL(c.c.siteUrl).origin+match[0].ServerRelativeUrl,writes};
}

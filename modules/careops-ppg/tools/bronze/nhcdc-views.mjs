// SPDX-License-Identifier: Apache-2.0
// Control views expose completion state, never an analytical cross-file union.
import {normalizedQuery} from './complete-view.mjs';
export async function ensureNhcdcViews(c,b){
 const base="lists(guid'"+b.objects.batches.id+"')",out=[];
 for(const spec of [
  {title:'Complete source captures',query:'<Where><Eq><FieldRef Name="ProcessingState"/><Value Type="Text">Complete</Value></Eq></Where><OrderBy><FieldRef Name="ID" Ascending="FALSE"/></OrderBy>',fields:['Title','SourceSheetName','PublicationEdition','ProcessingState','RecordCount','ObservedAt','CompletedAt','CapturePath','ParquetPath','ManifestPath'],isDefault:true},
  {title:'All intake states',query:'<OrderBy><FieldRef Name="ID" Ascending="FALSE"/></OrderBy>',fields:['Title','SourceSheetName','PublicationEdition','ProcessingState','RecordCount','ObservedAt','ErrorDetail'],isDefault:false}
 ]){
  let views=await c.all(base+'/views?$select=Id,Title,ViewQuery,DefaultView,Paged,RowLimit,ServerRelativeUrl');
  let matches=views.filter(v=>v.Title===spec.title);if(matches.length>1)throw Error('CONTROL_VIEW_IDENTITY_DRIFT');
  let writes=0;
  if(!matches.length){
   await c.req('POST',base+'/views/add',{parameters:{Title:spec.title,ViewFields:{results:spec.fields},Query:spec.query,PersonalView:false,SetAsDefaultView:spec.isDefault,Paged:true,RowLimit:100}},{headers:{'Content-Type':'application/json;odata=verbose'}});writes++;
   views=await c.all(base+'/views?$select=Id,Title,ViewQuery,DefaultView,Paged,RowLimit,ServerRelativeUrl');matches=views.filter(v=>v.Title===spec.title);
  }
  if(matches.length!==1||normalizedQuery(matches[0].ViewQuery)!==normalizedQuery(spec.query)||matches[0].DefaultView!==spec.isDefault||!matches[0].Paged||matches[0].RowLimit!==100)throw Error('CONTROL_VIEW_READBACK_DRIFT');
  const fields=await c.get(base+"/views(guid'"+matches[0].Id+"')/ViewFields");
  if(JSON.stringify(fields.Items)!==JSON.stringify(spec.fields))throw Error('CONTROL_VIEW_FIELDS_DRIFT');
  out.push({title:spec.title,url:new URL(c.c.siteUrl).origin+matches[0].ServerRelativeUrl,writes});
 }
 return out;
}

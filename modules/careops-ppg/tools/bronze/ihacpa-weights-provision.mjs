// SPDX-License-Identifier: Apache-2.0
import fs from 'node:fs';
import {connect,quote,sha} from './sharepoint-client.mjs';
import {weightScope,weightRowSchema,weightControlFields} from './ihacpa-weights-scope.mjs';
export async function provision(dataset){
 const file=process.argv[2];if(!file)throw Error('PRIVATE_BINDING_REQUIRED');
 const b=JSON.parse(fs.readFileSync(file)),s=weightScope(dataset);
 if(b.datasetId!==dataset||b.contractSHA256!==sha(fs.readFileSync(s.contractFile))||JSON.stringify(b.titles)!==JSON.stringify(s.titles))throw Error('EXACT_SOURCE_AND_STORE_PINS_REQUIRED');
 const c=await connect(b);
 for(const[key,title,template,schema]of[['rows',s.titles[0],100,weightRowSchema(s.c)],['batches',s.titles[1],100,weightControlFields],['files',s.titles[2],101,{}]]){
  const query='lists?$select=Id,Title,BaseTemplate,EnableVersioning,RootFolder/ServerRelativeUrl&$expand=RootFolder&$filter='+encodeURIComponent("Title eq '"+quote(title)+"'");
  let found=await c.all(query);
  if(found.length&&!b.objects[key])throw Error('UNOWNED_STORE_ALREADY_EXISTS');
  if(!found.length){await c.req('POST','lists',{Title:title,BaseTemplate:template,EnableVersioning:true,EnableAttachments:false},{schemaTitle:title});found=await c.all(query);}
  if(found.length!==1||found[0].BaseTemplate!==template||!found[0].EnableVersioning)throw Error('STORE_READBACK_DRIFT');
  const item=found[0],object={id:item.Id,title,path:item.RootFolder.ServerRelativeUrl};
  if(b.objects[key]&&JSON.stringify(b.objects[key])!==JSON.stringify(object))throw Error('OWNERSHIP_DRIFT');
  b.objects[key]=object;fs.writeFileSync(file,JSON.stringify(b,null,2));await c.effects(object.id);
  const base="lists(guid'"+object.id+"')",read=()=>c.all(base+'/fields?$select=InternalName,TypeAsString,Indexed,EnforceUniqueValues');let current=await read();
  for(const[name,type]of Object.entries(schema)){
   const unique=name===(key==='rows'?'ObservationKey':'SourceKey'),indexed=unique||['ProcessingState','BatchId','CodeText'].includes(name),old=current.find(f=>f.InternalName===name);
   if(!old)await c.req('POST',base+'/fields/CreateFieldAsXml',{parameters:{SchemaXml:`<Field Type="${type}" Name="${name}" StaticName="${name}" DisplayName="${name}" ${type==='Note'?'RichText="FALSE" AppendOnly="FALSE"':''} Indexed="${indexed?'TRUE':'FALSE'}" EnforceUniqueValues="${unique?'TRUE':'FALSE'}" />`,Options:8}});
   else if(old.TypeAsString!==type||indexed&&!old.Indexed||unique&&!old.EnforceUniqueValues)throw Error('SOURCE_FIELD_SCHEMA_DRIFT');
  }
  current=await read();for(const[name,type]of Object.entries(schema)){const unique=name===(key==='rows'?'ObservationKey':'SourceKey'),indexed=unique||['ProcessingState','BatchId','CodeText'].includes(name);if(!current.some(f=>f.InternalName===name&&f.TypeAsString===type&&(!indexed||f.Indexed)&&(!unique||f.EnforceUniqueValues)))throw Error('SOURCE_FIELD_READBACK_DRIFT');}
  if(key==='rows'){
   const views=await c.all(base+'/views?$select=Id,Title,DefaultView,Paged,RowLimit'),title='Raw source rows (includes pending batches)',matches=views.filter(v=>v.Title===title);
   if(matches.length>1)throw Error('RAW_VIEW_IDENTITY_DRIFT');
   if(!matches.length)await c.req('POST',base+'/views/add',{parameters:{Title:title,ViewFields:{results:[...Object.values(s.c.record_columns),'BatchId','SourceRecordJson','Notes']},Query:'<OrderBy><FieldRef Name="ID" Ascending="TRUE"/></OrderBy>',PersonalView:false,SetAsDefaultView:!views.some(v=>v.Title==='Current complete batch'),Paged:true,RowLimit:100}},{headers:{'Content-Type':'application/json;odata=verbose'}});
   const readback=await c.all(base+'/views?$select=Id,Title,DefaultView,Paged,RowLimit');if(!readback.some(v=>v.Title===title&&v.Paged&&v.RowLimit===100))throw Error('RAW_PENDING_VIEW_READBACK');
  }
  console.log(JSON.stringify({dataset,object:key,fields:Object.keys(schema).length,effects:'qualified'}));
 }
 fs.writeFileSync(file+'.provisioned',JSON.stringify({at:new Date().toISOString(),objects:b.objects}),{flag:'wx',mode:0o600});
}

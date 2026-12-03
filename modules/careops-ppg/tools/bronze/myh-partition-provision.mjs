// SPDX-License-Identifier: Apache-2.0
import fs from 'node:fs';
import {connect,quote,sha} from './sharepoint-client.mjs';
import {partitionScope,controlFields,sourceFields,canonical} from './myh-partition-scope.mjs';
export async function provision(dataset){
 const file=process.argv[2];if(!file)throw Error('PRIVATE_BINDING_REQUIRED');
 const b=JSON.parse(fs.readFileSync(file)),s=partitionScope(dataset);
 if(b.datasetId!==dataset||b.dataRoot!==s.dataRoot||b.artifactRoot!==s.artifactRoot||b.contractSHA256!==sha(fs.readFileSync(s.contractFile))||canonical(b.titles)!==canonical(s.titles)||!b.objects||Object.keys(b.objects).some(k=>!['rows','batches','files'].includes(k)))throw Error('EXACT_SOURCE_AND_STORE_PINS_REQUIRED');
 const c=await connect(b);
 for(const[key,title,template,schema]of[['rows',s.titles[0],100,sourceFields],['batches',s.titles[1],100,controlFields],['files',s.titles[2],101,{}]]){
  const query='lists?$select=Id,Title,BaseTemplate,EnableVersioning,RootFolder/ServerRelativeUrl&$expand=RootFolder&$filter='+encodeURIComponent("Title eq '"+quote(title)+"'");
  let found=await c.all(query);
  if(found.length&&!b.objects[key])throw Error('UNOWNED_STORE_ALREADY_EXISTS');
  if(!found.length){await c.req('POST','lists',{Title:title,BaseTemplate:template,EnableVersioning:true,EnableAttachments:false},{schemaTitle:title});found=await c.all(query);}
  if(found.length!==1||found[0].BaseTemplate!==template||!found[0].EnableVersioning)throw Error('STORE_READBACK_DRIFT');
  const item=found[0],object={id:item.Id,title,path:item.RootFolder.ServerRelativeUrl};
  if(b.objects[key]&&canonical(b.objects[key])!==canonical(object))throw Error('OWNERSHIP_DRIFT');
  b.objects[key]=object;fs.writeFileSync(file,JSON.stringify(b,null,2),{mode:0o600});await c.effects(object.id);
  const base="lists(guid'"+object.id+"')",read=()=>c.all(base+'/fields?$select=InternalName,TypeAsString,Indexed,EnforceUniqueValues');let current=await read();
  for(const[name,type]of Object.entries(schema)){
   const unique=name===(key==='rows'?'ObservationKey':'SourceKey'),indexed=unique||['ProcessingState','BatchId','SourceKey'].includes(name),old=current.find(f=>f.InternalName===name);
   if(!old)await c.req('POST',base+'/fields/CreateFieldAsXml',{parameters:{SchemaXml:`<Field Type="${type}" Name="${name}" StaticName="${name}" DisplayName="${name}" ${type==='Note'?'RichText="FALSE" AppendOnly="FALSE"':''} Indexed="${indexed?'TRUE':'FALSE'}" EnforceUniqueValues="${unique?'TRUE':'FALSE'}" />`,Options:8}});
   else if(old.TypeAsString!==type||indexed&&!old.Indexed||Boolean(old.EnforceUniqueValues)!==unique)throw Error('SOURCE_FIELD_SCHEMA_DRIFT');
  }
  current=await read();for(const[name,type]of Object.entries(schema)){const unique=name===(key==='rows'?'ObservationKey':'SourceKey'),indexed=unique||['ProcessingState','BatchId','SourceKey'].includes(name);if(!current.some(f=>f.InternalName===name&&f.TypeAsString===type&&(!indexed||f.Indexed)&&(Boolean(f.EnforceUniqueValues)===unique)))throw Error('SOURCE_FIELD_READBACK_DRIFT');}
  console.log(JSON.stringify({dataset,object:key,fields:Object.keys(schema).length,effects:'qualified'}));
 }
 fs.writeFileSync(file+'.provisioned',JSON.stringify({at:new Date().toISOString(),objects:b.objects}),{flag:'wx',mode:0o600});
}

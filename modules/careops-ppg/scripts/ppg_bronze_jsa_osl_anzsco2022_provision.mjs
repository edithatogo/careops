// SPDX-License-Identifier: Apache-2.0
import fs from 'node:fs';import{connect,quote}from '../tools/bronze/sharepoint-client.mjs';
const file=process.argv[2];if(!file)throw Error('PRIVATE_BINDING_REQUIRED');
const b=JSON.parse(fs.readFileSync(file));if(b.datasetId!=='jsa_osl_6digit_anzsco2022'||JSON.stringify(b.titles)!==JSON.stringify(['Bronze JSA OSL ANZSCO2022','Bronze JSA OSL ANZSCO2022 Batches','Bronze JSA OSL ANZSCO2022 Files']))throw Error('EXACT_TNV Data1_STORES_REQUIRED');
const c=await connect(b),fields={SourceKey:'Text',ObservedAt:'DateTime',CapturePath:'Text',CaptureSHA256:'Text',CaptureFileId:'Text',CaptureByteCount:'Number',RecordCount:'Number',SourceLink:'Text',ProcessingState:'Text',BatchId:'Text',ManifestPath:'Text',ParquetPath:'Text',CompletedAt:'DateTime',ErrorDetail:'Note'};
const rowFields={ObservationKey:'Text',SourceKey:'Text',BatchId:'Text',RatingYear:'Number',Classification:'Text',OccupationCode:'Text',OccupationTitle:'Text',NationalRating:'Text',ConfidenceLabelJson:'Note',SkillLevelText:'Text',MajorGroupText:'Text',SourceRecordJson:'Note',Notes:'Note'};
for(const[key,title,template,schema]of[['rows',b.titles[0],100,rowFields],['batches',b.titles[1],100,fields],['files',b.titles[2],101,{}]]){
 let found=await c.all('lists?$select=Id,Title,BaseTemplate,EnableVersioning,RootFolder/ServerRelativeUrl&$expand=RootFolder&$filter='+encodeURIComponent("Title eq '"+quote(title)+"'"));
 if(!found.length){await c.req('POST','lists',{Title:title,BaseTemplate:template,EnableVersioning:true,EnableAttachments:false},{schemaTitle:title});found=await c.all('lists?$select=Id,Title,BaseTemplate,EnableVersioning,RootFolder/ServerRelativeUrl&$expand=RootFolder&$filter='+encodeURIComponent("Title eq '"+quote(title)+"'"));}
 if(found.length!==1||found[0].BaseTemplate!==template||!found[0].EnableVersioning)throw Error('STORE_DRIFT');
 const item=found[0],object={id:item.Id,title,path:item.RootFolder.ServerRelativeUrl};
 if(b.objects[key]&&b.objects[key].id!==object.id)throw Error('OWNERSHIP_DRIFT');b.objects[key]=object;fs.writeFileSync(file,JSON.stringify(b,null,2));await c.effects(object.id);
 const base="lists(guid'"+object.id+"')";let current=await c.all(base+'/fields?$select=InternalName,TypeAsString,Indexed,EnforceUniqueValues');
 for(const[name,type]of Object.entries(schema)){
  const unique=key==='rows'?name==='ObservationKey':name==='SourceKey',indexed=unique||['ProcessingState','BatchId','OccupationCode'].includes(name),existing=current.find(f=>f.InternalName===name);
  if(!existing)await c.req('POST',base+'/fields/CreateFieldAsXml',{parameters:{SchemaXml:`<Field Type="${type}" Name="${name}" StaticName="${name}" DisplayName="${name}" ${type==='Note'?'RichText="FALSE" AppendOnly="FALSE"':''} Indexed="${indexed?'TRUE':'FALSE'}" EnforceUniqueValues="${unique?'TRUE':'FALSE'}" />`,Options:8}});
  else if(existing.TypeAsString!==type||indexed&&!existing.Indexed||unique&&!existing.EnforceUniqueValues)throw Error('FIELD_DRIFT');
 }
 current=await c.all(base+'/fields?$select=InternalName,TypeAsString,Indexed,EnforceUniqueValues');for(const[name,type]of Object.entries(schema)){const unique=key==='rows'?name==='ObservationKey':name==='SourceKey',indexed=unique||['ProcessingState','BatchId','OccupationCode'].includes(name);if(!current.some(f=>f.InternalName===name&&f.TypeAsString===type&&(!indexed||f.Indexed)&&(!unique||f.EnforceUniqueValues)))throw Error('FIELD_READBACK');}
 console.log(JSON.stringify({object:key,fields:Object.keys(schema).length,effects:'qualified'}));
}
fs.writeFileSync(file+'.provisioned',JSON.stringify({at:new Date().toISOString(),objects:b.objects}),{flag:'wx',mode:0o600});

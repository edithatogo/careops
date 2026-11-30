// SPDX-License-Identifier: Apache-2.0
import fs from 'node:fs';
import {connect,quote} from '../tools/bronze/sharepoint-client.mjs';
const filename=process.argv[2];if(!filename)throw Error('Private binding required');
const b=JSON.parse(fs.readFileSync(filename));
if(b.datasetId!=='qld_hospital_facilities'||JSON.stringify(b.titles)!==JSON.stringify(['Bronze QLD Hospital Facilities','Bronze QLD Facilities Batches','Bronze QLD Facilities Files']))throw Error('EXACT_FACILITIES_BINDING_REQUIRED');
const c=await connect(b);
const observation={SourceKey:'Text',DatasetId:'Text',SourceId:'Number',FacilityCodeJson:'Text',SourceRecordJson:'Note',BatchId:'Text',ObservationKey:'Text',Notes:'Note'};
const captures={SourceKey:'Text',ObservedAt:'DateTime',CapturePath:'Text',RecordCount:'Number',SourceLink:'Text',ProcessingState:'Text',BatchId:'Text',ParquetPath:'Text',ManifestPath:'Text',CaptureSHA256:'Text',CompletedAt:'DateTime',ErrorDetail:'Note'};
for(const [key,title,template,fields] of [['rows',b.titles[0],100,observation],['batches',b.titles[1],100,captures],['files',b.titles[2],101,{}]]){
 let found=await c.all('lists?$select=Id,Title,BaseTemplate,EnableVersioning,RootFolder/ServerRelativeUrl&$expand=RootFolder&$filter='+encodeURIComponent("Title eq '"+quote(title)+"'"));
 if(found.length&&!b.objects[key])throw Error('EXISTING_OBJECT_OWNERSHIP_UNQUALIFIED');
 if(!found.length){
  await c.req('POST','lists',{Title:title,BaseTemplate:template,EnableVersioning:true,EnableAttachments:false},{schemaTitle:title});
  found=await c.all('lists?$select=Id,Title,BaseTemplate,EnableVersioning,RootFolder/ServerRelativeUrl&$expand=RootFolder&$filter='+encodeURIComponent("Title eq '"+quote(title)+"'"));
 }
 if(found.length!==1||found[0].BaseTemplate!==template||!found[0].EnableVersioning)throw Error('OBJECT_DRIFT');
 const obj={id:found[0].Id,title,path:found[0].RootFolder.ServerRelativeUrl};
 if(b.objects[key]&&b.objects[key].id!==obj.id)throw Error('OWNERSHIP_DRIFT');
 b.objects[key]=obj;fs.writeFileSync(filename,JSON.stringify(b,null,2));
 const base="lists(guid'"+obj.id+"')";await c.effects(obj.id);
 let existing=await c.all(base+'/fields?$select=InternalName,TypeAsString,Indexed,EnforceUniqueValues');
 for(const [name,type] of Object.entries(fields)){
  const unique=name==='ObservationKey'||key==='batches'&&name==='SourceKey';
  const indexed=unique||['BatchId','DatasetId','ProcessingState','ReportingUnitCode','ReportedMeasureCode'].includes(name);
  const current=existing.find(f=>f.InternalName===name);
  if(!current){const xml=`<Field Type="${type}" Name="${name}" StaticName="${name}" DisplayName="${name}" ${type==='Note'?'NumLines="6" RichText="FALSE" AppendOnly="FALSE"':''} Indexed="${indexed?'TRUE':'FALSE'}" EnforceUniqueValues="${unique?'TRUE':'FALSE'}" />`;
   await c.req('POST',base+'/fields/CreateFieldAsXml',{parameters:{SchemaXml:xml,Options:8}});
  }else if(current.TypeAsString!==type||indexed&&!current.Indexed||unique&&!current.EnforceUniqueValues)throw Error('FIELD_DRIFT_'+name);
 }
 existing=await c.all(base+'/fields?$select=InternalName,TypeAsString,Indexed,EnforceUniqueValues');
 for(const [name,type]of Object.entries(fields))if(!existing.some(f=>f.InternalName===name&&f.TypeAsString===type))throw Error('FIELD_READBACK');
 console.log(JSON.stringify({object:key,fields:Object.keys(fields).length,effects:'none'}));
}
fs.writeFileSync(filename+'.provisioned-'+Date.now(),JSON.stringify({at:new Date().toISOString(),objects:b.objects}),{flag:'wx',mode:0o600});

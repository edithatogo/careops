// SPDX-License-Identifier: Apache-2.0
// Add only MYH0010's physical stores to the existing dataset directory.
import fs from 'node:fs';
import {connect} from '../tools/bronze/sharepoint-client.mjs';
const filename=process.argv[2];if(!filename)throw Error('PRIVATE_DIRECTORY_BINDING_REQUIRED');
const b=JSON.parse(fs.readFileSync(filename));
if(b.datasetId!=='aihw_myh0010'||!b.objects?.directory||!['rows','batches','files'].every(k=>b.stores?.[k]?.id&&b.stores[k].path))throw Error('EXACT_DIRECTORY_AND_MYH0010_STORES_REQUIRED');
if(b.objects.directory.title!=='PPG Dataset Catalogue')throw Error('EXISTING_DATASET_CATALOGUE_REQUIRED');
if(Object.keys(b.objects).join(',')!=='directory')throw Error('DIRECTORY_ONLY_MUTATION_SCOPE_REQUIRED');
const c=await connect(b),base="lists(guid'"+b.objects.directory.id+"')",origin=new URL(c.c.siteUrl).origin;
const target=await c.get(base+'?$select=Id,Title,EnableVersioning');
if(target.Id.toLowerCase()!==b.objects.directory.id.toLowerCase()||target.Title!=='PPG Dataset Catalogue'||!target.EnableVersioning)throw Error('EXACT_DIRECTORY_PREIMAGE_REQUIRED');
const effects=await c.effects(b.objects.directory.id);
const view=await c.all("lists(guid'"+b.stores.rows.id+"')/views?$select=Title,DefaultView,ServerRelativeUrl&$filter="+encodeURIComponent("Title eq 'Current complete batch'"));
if(view.length!==1||!view[0].DefaultView)throw Error('COMPLETE_CONSUMER_VIEW_REQUIRED');
const url=path=>origin+path.split('/').map(encodeURIComponent).join('/');
const source=JSON.stringify({dataset_id:b.datasetId,source:'https://myhospitalsapi.aihw.gov.au/api/v1/measures/MYH0010/data-items',originals_and_parquet:url(b.stores.files.path),capture_status_and_manifest_links:url(b.stores.batches.path),current_complete_observations:url(view[0].ServerRelativeUrl),flow:'bronze_aihw_myh0010_intake',worker:'Dedicated local CLI LaunchAgent; Mac awake/logged in required',completion:'Both original/Parquet and all source List records reconciled before Complete; raw history can include incomplete captures',licence:'AIHW MyHospitals API terms and attribution retained; source data is not project code'});
const outputs=[];
for(const [key,kind]of [['rows','List'],['batches','List'],['files','Library']]){
 const store=b.stores[key],product='bronze_aihw_myh0010_'+key;
 const desired={Title:store.title,DatasetId:store.id,ProductKey:product,DatasetScope:'Bronze',DatasetKind:kind,DatasetUrl:{Url:url(store.path),Description:'Open MYH0010 '+key},VersionHistory:true,DatasetSource:source,BindingStatus:'Native bronze delivery verified; local unattended worker commissioned'};
 const found=await c.all(base+'/items?$filter='+encodeURIComponent("DatasetId eq '"+store.id+"' or ProductKey eq '"+product+"'"));
 if(found.length>1)throw Error('DIRECTORY_IDENTITY_DRIFT');
 const compatible=row=>Object.entries(desired).every(([field,value])=>field==='DatasetUrl'?decodeURI(row[field]?.Url??'')===decodeURI(value.Url):row[field]===value);
 let created=false;
 if(found.length){if(!compatible(found[0]))throw Error('EXISTING_DIRECTORY_ROW_NEEDS_REVIEW');}
 else {await c.req('POST',base+'/items',desired);created=true;}
 const after=await c.all(base+'/items?$filter='+encodeURIComponent("DatasetId eq '"+store.id+"'"));
 if(after.length!==1||!compatible(after[0]))throw Error('DIRECTORY_READBACK');
 outputs.push({store:key,itemId:after[0].ID,created});
}
const receipt={at:new Date().toISOString(),effects,outputs};
fs.writeFileSync(filename+'.receipt-'+Date.now()+'.json',JSON.stringify(receipt,null,2),{flag:'wx',mode:0o600});
console.log(JSON.stringify({created:outputs.filter(x=>x.created).length,verified:outputs.length,effects}));

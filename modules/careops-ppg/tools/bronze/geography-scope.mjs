// SPDX-License-Identifier: Apache-2.0
// Six literal native namespaces; this module creates no shared intake state.
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {sha} from './sharepoint-client.mjs';
export const geographyLabels={geography_mmm2023:'MMM 2023',geography_dpa_gp:'DPA GP',
 geography_dws_specialist:'DWS Specialist',geography_asgs_sa2_2021:'ASGS SA2 2021',
 geography_asgs_sa4_2021:'ASGS SA4 2021',geography_lga_2025:'LGA 2025'};
export const geographyDatasets=Object.keys(geographyLabels);
export const canonical=x=>JSON.stringify(ordered(x));
function ordered(x){return Array.isArray(x)?x.map(ordered):x&&typeof x==='object'?Object.fromEntries(Object.keys(x).sort().map(k=>[k,ordered(x[k])])):x;}
export const hash=x=>sha(Buffer.from(canonical(x)));
export function geographyScope(dataset){
 const label=geographyLabels[dataset];if(!label)throw Error('EXACT_GEOGRAPHY_DATASET_REQUIRED');
 const repo=fileURLToPath(new URL('../../',import.meta.url)),contractFile=path.join(repo,'config/bronze',dataset+'.json');
 const c=JSON.parse(fs.readFileSync(contractFile));
 if(c.dataset_id!==dataset||c.flow_name!=='bronze_'+dataset+'_intake'||c.layers.length!==1||c.shape_types.join(',')!=='0,5')throw Error('SOURCE_CONTRACT_DRIFT');
 return {label,c,contractFile,titles:['Bronze '+label+' Batches','Bronze '+label+' Files'],
  dataRoot:path.join(repo,'.local/bronze-geography-data-20261107',dataset),
  python:path.join(repo,'.local/bronze-geography-qualification-20261107/venv/bin/python')};
}
export const geographyControlFields={SourceKey:'Text',ObservedAt:'DateTime',CapturePath:'Text',CaptureSHA256:'Text',CaptureFileId:'Text',CaptureByteCount:'Number',RecordCount:'Number',SourceLink:'Text',ProcessingState:'Text',BatchId:'Text',ManifestPath:'Text',ParquetPath:'Text',CompletedAt:'DateTime',ErrorDetail:'Note',GeoParquetVersion:'Text',LayerCount:'Number',LayerName:'Text',SourceCrsSHA256:'Text',SourceContractSHA256:'Text'};
export function captureSchema(c){return {GeoParquetVersion:'1.1.0',LayerCount:1,LayerName:c.layers[0].name,SourceCrsSHA256:sha(Buffer.from(c.layers[0].crs_wkt)),SourceContractSHA256:hash(c)};}

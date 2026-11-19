// SPDX-License-Identifier: Apache-2.0
import fs from 'node:fs';import path from 'node:path';import{fileURLToPath}from 'node:url';
export{canonical}from './abs-native-scope.mjs';
const repo=fileURLToPath(new URL('../../',import.meta.url)),contracts=path.join(repo,'config/bronze/nhwds_summary');
export const nhwdsDatasets=fs.readdirSync(contracts).filter(n=>/^nhwds_(?:nursing|medical|allied)_summary\.json$/.test(n)).map(n=>n.slice(0,-5)).sort();
export function nhwdsScope(dataset){
 if(!nhwdsDatasets.includes(dataset))throw Error('EXACT_NHWDS_SUMMARY_REQUIRED');
 const contractFile=path.join(contracts,dataset+'.json'),c=JSON.parse(fs.readFileSync(contractFile));
 if(c.dataset_id!==dataset||c.flow_name!=='bronze_'+dataset+'_intake'||c.private_use_authorisation!==true||!Array.isArray(c.tables)||!c.tables.length||!c.source_url.startsWith('https://hwd.health.gov.au/resources/data/summary-'))throw Error('NHWDS_SOURCE_CONTRACT_DRIFT');
 return {c,contractFile,label:dataset,titles:['Bronze '+dataset+' Batches','Bronze '+dataset+' Files'],dataRoot:path.join(repo,'.local/bronze-nhwds-private-20261107',dataset),python:path.join(repo,'.venv/bin/python')};
}
export const nhwdsControlFields={SourceKey:'Text',ObservedAt:'DateTime',CapturePath:'Text',CaptureSHA256:'Text',CaptureFileId:'Text',CaptureByteCount:'Number',RecordCount:'Number',SourceLink:'Text',ProcessingState:'Text',BatchId:'Text',ManifestPath:'Text',ParquetPath:'Text',CompletedAt:'DateTime',ErrorDetail:'Note',SourceSheetSchema:'Text',SheetCount:'Number',SourceSheetName:'Text',SourceContractSHA256:'Text',WorkbookExecutionPolicy:'Text'};

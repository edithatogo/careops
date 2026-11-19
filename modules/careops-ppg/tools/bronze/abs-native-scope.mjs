// SPDX-License-Identifier: Apache-2.0
import fs from 'node:fs';import path from 'node:path';import{fileURLToPath}from 'node:url';
export{canonical}from './myh-partition-scope.mjs';
export const absDatasets=['abs_erp_sa2','abs_lfs_monthly','abs_census2021_age_sa2','abs_census2021_occupation_sa2'];
export function absScope(dataset){
 if(!absDatasets.includes(dataset))throw Error('EXACT_ABS_DATASET_REQUIRED');
 const repo=fileURLToPath(new URL('../../',import.meta.url)),contractFile=path.join(repo,'config/bronze',dataset+'.json'),c=JSON.parse(fs.readFileSync(contractFile));
 if(c.dataset_id!==dataset||c.flow_name!=='bronze_'+dataset+'_intake'||c.agency!=='ABS'||!Array.isArray(c.csv_columns)||!c.dimension_names.every(k=>c.csv_columns.includes(k)))throw Error('ABS_SOURCE_CONTRACT_DRIFT');
 const sourceFields={BronzeDatasetId:'Text',BatchId:'Text',SourceKey:'Text',ObservationKey:'Text',SourceRecordJson:'Note',Notes:'Note'};
 for(const name of c.csv_columns){if(!/^[A-Za-z_][A-Za-z0-9_]*$/.test(name)||Object.hasOwn(sourceFields,name))throw Error('ABS_NATIVE_SOURCE_FIELD_COLLISION');sourceFields[name]='Text';}
 const label='Bronze '+dataset;
 const dataRoot=(process.env.BRONZE_DATA_ROOT || '.local/ppg-bronze-intake-20261106') + '/'+dataset;
 return {c,contractFile,dataRoot,artifactRoot:dataRoot,sourceFields,titles:[label,label+' Batches',label+' Files']};
}
export const controlFields={SourceKey:'Text',ObservedAt:'DateTime',CapturePath:'Text',CaptureSHA256:'Text',CaptureFileId:'Text',CaptureByteCount:'Number',RecordCount:'Number',SourceLink:'Text',ProcessingState:'Text',BatchId:'Text',ManifestPath:'Text',ParquetPath:'Text',CompletedAt:'DateTime',ErrorDetail:'Note',SourceContractSHA256:'Text',StructureSHA256:'Text'};

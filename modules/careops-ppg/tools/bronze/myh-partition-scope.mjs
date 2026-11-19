// SPDX-License-Identifier: Apache-2.0
import fs from 'node:fs';import path from 'node:path';import {fileURLToPath}from 'node:url';
import {sha}from './sharepoint-client.mjs';import {rowFields}from './reconcile.mjs';
export const partitionDatasets=[7,9,11,12,13,14,15,16,17,18,19,20,21,22,23,24,30,32,33,34,35,36,39].map(n=>'aihw_myh'+String(n).padStart(4,'0'));
const ordered=x=>Array.isArray(x)?x.map(ordered):x&&typeof x==='object'?Object.fromEntries(Object.keys(x).sort().map(k=>[k,ordered(x[k])])):x;
export const canonical=x=>JSON.stringify(ordered(x)),hash=x=>sha(Buffer.from(canonical(x)));
export function partitionScope(dataset){
 if(!partitionDatasets.includes(dataset))throw Error('EXACT_PARTITIONED_MEASURE_REQUIRED');
 const repo=fileURLToPath(new URL('../../',import.meta.url)),contractFile=path.join(repo,'config/bronze',dataset+'.json'),c=JSON.parse(fs.readFileSync(contractFile));
 if(c.dataset_id!==dataset||c.measure_code!==dataset.slice(5).toUpperCase()||c.acquisition_mode!=='all_reported_measure_partitions'||c.flow_name!=='bronze_'+dataset+'_intake')throw Error('SOURCE_CONTRACT_DRIFT');
 const first=[7,9,14,15,16,17,21,22].map(n=>'aihw_myh'+String(n).padStart(4,'0'));
 const internal=['aihw_myh0018','aihw_myh0039'];
 const dataRoot=first.includes(dataset)?path.join(repo,'.local/bronze-aihw-expansion-source-20261107',dataset):internal.includes(dataset)?path.join(repo,'.local/bronze-aihw-remaining-source-20261107',dataset):path.join('<workspace>/ppg-bronze-intake-20261106/aihw-remaining-source-20261107',dataset);
 const artifactRoot=dataset==='aihw_myh0024'?path.join(repo,'.local/bronze-aihw-remaining-artifacts-20261107',dataset):dataRoot;
 return {c,contractFile,dataRoot,artifactRoot,python:path.join(repo,'.venv/bin/python'),titles:[c.sharepoint_list_title,c.sharepoint_list_title+' Batches',c.sharepoint_list_title+' Files']};
}
export const controlFields={SourceKey:'Text',ObservedAt:'DateTime',CapturePath:'Text',CaptureSHA256:'Text',CaptureFileId:'Text',CaptureByteCount:'Number',RecordCount:'Number',SourceLink:'Text',ProcessingState:'Text',BatchId:'Text',ManifestPath:'Text',ParquetPath:'Text',CompletedAt:'DateTime',ErrorDetail:'Note',IndexKind:'Text',CaptureKey:'Text',PartitionCount:'Number',DatasetCount:'Number',OriginalResponseCount:'Number',SourceContractSHA256:'Text',SourceVersionSHA256:'Text',SourceScopeSHA256:'Text'};
export const sourceFields=Object.fromEntries([...rowFields.map(k=>[k,k==='PublisherDataSetId'?'Number':k.endsWith('Json')?'Note':'Text']),['Notes','Note']]);
export function controlSchema(c,plan){return {IndexKind:'aihw_publisher_original_index_v1',CaptureKey:plan.capture_key,PartitionCount:plan.partition_count,DatasetCount:plan.dataset_count,OriginalResponseCount:plan.originals.length,SourceContractSHA256:hash(c),SourceVersionSHA256:hash(plan.source_version),SourceScopeSHA256:plan.snapshot_sha256};}

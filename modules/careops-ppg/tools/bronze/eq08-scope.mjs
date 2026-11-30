// SPDX-License-Identifier: Apache-2.0
// Dedicated quarterly EQ08 scope; monthly LFS is never admitted here.
import fs from 'node:fs';import path from 'node:path';import{fileURLToPath}from 'node:url';
import{sha}from './sharepoint-client.mjs';
export const eq08Datasets=['abs_lfs_occupation_quarterly'];
const ordered=x=>Array.isArray(x)?x.map(ordered):x&&typeof x==='object'?Object.fromEntries(Object.keys(x).sort().map(k=>[k,ordered(x[k])])):x;
export const canonical=x=>JSON.stringify(ordered(x)),hash=x=>sha(Buffer.from(canonical(x)));
export function validateSourceUrl(c,url){
 if(typeof url!=='string'||url!==url.trim()||!url.startsWith(c.download_base)||!/^(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)-[0-9]{4}\/EQ08\.xlsx$/.test(url.slice(c.download_base.length)))throw Error('EXACT_EQ08_PUBLISHER_RELEASE_REQUIRED');
}
export function eq08Scope(dataset){
 if(!eq08Datasets.includes(dataset))throw Error('EXACT_QUARTERLY_EQ08_REQUIRED');
 const repo=fileURLToPath(new URL('../../',import.meta.url)),contractFile=path.join(repo,'config/bronze',dataset+'.json'),c=JSON.parse(fs.readFileSync(contractFile));
 if(c.dataset_id!==dataset||c.flow_name!=='bronze_'+dataset+'_intake'||c.data_sheet!=='Data 1'||canonical(c.sheets)!==canonical(['Contents','Table 1','Data 1'])||c.record_fields.length!==6||c.source_headers.length!==6||!c.licence.title.includes('Creative Commons Attribution 4.0'))throw Error('EQ08_SOURCE_CONTRACT_DRIFT');
 return {c,contractFile,label:'ABS quarterly occupation EQ08',titles:['Bronze ABS EQ08 Batches','Bronze ABS EQ08 Files'],dataRoot:(process.env.BRONZE_DATA_ROOT || '.local/ppg-bronze-intake-20261106') + '/'+dataset,python:path.join(repo,'.venv/bin/python')};
}
export const eq08ControlFields={SourceKey:'Text',ObservedAt:'DateTime',CapturePath:'Text',CaptureSHA256:'Text',CaptureFileId:'Text',CaptureByteCount:'Number',RecordCount:'Number',SourceLink:'Text',ProcessingState:'Text',BatchId:'Text',ManifestPath:'Text',ParquetPath:'Text',CompletedAt:'DateTime',ErrorDetail:'Note',SourceSheetSchema:'Text',SheetCount:'Number',SourceSheetName:'Text',SourceContractSHA256:'Text',WorkbookExecutionPolicy:'Text'};
export function captureSchema(c){return {SourceSheetSchema:'eq08_six_source_columns',SheetCount:3,SourceSheetName:c.data_sheet,SourceContractSHA256:hash(c),WorkbookExecutionPolicy:'opaque_no_execution'};}

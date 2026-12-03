// SPDX-License-Identifier: Apache-2.0
// Literal table scopes; no shared source watermark or native importer.
import fs from 'node:fs';import path from 'node:path';import {fileURLToPath}from 'node:url';
import {sha}from './sharepoint-client.mjs';
export const nhcdcSheets={
 "ihacpa_nhcdc_public_10_subacute_product": "10 Subacute Product",
 "ihacpa_nhcdc_public_11_ed_aecc_table": "11 ED AECC Table",
 "ihacpa_nhcdc_public_12_ed_overview": "12 ED Overview",
 "ihacpa_nhcdc_public_13_ed_by_end_status": "13 ED by End Status",
 "ihacpa_nhcdc_public_14_nap_tier_2_table": "14 NAP Tier 2 Table",
 "ihacpa_nhcdc_public_15_nap_overview": "15 NAP Overview",
 "ihacpa_nhcdc_public_16_mh_admitted_table_episode": "16 MH Admitted Table - Episode",
 "ihacpa_nhcdc_public_17_mh_admitted_table_phase": "17 MH Admitted Table - Phase",
 "ihacpa_nhcdc_public_18_mh_community_table_episode": "18 MH Community Table - Episode",
 "ihacpa_nhcdc_public_19_mh_community_table_phase": "19 MH Community Table - Phase",
 "ihacpa_nhcdc_public_1_overview": "1 Overview",
 "ihacpa_nhcdc_public_20_mh_overview": "20 MH Overview",
 "ihacpa_nhcdc_public_21_mh_cost_bucket": "21 MH Cost Bucket",
 "ihacpa_nhcdc_public_22_mh_line_item": "22 MH Line Item",
 "ihacpa_nhcdc_public_23_other_stream_product": "23 Other Stream Product",
 "ihacpa_nhcdc_public_24_contracted_care": "24 Contracted Care",
 "ihacpa_nhcdc_public_2_nhcdc_out_of_scope_reporting": "2 NHCDC Out of Scope Reporting",
 "ihacpa_nhcdc_public_3_direct_indirect": "3 Direct Indirect",
 "ihacpa_nhcdc_public_4_acute_cost_wghts": "4 Acute Cost Wghts",
 "ihacpa_nhcdc_public_5_acute_overview": "5 Acute Overview",
 "ihacpa_nhcdc_public_6_acute_product": "6 Acute Product",
 "ihacpa_nhcdc_public_7_subacute_ansnap_ep": "7 Subacute ANSNAP Ep",
 "ihacpa_nhcdc_public_8_subacute_ansnap_ph": "8 Subacute ANSNAP Ph",
 "ihacpa_nhcdc_public_9_subacute_overview": "9 Subacute Overview"
};
export const nhcdcDatasets=Object.keys(nhcdcSheets);
const ordered=x=>Array.isArray(x)?x.map(ordered):x&&typeof x==='object'?Object.fromEntries(Object.keys(x).sort().map(k=>[k,ordered(x[k])])):x;
export const canonical=x=>JSON.stringify(ordered(x)),hash=x=>sha(Buffer.from(canonical(x)));
export function nhcdcScope(dataset){
 if(!Object.hasOwn(nhcdcSheets,dataset))throw Error('EXACT_NHCDC_TABLE_REQUIRED');
 const repo=fileURLToPath(new URL('../../',import.meta.url)),contractFile=path.join(repo,'config/bronze',dataset+'.json'),c=JSON.parse(fs.readFileSync(contractFile));
 if(c.dataset_id!==dataset||c.flow_name!=='bronze_'+dataset+'_intake'||c.data_sheet!==nhcdcSheets[dataset]||c.sheets.length!==25||c.sheets[0]!=='Table List'||!c.sheets.includes(c.data_sheet)||canonical(c.expected_macro_parts)!==canonical(['xl/vbaProject.bin'])||c.licence.title!=='CC BY 4.0 publication terms with stated exclusions retained')throw Error('SOURCE_CONTRACT_DRIFT');
 const label='NHCDC '+c.data_sheet;
 return {label,c,contractFile,titles:['Bronze '+label+' Batches','Bronze '+label+' Files'],dataRoot:(process.env.BRONZE_DATA_ROOT || '.local/ppg-bronze-intake-20261106') + '/'+dataset,python:path.join(repo,'.venv/bin/python')};
}
export const nhcdcControlFields={SourceKey:'Text',ObservedAt:'DateTime',CapturePath:'Text',CaptureSHA256:'Text',CaptureFileId:'Text',CaptureByteCount:'Number',RecordCount:'Number',SourceLink:'Text',ProcessingState:'Text',BatchId:'Text',ManifestPath:'Text',ParquetPath:'Text',CompletedAt:'DateTime',ErrorDetail:'Note',SourceSheetSchema:'Text',SheetCount:'Number',SourceSheetName:'Text',PublicationEdition:'Text',SourceContractSHA256:'Text',MacroPolicy:'Text'};
export function captureSchema(c){return {SourceSheetSchema:'base',SheetCount:25,SourceSheetName:c.data_sheet,PublicationEdition:c.publication_edition,SourceContractSHA256:hash(c),MacroPolicy:'opaque_bytes_never_execute'};}

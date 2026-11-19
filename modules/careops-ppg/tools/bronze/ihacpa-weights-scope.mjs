// SPDX-License-Identifier: Apache-2.0
// Stateless contracts; every literal caller retains separate native state.
import fs from 'node:fs';
export const weightDatasets=['admitted_acute','admitted_subacute','admitted_mental_health','community_mental_health','non_admitted','emergency_aecc','emergency_udg','hospital_acquired_complications','avoidable_hospital_readmissions'].map(x=>'ihacpa_nwau_weights_'+x);
export function weightScope(dataset){
 if(!weightDatasets.includes(dataset))throw Error('EXACT_IHACPA_CHILD_REQUIRED');
 const contractFile='config/bronze/'+dataset+'.json',c=JSON.parse(fs.readFileSync(contractFile));
 if(c.dataset_id!==dataset||c.flow_name!=='bronze_'+dataset+'_intake'||c.licence.title!=='CC BY 4.0')throw Error('SOURCE_CONTRACT_DRIFT');
 return {c,contractFile,titles:[c.list_title,c.list_title+' Batches',c.list_title+' Files'],dataRoot:(process.env.BRONZE_DATA_ROOT || '.local/ppg-bronze-intake-20261106') + '/'+dataset};
}
export function weightRowFields(c){return ['ObservationKey','SourceKey','BatchId','SourceSheet','FinancialYear','ClassificationText','SourceRow',...Object.values(c.record_columns),'SourceRecordJson'];}
export const weightControlFields={SourceKey:'Text',ObservedAt:'DateTime',CapturePath:'Text',CaptureSHA256:'Text',CaptureFileId:'Text',CaptureByteCount:'Number',RecordCount:'Number',SourceLink:'Text',ProcessingState:'Text',BatchId:'Text',ManifestPath:'Text',ParquetPath:'Text',CompletedAt:'DateTime',ErrorDetail:'Note',SourceSheetSchema:'Text',SheetCount:'Number'};
export function weightRowSchema(c){return Object.fromEntries([...weightRowFields(c).map(k=>[k,k==='SourceRow'?'Number':k==='SourceRecordJson'||k==='DescriptionText'||k==='CategoryText'?'Note':'Text']),['Notes','Note']]);}
export function nativeWeightRows(c,rows){
 const fields=weightRowFields(c);
 if(!rows.length)throw Error('FULL_WEIGHT_TABLE_REQUIRED');
 return rows.map(row=>{
  if(JSON.stringify(Object.keys(row).sort())!==JSON.stringify([...fields].sort())||row.SourceSheet!==c.data_sheet||row.FinancialYear!==c.financial_year||row.ClassificationText!==c.classification||typeof row.SourceRecordJson!=='string')throw Error('FULL_WEIGHT_ROW_SCOPE_DRIFT');
  const source=JSON.parse(row.SourceRecordJson);
  if(source.length!==Object.keys(c.record_columns).length)throw Error('SOURCE_COLUMN_COUNT_DRIFT');
  for(const[col,field]of Object.entries(c.record_columns))if(!source.some(p=>p.column===col&&p.field===field&&p.text===row[field]))throw Error('SOURCE_FIELD_PAYLOAD_DRIFT');
  // SharePoint represents empty/space-only display text as null. Exact distinctions
  // remain in the mandatory source payload, mirrored without transformation.
  return Object.fromEntries(fields.map(k=>[k,typeof row[k]==='string'&&/^\s*$/.test(row[k])?null:row[k]]));
 });
}

import {nhwdsDatasets} from '../tools/bronze/nhwds-scope.mjs';
import {metDatasets} from '../tools/bronze/met-scope.mjs';
import {absDatasets} from '../tools/bronze/abs-native-scope.mjs';
import {eq08Datasets} from '../tools/bronze/eq08-scope.mjs';
import {partitionDatasets} from '../tools/bronze/myh-partition-scope.mjs';
import {nhcdcDatasets} from '../tools/bronze/nhcdc-scope.mjs';
import {geographyDatasets} from '../tools/bronze/geography-scope.mjs';
import {weightDatasets} from '../tools/bronze/ihacpa-weights-scope.mjs';
// SPDX-License-Identifier: Apache-2.0
// Separate process: never initialize both SDK workloads in one worker process.
import fs from 'node:fs';import {connectFlow}from '../tools/bronze/flow-client.mjs';import {sha}from '../tools/bronze/sharepoint-client.mjs';
const filename=process.argv[2];if(!filename)throw Error('PRIVATE_BINDING_REQUIRED');const b=JSON.parse(fs.readFileSync(filename));
if(![...nhwdsDatasets,...metDatasets,...absDatasets,...eq08Datasets,...partitionDatasets,...nhcdcDatasets,...geographyDatasets,...weightDatasets,'phidu_pha_qld','phidu_lga_qld','phidu_phn_pha','mbs_item_monthly','pbs_item_monthly','jsa_employment_projections_table_1_industry_division','jsa_employment_projections_table_2_major_occupation','jsa_employment_projections_table_3_skill_level','jsa_employment_projections_table_4_state_territory','jsa_employment_projections_table_5_industry_group','jsa_employment_projections_table_6_occupation_unit_group','jsa_osl_6digit_anzsco2022','jsa_osl_6digit_osca2024','jsa_osl_unit_group','jsa_tnv_data_1','jsa_tnv_data_2','jsa_ivi_anzsco4_remoteness_remoteness','jsa_ivi_anzsco4_remoteness_northern_australia','jsa_ivi_anzsco4_remoteness_concordance','jsa_ivi_anzsco2_regions','jsa_ivi_anzsco2_regions_indexed','jsa_ivi_anzsco2_sa4','jsa_ivi_anzsco4_state','aihw_myh0001','aihw_myh0002','aihw_myh0003','aihw_myh0004','aihw_myh0005','aihw_myh0006','aihw_myh0008','aihw_myh0010','qld_hospital_facilities','qld_hospital_metrics','qld_hospital_busyness'].includes(b.datasetId)||!b.flowDefinitionSHA256)throw Error('QUALIFIED_FLOW_PIN_REQUIRED');
const c=await connectFlow(b),flow=await c.get(c.flowRoot+'/'+b.flowId+c.q);
const ordered=x=>Array.isArray(x)?x.map(ordered):x&&typeof x==='object'?Object.fromEntries(Object.keys(x).sort().map(k=>[k,ordered(x[k])])):x;
if(flow.properties.displayName!=='bronze_'+b.datasetId+'_intake'||flow.properties.state!=='Started'||flow.properties.flowFailureAlertSubscribed!==false||sha(Buffer.from(JSON.stringify(ordered(flow.properties.definition))))!==b.flowDefinitionSHA256)throw Error('FLOW_DEFINITION_OR_NOTIFICATION_DRIFT');
if([...nhwdsDatasets,...metDatasets,...absDatasets,...eq08Datasets,...partitionDatasets,...nhcdcDatasets,...geographyDatasets,...weightDatasets,'phidu_pha_qld','phidu_lga_qld','phidu_phn_pha','mbs_item_monthly','pbs_item_monthly'].includes(b.datasetId)&&(!b.flowConnectionReferencesSHA256||sha(Buffer.from(JSON.stringify(ordered(flow.properties.connectionReferences))))!==b.flowConnectionReferencesSHA256))throw Error('FLOW_CONNECTION_REFERENCE_DRIFT');
console.log(JSON.stringify({started:true,alertsOff:true,definitionVerified:true}));

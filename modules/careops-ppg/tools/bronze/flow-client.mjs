import {nhwdsDatasets} from './nhwds-scope.mjs';
import {metDatasets} from './met-scope.mjs';
import {absDatasets} from './abs-native-scope.mjs';
import {eq08Datasets} from './eq08-scope.mjs';
import {partitionDatasets} from './myh-partition-scope.mjs';
import {nhcdcDatasets} from './nhcdc-scope.mjs';
import {geographyDatasets} from './geography-scope.mjs';
import {weightDatasets} from './ihacpa-weights-scope.mjs';
// SPDX-License-Identifier: Apache-2.0
// Existing client identity, scoped flow management, no mutation retries.
import fs from 'node:fs';import path from 'node:path';import {pathToFileURL} from 'node:url';import {randomUUID} from 'node:crypto';
import {validateRenewalIdentity} from '../lifecycle/validate_renewal_identity.mjs';
import {sha} from './sharepoint-client.mjs';
import {withSdkInitialization} from './sdk-init-lock.mjs';
export async function connectFlow(binding){
 const c=JSON.parse(fs.readFileSync(binding.sourceConfig));
 const [{default:auth},{default:request}]=await Promise.all(['Auth.js','request.js'].map(n=>import(pathToFileURL(path.join(c.sdkDirectory,n)))));
 request.logger={log:async()=>{},logToStderr:async()=>{}};request.debug=false;await auth.restoreAuth();
 if(auth.connection.name!==c.connectionName||auth.connection.appId!==c.identity.appId||auth.connection.tenant!==c.identity.tenantId||auth.connection.authType!=='browser')throw Error('SAVED_CLIENT_MISMATCH');
 const app=await withSdkInitialization(()=>auth.getPublicClient(request.logger,false)),accounts=(await app.getTokenCache().getAllAccounts()).filter(a=>a.localAccountId?.toLowerCase()===c.identity.objectId.toLowerCase()&&a.tenantId?.toLowerCase()===c.identity.tenantId.toLowerCase()&&a.username?.toLowerCase()===c.identity.username.toLowerCase());if(accounts.length!==1)throw Error('EXACT_ACCOUNT_REQUIRED');
 const token=await app.acquireTokenSilent({account:accounts[0],scopes:['https://management.azure.com/.default'],forceRefresh:false});validateRenewalIdentity(token,c.identity);if(!token.accessToken||new Date(token.expiresOn).getTime()<Date.now()+120000)throw Error('UNEXPIRED_FLOW_TOKEN_REQUIRED');
 const flowRoot='https://api.flow.microsoft.com/providers/Microsoft.ProcessSimple/environments/Default-'+c.identity.tenantId+'/flows';
 async function req(method,url,payload){
  if(!url.startsWith(flowRoot))throw Error('OUTSIDE_BOUND_ENVIRONMENT');
  const relative=url.slice(flowRoot.length).split('?')[0];
  if(method!=='GET'){
   if(relative===''&&method==='POST'){if(payload?.properties?.displayName!==([...nhwdsDatasets,...metDatasets,...absDatasets,...eq08Datasets,...partitionDatasets,...nhcdcDatasets,...geographyDatasets,...weightDatasets,'phidu_pha_qld','phidu_lga_qld','phidu_phn_pha','mbs_item_monthly','pbs_item_monthly','jsa_employment_projections_table_1_industry_division','jsa_employment_projections_table_2_major_occupation','jsa_employment_projections_table_3_skill_level','jsa_employment_projections_table_4_state_territory','jsa_employment_projections_table_5_industry_group','jsa_employment_projections_table_6_occupation_unit_group','jsa_osl_6digit_anzsco2022','jsa_osl_6digit_osca2024','jsa_osl_unit_group','jsa_tnv_data_1','jsa_tnv_data_2','jsa_ivi_anzsco4_remoteness_remoteness','jsa_ivi_anzsco4_remoteness_northern_australia','jsa_ivi_anzsco4_remoteness_concordance','jsa_ivi_anzsco2_regions','jsa_ivi_anzsco2_regions_indexed','jsa_ivi_anzsco2_sa4','jsa_ivi_anzsco4_state','aihw_myh0001','aihw_myh0002','aihw_myh0003','aihw_myh0004','aihw_myh0005','aihw_myh0006','aihw_myh0008','qld_hospital_facilities','qld_hospital_metrics','qld_hospital_busyness'].includes(binding.datasetId)?'bronze_'+binding.datasetId+'_intake':'bronze_aihw_myh0010_intake'))throw Error('EXACT_FLOW_NAME_REQUIRED');}
   else if(!binding.flowId||!relative.startsWith('/'+binding.flowId)||!['','/start','/stop','/unsubscribeFlowFailureAlerts','/triggers/manual/run'].includes(relative.slice(binding.flowId.length+1)))throw Error('OUTSIDE_OWNED_FLOW');
   const file=binding.journal+'/flow-'+Date.now()+'-'+randomUUID()+'.json';
   fs.writeFileSync(file,JSON.stringify({at:new Date().toISOString(),method,url,sha256:sha(Buffer.from(JSON.stringify(payload??null))),attempts:1}),{flag:'wx',mode:0o600});
  }
  try {const r=await request.req.request({method,url,data:payload,headers:{Authorization:'Bearer '+token.accessToken,Accept:'application/json','Content-Type':'application/json'},family:4,maxRedirects:0,timeout:60000,signal:AbortSignal.timeout(60000),responseType:'json'});return r.data;}
  catch(e){const error=Error('FLOW_HTTP_'+(e.response?.status??e.code??'UNKNOWN'));error.details=e.response?.data?.error??null;throw error;}
 }
 return {flowRoot,req,get:url=>req('GET',url),q:'?api-version=2016-11-01'};
}

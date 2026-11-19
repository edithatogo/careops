/* Read-only, exact-target RSS resume evidence. Does not activate or submit flows. */
import fs from 'node:fs';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
import {spawnSync} from 'node:child_process';
import {validateRenewalIdentity} from '../lifecycle/validate_renewal_identity.mjs';

export async function inspectResume({config, origin, snapshotKey, readRun, readClaim, validate}) {
 if(!/^[A-Za-z0-9_-]{1,80}$/.test(origin)||!/^[0-9a-f]{64}$/.test(snapshotKey))throw Error('UNSAFE_ORIGIN_OR_KEY');
 const observedAt=new Date().toISOString(),run=await readRun(origin);
 const file=await readClaim('rss-claim-'+snapshotKey+'.json');
 if(!file)throw Error('CLAIM_ABSENT_HOLD');
 const result=await validate({run,environment:config.environment,flow:config.flow,origin,snapshotKey,
  claimBase64:file.bytes.toString('base64'),claimPin:file.pin,
  expectedPath:config.folder+'/rss-claim-'+snapshotKey+'.json',observedAt,now:new Date().toISOString()});
 if(result.claimPinsVerified!==true||result.runAuthorized!==false||result.nativeReadAuthenticated!==false)throw Error('LOCAL_GUARD_FAILED');
 return {observedAt,runStatus:result.runStatus,claimSHA256:result.claimSHA256,
  exactRunAndClaimRead:true,claimPinsVerified:true,authentication:'same-selected-client',
  destinationEffectsQualified:false,runAuthorized:false,nativeWrites:0};
}

async function main(){
 const [configPath,origin,snapshotKey,output]=process.argv.slice(2);
 if(!configPath||!origin||!snapshotKey||!output||process.argv.length!==6)throw Error('EXACT_ARGUMENTS_REQUIRED');
 const c=JSON.parse(fs.readFileSync(configPath,'utf8'));
 if(!c.identity||c.environment!=='Default-'+c.identity.tenantId||!/^[a-f0-9]{8}-(?:[a-f0-9]{4}-){3}[a-f0-9]{12}$/i.test(c.flow||'')||
    !c.sdkDirectory||!c.connectionName||!c.siteUrl||!c.folder)throw Error('EXACT_PRIVATE_BINDING_REQUIRED');
 const [{default:auth},{default:request}]=await Promise.all(['Auth.js','request.js'].map(f=>import(pathToFileURL(path.join(c.sdkDirectory,f)))));
 request.logger={log:async()=>{},logToStderr:async()=>{}};request.debug=false;await auth.restoreAuth();
 if(auth.connection.name!==c.connectionName||auth.connection.appId!==c.identity.appId||auth.connection.tenant!==c.identity.tenantId)throw Error('SAVED_CLIENT_MISMATCH');
 const app=await auth.getPublicClient(request.logger,false),accounts=await app.getTokenCache().getAllAccounts();
 const matches=accounts.filter(a=>a.localAccountId?.toLowerCase()===c.identity.objectId?.toLowerCase()&&a.tenantId?.toLowerCase()===c.identity.tenantId?.toLowerCase()&&a.username?.toLowerCase()===c.identity.username?.toLowerCase());
 if(matches.length!==1)throw Error('UNIQUE_SAVED_ACCOUNT_REQUIRED');
 const token=await app.acquireTokenSilent({account:matches[0],scopes:['https://management.azure.com/.default'],forceRefresh:false});
 validateRenewalIdentity(token,c.identity);
 if(!token.accessToken||new Date(token.expiresOn).getTime()<Date.now()+60000)throw Error('UNEXPIRED_MANAGEMENT_TOKEN_REQUIRED');
 const site=new URL(c.siteUrl);
 if(site.protocol!=='https:'||!site.hostname.endsWith('.sharepoint.com')||site.username||site.password||site.search||site.hash||
    !/^\/teams\/[^/]+$|^\/sites\/[^/]+$/.test(site.pathname)||!c.folder.startsWith(site.pathname+'/')||
    /[\x00-\x1f?#%\\]/.test(c.folder)||c.folder.split('/').some(p=>p==='.'||p==='..'))throw Error('EXACT_SHAREPOINT_BINDING_REQUIRED');
 const spToken=await app.acquireTokenSilent({account:matches[0],scopes:[site.origin+'/.default'],forceRefresh:false});
 validateRenewalIdentity(spToken,c.identity);
 if(!spToken.accessToken||new Date(spToken.expiresOn).getTime()<Date.now()+60000)throw Error('UNEXPIRED_SHAREPOINT_TOKEN_REQUIRED');
 const arg=value=>encodeURIComponent(value.replaceAll("'","''")).replaceAll("'",'%27');
 const get=async(url,bytes=false)=>request.req.request({method:'GET',url,headers:{Authorization:'Bearer '+spToken.accessToken,Accept:'application/json;odata=nometadata'},family:4,maxRedirects:0,timeout:30000,signal:AbortSignal.timeout(30000),responseType:bytes?'arraybuffer':'json',maxContentLength:6*1024*1024});
 const readClaim=async name=>{
  const target=c.folder+'/'+name,endpoint=c.siteUrl+"/_api/web/GetFileByServerRelativePath(decodedurl='"+arg(target)+"')",fields='?$select=UniqueId,ETag,UIVersionLabel,Length,ServerRelativeUrl';
  let first;try{first=(await get(endpoint+fields)).data;}catch(e){if(e.response?.status===404)return null;throw e;}
  const bytes=Buffer.from((await get(endpoint+'/$value',true)).data),last=(await get(endpoint+fields)).data;
  const keys=['UniqueId','ETag','UIVersionLabel','Length','ServerRelativeUrl'];
  if(keys.some(k=>String(first[k])!==String(last[k]))||last.ServerRelativeUrl!==target||bytes.length!==Number(last.Length))throw Error('NATIVE_READ_NOT_STABLE');
  return {bytes,pin:last};
 };
 const readRun=async name=>{
  const url='https://api.flow.microsoft.com/providers/Microsoft.ProcessSimple/environments/'+c.environment+'/flows/'+c.flow+'/runs/'+name+'?api-version=2016-11-01';
  const response=await request.req.request({method:'GET',url,headers:{Authorization:'Bearer '+token.accessToken,Accept:'application/json'},family:4,maxRedirects:0,timeout:30000,signal:AbortSignal.timeout(30000)});
  const data=typeof response.data==='string'?JSON.parse(response.data):response.data;
  return {id:data.id,name:data.name,properties:{status:data.properties?.status,endTime:data.properties?.endTime}};
 };
 const validate=async payload=>{
  const python=path.resolve('.venv/bin/python');
  const result=spawnSync(python,['-m','scripts.ppg_rss_resume_preflight'],{input:JSON.stringify(payload),encoding:'utf8',maxBuffer:9*1024*1024,timeout:30000});
  if(result.status!==0){let detail;try{detail=JSON.parse(result.stderr)}catch{};const allowed=new Set(['native run target or origin differs','original run is not confirmed terminal','terminal time must precede native observation','fresh exact-target run read required','RSS recovery record conflicts with expected payload or owner','claim native pins or byte length differ','claim native identity or version changed during read']);throw Error(allowed.has(detail?.reason)?'LOCAL_HOLD_'+detail.reason.replaceAll(' ','_'):'LOCAL_RESUME_VALIDATION_HELD');}return JSON.parse(result.stdout);
 };
 const proof=await inspectResume({config:c,origin,snapshotKey,readRun,readClaim,validate});
 fs.writeFileSync(output,JSON.stringify(proof,null,2)+'\n',{flag:'wx',mode:0o600});
 console.log(JSON.stringify(proof));
}
if(process.argv[1]&&pathToFileURL(path.resolve(process.argv[1])).href===import.meta.url)main().catch(e=>{const safe=new Set(['CLAIM_ABSENT_HOLD','SAVED_CLIENT_MISMATCH','UNIQUE_SAVED_ACCOUNT_REQUIRED','SHAREPOINT_ACCOUNT_NOT_FOUND','UNEXPIRED_MANAGEMENT_TOKEN_REQUIRED','LOCAL_RESUME_VALIDATION_HELD','UNSAFE_ORIGIN_OR_KEY']);console.error(safe.has(e.message)||e.message.startsWith('LOCAL_HOLD_')?e.message:'RSS_RESUME_READ_HELD');process.exitCode=1;});

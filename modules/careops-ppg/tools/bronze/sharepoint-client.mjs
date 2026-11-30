// SPDX-License-Identifier: Apache-2.0
// Same-client, exact-identity transport. No interactive auth or mutation retries.
import fs from 'node:fs';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
import {createHash,randomUUID} from 'node:crypto';
import {validateRenewalIdentity} from '../lifecycle/validate_renewal_identity.mjs';
import {withSdkInitialization} from './sdk-init-lock.mjs';
export const sha=bytes=>createHash('sha256').update(bytes).digest('hex');
// The first ordered page establishes the high watermark. Following its
// continuation would enumerate the entire List one item at a time.
export async function readMaximumListId(native, itemsPath, errorCode) {
 const page = await native.get(itemsPath+'?$select=ID&$orderby=ID desc&$top=1');
 const rows = page?.value;
 if (!Array.isArray(rows) || rows.length > 1) throw Error(errorCode);
 if (!rows.length) return 0;
 const id = rows[0]?.ID;
 if (!Number.isSafeInteger(id) || id < 1 || id > 2147483647) throw Error(errorCode);
 return id;
}
export const quote=s=>String(s).replaceAll("'","''");
export function rulesCollection(response){
 if(Array.isArray(response))return response;
 const keys=response&&typeof response==='object'?['value','GetAllRules'].filter(k=>Object.hasOwn(response,k)):[];
 if(keys.length!==1||!Array.isArray(response[keys[0]]))throw Error('NOTIFICATION_RULES_RESPONSE_UNKNOWN');
 return response[keys[0]];
}
const canonical=value=>Array.isArray(value)?value.map(canonical):value&&typeof value==='object'?Object.fromEntries(Object.keys(value).sort().map(k=>[k,canonical(value[k])])):value;
export const subscriptionFingerprint=s=>sha(Buffer.from(JSON.stringify(canonical({notificationUrl:s.notificationUrl,clientState:s.clientState,resource:s.resource,resourceData:s.resourceData,scenarios:s.scenarios}))));
// Expired native subscriptions cannot receive new events. Retain them unchanged;
// malformed/missing expiry stays active/unknown and must still fail closed.
export function activeSubscriptions(subscriptions,now=Date.now()){
 return subscriptions.filter(s=>{
  const value=s.expirationDateTime;
  if(typeof value!=='string'||!/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d{1,7})?Z$/.test(value))return true;
  const expiry=Date.parse(value);return !Number.isFinite(expiry)||expiry>=now-300000;
 });
}
export async function connect(binding){
 const c=JSON.parse(fs.readFileSync(binding.sourceConfig));
 const site=new URL(c.siteUrl),api=c.siteUrl+'/_api/';
 const [{default:auth},{default:request}]=await Promise.all(['Auth.js','request.js'].map(n=>import(pathToFileURL(path.join(c.sdkDirectory,n)))));
 const quiet={log:async()=>{},logToStderr:async()=>{}};request.logger=quiet;request.debug=false;
 await auth.restoreAuth();
 if(auth.connection.name!==c.connectionName||auth.connection.appId!==c.identity.appId||auth.connection.tenant!==c.identity.tenantId||auth.connection.authType!=='browser')throw Error('SAVED_CLIENT_MISMATCH');
 const app=await withSdkInitialization(()=>auth.getPublicClient(quiet,false));
 const accounts=(await app.getTokenCache().getAllAccounts()).filter(a=>a.localAccountId?.toLowerCase()===c.identity.objectId.toLowerCase()&&a.tenantId?.toLowerCase()===c.identity.tenantId.toLowerCase()&&a.username?.toLowerCase()===c.identity.username.toLowerCase());
 if(accounts.length!==1)throw Error('EXACT_ACCOUNT_REQUIRED');
 let token;
 async function bearer(){
  if(!token||new Date(token.expiresOn).getTime()<Date.now()+90000){
   token=await app.acquireTokenSilent({account:accounts[0],scopes:[site.origin+'/.default'],forceRefresh:false});
   validateRenewalIdentity(token,c.identity);
   if(!token.accessToken||new Date(token.expiresOn).getTime()<Date.now()+60000)throw Error('TOKEN_EXPIRED');
  }return token.accessToken;
 }
 fs.mkdirSync(binding.journal,{recursive:true,mode:0o700});
 async function req(method,route,data,{binary=false,headers={},schemaTitle}={}){
  const u=new URL(route,api+'web/');
  if(u.origin!==site.origin||!u.href.startsWith(api))throw Error('OUTSIDE_BOUND_SITE');
  if(method!=='GET'){
   const ids=Object.values(binding.objects??{}).map(x=>x.id.toLowerCase());
   const list=u.pathname.match(/lists\(guid'([a-f0-9-]+)'\)/i);
   const folder=binding.objects?.files?.path;
   const fileWrite=folder&&decodeURIComponent(u.pathname).includes(folder)&&/Files\/AddUsingPath|folders\/AddUsingPath/i.test(u.pathname);
   const allowedSchema=u.pathname.endsWith('/web/lists')&&binding.titles.includes(schemaTitle)&&data?.Title===schemaTitle;
   const batch=u.pathname===new URL(api+'$batch').pathname;
   const rules=list&&ids.includes(list[1].toLowerCase())&&u.pathname.endsWith('/GetAllRules()');
   if(!allowedSchema&&!fileWrite&&!batch&&!(list&&ids.includes(list[1].toLowerCase()))&&!rules)throw Error('OUTSIDE_OWNED_MUTATION_SCOPE');
   if(batch){
    const matches=[...String(data).matchAll(/lists\(guid'([^']+)'\)/g)];
    if(!matches.length||matches.some(m=>!ids.includes(m[1].toLowerCase())))throw Error('BATCH_SCOPE');
   }
  }
  const authorization='Bearer '+await bearer();
  let journal;
  if(method!=='GET'){
   journal=path.join(binding.journal,Date.now()+'-'+randomUUID()+'.json');
   const bytes=Buffer.isBuffer(data)?data:Buffer.from(typeof data==='string'?data:JSON.stringify(data??null));
   const fd=fs.openSync(journal,'wx',0o600);
   fs.writeSync(fd,JSON.stringify({at:new Date().toISOString(),method,route,sha256:sha(bytes),phase:'sent',attempts:1}));fs.fsyncSync(fd);fs.closeSync(fd);
  }
  try{
   const r=await request.req.request({method,url:u.href,data,headers:{Authorization:authorization,Accept:binary?'application/octet-stream':'application/json;odata=nometadata',...(data?{'Content-Type':Buffer.isBuffer(data)?'application/octet-stream':'application/json;odata=nometadata'}:{}),...headers},family:4,maxRedirects:0,timeout:60000,signal:AbortSignal.timeout(60000),responseType:binary?'arraybuffer':'json',maxContentLength:128*1024*1024,maxBodyLength:128*1024*1024});
   if(journal)fs.writeFileSync(journal+'.result',JSON.stringify({completed:true,status:r.status,at:new Date().toISOString()}),{flag:'wx',mode:0o600});
   return binary?Buffer.from(r.data):typeof r.data==='string'?(r.data?r.data:null):r.data;
  }catch(e){
   const err={status:e.response?.status??null,code:e.code??null,retryAfter:e.response?.headers?.['retry-after']??null,message:e.response?.data?.error?.message??null};
   if(journal)fs.writeFileSync(journal+'.error',JSON.stringify(err),{flag:'wx',mode:0o600});
   const error=Error('HTTP_'+(err.status??err.code??'UNKNOWN'));error.details=err;throw error;
  }
 }
 const get=(r,options)=>req('GET',r,undefined,options);
 async function all(route){const out=[],seen=new Set();while(route){if(seen.has(route)||seen.size>=1000)throw Error('PAGINATION');seen.add(route);const r=await get(route);if(!Array.isArray(r.value))throw Error('COLLECTION');out.push(...r.value);route=r['@odata.nextLink']??r['odata.nextLink']??null;if(route)await new Promise(resolve=>setTimeout(resolve,500));}return out;}
 const user=await get('currentuser?$select=Email,IsSiteAdmin');
 if(user.Email?.toLowerCase()!==c.identity.username.toLowerCase()||user.IsSiteAdmin!==true)throw Error('OWNER_MISMATCH');
 return {c,binding,get,all,req,async effects(id){
  const rules=await req('POST',"lists(guid'"+id+"')/GetAllRules()",{includeQuicksteps:true,includeAutomaticRules:true});
  const subscriptions=await all("lists(guid'"+id+"')/subscriptions");
  const alerts=await all('alerts?$select=ID,ListID');
  const rr=rulesCollection(rules);
  const allowed=binding.allowedSubscriptionFingerprints?.[id]??[];
  const active=activeSubscriptions(subscriptions);
  if(!Array.isArray(rr)||rr.length||active.some(s=>!s.notificationUrl||!allowed.includes(subscriptionFingerprint(s))))throw Error('NOTIFICATION_EFFECTS_PRESENT_OR_UNKNOWN');
  if(alerts.some(a=>a.ListID?.toLowerCase()===id.toLowerCase()))throw Error('OWNER_ALERT_PRESENT');
  return {rules:0,ownedFlowSubscriptions:active.length,expiredSubscriptions:subscriptions.length-active.length,alerts:0};
 }};
}

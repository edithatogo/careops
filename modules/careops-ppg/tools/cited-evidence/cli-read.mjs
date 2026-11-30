/* Same-client, silent-only CLI SDK reads for the bounded evidence CLI. */
import fs from 'node:fs';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
import {validateRenewalIdentity} from '../lifecycle/validate_renewal_identity.mjs';
export const qualifiedSdkVersion='12.0.0-beta.f682e10';
export function checkedReadUrl(siteUrl,url){
 const site=new URL(siteUrl),target=new URL(url);
 if(site.protocol!=='https:'||!site.hostname.endsWith('.sharepoint.com')||site.username||site.password||site.search||site.hash||!/^\/(sites|teams)\/[^/]+$/.test(site.pathname)||target.origin!==site.origin||target.username||target.password||target.hash||!target.pathname.startsWith(site.pathname+'/_api/'))throw Error('EXACT_READ_SCOPE_REQUIRED');
 return target.href;
}
export async function connectEvidenceReader(config,{auth,request}){
 const expected=config.identity;
 checkedReadUrl(config.siteUrl,config.siteUrl+'/_api/web/currentuser');
 if(!expected?.objectId||!config.connectionName)throw Error('EXACT_PRIVATE_IDENTITY_REQUIRED');
 request.logger={log:async()=>{},logToStderr:async()=>{}};request.debug=false;
 await auth.restoreAuth();
 if(auth.connection.name!==config.connectionName||auth.connection.appId!==expected.appId||auth.connection.tenant!==expected.tenantId||auth.connection.authType!=='browser')throw Error('SAVED_CLIENT_BINDING_MISMATCH');
 const client=await auth.getPublicClient(request.logger,false),accounts=await client.getTokenCache().getAllAccounts();
 const matches=accounts.filter(a=>a.localAccountId?.toLowerCase()===expected.objectId.toLowerCase()&&a.tenantId?.toLowerCase()===expected.tenantId.toLowerCase()&&a.username?.toLowerCase()===expected.username.toLowerCase());
 if(matches.length!==1)throw Error('SAVED_ACCOUNT_MISMATCH');
 const token=await client.acquireTokenSilent({account:matches[0],scopes:[new URL(config.siteUrl).origin+'/.default'],forceRefresh:false});
 validateRenewalIdentity(token,expected);
 if(!token.accessToken||new Date(token.expiresOn).getTime()<Date.now()+60000)throw Error('UNEXPIRED_SAME_CLIENT_TOKEN_REQUIRED');
 async function get(url,{binary=false}={}){
  const r=await request.req.request({url:checkedReadUrl(config.siteUrl,url),method:'GET',headers:{Authorization:'Bearer '+token.accessToken,Accept:binary?'application/octet-stream':'application/json;odata=nometadata'},maxRedirects:0,timeout:30000,responseType:'arraybuffer',maxContentLength:2000000,maxBodyLength:0});
  if(r.status!==200)throw Object.assign(Error('NATIVE_READ_STATUS'),{status:r.status});
  return Buffer.from(r.data);
 }
 const who=JSON.parse((await get(config.siteUrl+'/_api/web/currentuser?$select=Email')).toString('utf8'));const identity=who.d??who;
 if(identity.Email?.toLowerCase()!==expected.username.toLowerCase())throw Error('EXACT_TARGET_ACCOUNT_MISMATCH');
 return Object.freeze({get});
}
async function main(){
 try{
  if(process.argv.length!==2)throw Error('READ_INPUT_ON_STDIN_REQUIRED');
  const raw=fs.readFileSync(0,'utf8');if(Buffer.byteLength(raw)>65536)throw Error('READ_INPUT_LIMIT');
  const input=JSON.parse(raw),config=input.config;
  checkedReadUrl(config.siteUrl,input.url);
  if(typeof input.output!=='string'||!path.isAbsolute(input.output)||typeof input.binary!=='boolean'||typeof config.sdkDirectory!=='string'||!path.isAbsolute(config.sdkDirectory))throw Error('EXPLICIT_READ_INPUT_REQUIRED');
  const sdk=fs.realpathSync(config.sdkDirectory),pkg=JSON.parse(fs.readFileSync(path.join(sdk,'../package.json'),'utf8'));
  if(pkg.name!=='@pnp/cli-microsoft365'||pkg.version!==qualifiedSdkVersion)throw Error('SDK_VERSION_UNQUALIFIED');
  const [{default:auth},{default:request}]=await Promise.all(['Auth.js','request.js'].map(name=>import(pathToFileURL(path.join(sdk,name)))));
  const reader=await connectEvidenceReader(config,{auth,request}),bytes=await reader.get(input.url,{binary:input.binary});
  fs.writeFileSync(input.output,bytes,{flag:'wx',mode:0o600});
  console.log(JSON.stringify({status:200,bytes:bytes.length,identityVerified:true,sdkVersion:pkg.version,nativeWrites:0}));
 }catch(error){
  const status=error.response?.status??error.status??null;
  // Never emit native error bodies, request headers, tokens, titles or snippets.
  const known=new Set(['SAVED_CLIENT_BINDING_MISMATCH','SAVED_ACCOUNT_MISMATCH','EXACT_TARGET_ACCOUNT_MISMATCH','SDK_VERSION_UNQUALIFIED','UNEXPIRED_SAME_CLIENT_TOKEN_REQUIRED','SDKPrincipalUnverified','SDKTenantUnverified','SDKClientMismatch','SDKObjectIdentityUnverified']);
  const reason=error.name==='CachePersistenceError'?'saved_client_cache_unavailable':known.has(error.message)?error.message:['ETIMEDOUT','ECONNABORTED','ENOTFOUND','ERR_NETWORK'].includes(error.code)?'native_transport_unavailable':'qualified_native_read_failed';
  console.log(JSON.stringify({status:Number.isInteger(status)?status:null,reason,nativeWrites:0}));process.exitCode=1;
 }
}
if(process.argv[1]&&path.resolve(process.argv[1])===path.resolve(new URL(import.meta.url).pathname))await main();

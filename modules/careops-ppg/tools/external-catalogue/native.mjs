/* Bounded CLI adapter. Existing M365 SDK/session; no credential/profile changes. */
import fs from 'node:fs';
import path from 'node:path';
import {pathToFileURL,fileURLToPath} from 'node:url';
import {validateRenewalIdentity} from '../lifecycle/validate_renewal_identity.mjs';
import {fields,persist,difference} from './records.mjs';

// Enforce the native-write hold on the saved-session transport as well as the
// CLI. Injected fixture clients are separate and do not grant native authority.
export async function readOnlyRequest(request,options) {
 if (options?.method !== 'GET') throw Error('NATIVE_WRITE_QUALIFICATION_REQUIRED');
 return request.request(options);
}

export async function connect(config) {
 const site=new URL(config.siteUrl),expected=config.identity;
 if(site.protocol!=='https:'||!site.hostname.endsWith('.sharepoint.com')||site.username||site.password||site.search||site.hash||!/^\/(teams|sites)\/[^/]+$/.test(site.pathname)||!expected?.objectId||!config.connectionName)throw Error('EXACT_PRIVATE_BINDING_REQUIRED');
 const sdk=path.resolve(config.sdkDirectory);
 const [{default:auth},{default:request}]=await Promise.all(['Auth.js','request.js'].map(f=>import(pathToFileURL(path.join(sdk,f)))));
 request.logger={log:async()=>{},logToStderr:async()=>{}};request.debug=false;
 await auth.restoreAuth();
 if(auth.connection.name!==config.connectionName||auth.connection.appId!==expected.appId||auth.connection.tenant!==expected.tenantId)throw Error('SAVED_CLIENT_MISMATCH');
 const app=await auth.getPublicClient(request.logger,false),accounts=await app.getTokenCache().getAllAccounts();
 const matches=accounts.filter(a=>a.localAccountId?.toLowerCase()===expected.objectId.toLowerCase()&&a.tenantId?.toLowerCase()===expected.tenantId.toLowerCase()&&a.username?.toLowerCase()===expected.username.toLowerCase());
 if(matches.length!==1)throw Error('UNIQUE_SAVED_ACCOUNT_REQUIRED');
 const token=await app.acquireTokenSilent({account:matches[0],scopes:[site.origin+'/.default'],forceRefresh:false});
 validateRenewalIdentity(token,expected);
 if(!token.accessToken||new Date(token.expiresOn).getTime()<Date.now()+60000)throw Error('UNEXPIRED_SAME_CLIENT_TOKEN_REQUIRED');
 const base=site.href+'/_api/web/';
 async function call(method,relative,data) {
  const url=new URL(relative,base);
  if(url.origin!==site.origin||!url.pathname.startsWith(site.pathname+'/_api/web/'))throw Error('BOUND_NATIVE_ROUTE_REQUIRED');
  // Direct Axios instance: no CLI execute() retry wrapper or redirect replay.
  const result=await readOnlyRequest(request.req,{method,url:url.href,data,
   headers:{Authorization:'Bearer '+token.accessToken,Accept:'application/json;odata=nometadata',...(data?{'Content-Type':'application/json;odata=nometadata'}:{})},
   family:4,maxRedirects:0,timeout:30000,signal:AbortSignal.timeout(30000),responseType:'json',maxContentLength:16*1024*1024,maxBodyLength:16*1024*1024});
  return result.data;
 }
 async function readBinary(relative) {
  const url=new URL(relative,base);
  if(url.origin!==site.origin||!url.pathname.startsWith(site.pathname+'/_api/web/')||url.search||url.hash)throw Error('BOUND_NATIVE_ROUTE_REQUIRED');
  const result=await readOnlyRequest(request.req,{method:'GET',url:url.href,
   headers:{Authorization:'Bearer '+token.accessToken,Accept:'application/octet-stream'},
   family:4,maxRedirects:0,timeout:30000,signal:AbortSignal.timeout(30000),
   responseType:'arraybuffer',maxContentLength:32*1024*1024,maxBodyLength:32*1024*1024});
  return Buffer.from(result.data);
 }
 async function all(route) {
  const result=[],seen=new Set();let next=route;
  while(next){if(seen.has(next)||seen.size>=100)throw Error('INCOMPLETE_NATIVE_PAGINATION');seen.add(next);const r=await call('GET',next);if(!Array.isArray(r.value))throw Error('EXPECTED_NATIVE_COLLECTION');result.push(...r.value);next=r['odata.nextLink']||r['@odata.nextLink']||null;}
  return result;
 }
 return {call,all,readBinary};
}

export async function bootstrap(client,journal,title='PPG External Publications') {
 if(!['PPG External Publications','PPG External Publications Recovery'].includes(title))throw Error('BOUNDED_CATALOGUE_TARGET_REQUIRED');
 let rows=(await client.all('lists?$select=Id,Title,EnableVersioning')).filter(r=>r.Title===title);
 if(rows.length>1)throw Error('AMBIGUOUS_CATALOGUE');
 if(!rows.length){await journal({phase:'list-intent',title});const saved=await client.call('POST','lists',{Title:title,Description:'External publication, edition, source capture and reference provenance. Proposed records do not establish clinical applicability.',BaseTemplate:100,EnableVersioning:true});rows=[saved];await journal({phase:'list-created',id:saved.Id});}
 const list=rows[0];if(!list.EnableVersioning)throw Error('VERSION_HISTORY_REQUIRED');
 const route="lists(guid'"+list.Id+"')";
 const present=await client.all(route+'/fields?$select=InternalName,TypeAsString,Required,Indexed,EnforceUniqueValues');
 for(const name of fields.filter(n=>n!=='Title')) {
  const type=['RecordJSON','OfficialURL','EvidenceURL','RelatedRecordsURL'].includes(name)?'Note':'Text',required=['RecordKey','RecordKind','RecordJSON','PayloadSHA256','ReviewState'].includes(name);
  const match=present.filter(f=>f.InternalName===name);if(match.length>1)throw Error('AMBIGUOUS_FIELD');
  if(!match.length){
   const unique=name==='RecordKey',indexed=['RecordKey','RecordKind','PublicationKey','EditionKey','ReferringDocumentUID','Issuer','SourceStatus','SourceRole','TrancheKey','ReviewState'].includes(name);
   const xml=`<Field Type="${type}" Name="${name}" StaticName="${name}" DisplayName="${name}" Required="${required?'TRUE':'FALSE'}" Indexed="${indexed?'TRUE':'FALSE'}" EnforceUniqueValues="${unique?'TRUE':'FALSE'}"${type==='Note'?' RichText="FALSE" AppendOnly="FALSE"':''}></Field>`;
   await journal({phase:'field-intent',name});await client.call('POST',route+'/fields/createfieldasxml',{parameters:{SchemaXml:xml,Options:8}});
  } else if(match[0].TypeAsString!==type||match[0].Required!==required)throw Error('PRESERVE_EXISTING_SCHEMA_DRIFT');
 }
 const verified=await client.all(route+'/fields?$select=InternalName,TypeAsString,Required,Indexed,EnforceUniqueValues');
 for(const name of fields.filter(n=>n!=='Title')){const f=verified.find(f=>f.InternalName===name);if(!f||f.TypeAsString!==(['RecordJSON','OfficialURL','EvidenceURL','RelatedRecordsURL'].includes(name)?'Note':'Text')||(name==='RecordKey'&&(!f.Indexed||!f.EnforceUniqueValues))||(name==='ReferringDocumentUID'&&!f.Indexed))throw Error('SCHEMA_READBACK_MISMATCH');}
 await journal({phase:'schema-verified',listId:list.Id});return {listId:list.Id,route};
}

export async function provisionViews(client,listId,journal) {
 const route="lists(guid'"+listId+"')",result=[];
 const viewFields=['LinkTitle','RecordKind','Issuer','SourceStatus','SourceRole','ReviewState','OfficialURL','EvidenceURL','RelatedRecordsURL','PublicationKey','EditionKey','ReferringDocumentUID'];
 const desired=[['Publication catalogue','Publication'],['Exact editions','Edition'],['Retained source captures','Capture'],['Reference occurrences','Reference'],['Reference resolutions','Resolution'],['Source inventory and gaps','Collection']];
 const before=await client.all(route+'/views?$select=Id,Title,ViewQuery');
 for(const [title,kind] of desired){
  // Use the exact native empty-element spelling observed on readback.
  const query=`<Where><Eq><FieldRef Name="RecordKind" /><Value Type="Text">${kind}</Value></Eq></Where><OrderBy><FieldRef Name="Title" /></OrderBy>`;
  const matches=before.filter(v=>v.Title===title);if(matches.length>1)throw Error('AMBIGUOUS_NATIVE_VIEW');
  if(matches.length&&matches[0].ViewQuery!==query)throw Error('PRESERVE_CHANGED_VIEW');
  if(!matches.length){await journal({phase:'view-intent',title});await client.call('POST',route+'/views/add',{parameters:{Title:title,ViewFields:viewFields,Query:query,PersonalView:false,SetAsDefaultView:false,Paged:true,RowLimit:100}});}
  const checks=(await client.all(route+'/views?$select=Id,Title,ViewQuery,ServerRelativeUrl,RowLimit,Paged,DefaultView,PersonalView')).filter(v=>v.Title===title);
  if(checks.length!==1||checks[0].ViewQuery!==query||checks[0].RowLimit!==100||checks[0].Paged!==true||checks[0].DefaultView!==false||checks[0].PersonalView!==false)throw Error('VIEW_READBACK_MISMATCH');
  const actualFields=await client.call('GET',route+"/views(guid'"+checks[0].Id+"')/ViewFields");
  const reviewFields=[...viewFields,'RecordJSON'];
  const expectedFields=JSON.stringify(actualFields.Items)===JSON.stringify(reviewFields)?reviewFields:viewFields;
  const legacyFields=viewFields.filter(name=>name!=='ReferringDocumentUID');
  if(JSON.stringify(actualFields.Items)===JSON.stringify(legacyFields)){
   await journal({phase:'view-field-intent',title,name:'ReferringDocumentUID'});
   await client.call('POST',route+"/views(guid'"+checks[0].Id+"')/ViewFields/AddViewField('ReferringDocumentUID')");
  } else if(JSON.stringify(actualFields.Items)!==JSON.stringify(expectedFields))throw Error('VIEW_FIELD_READBACK_MISMATCH');
  const finalFields=await client.call('GET',route+"/views(guid'"+checks[0].Id+"')/ViewFields");
  if(JSON.stringify(finalFields.Items)!==JSON.stringify(expectedFields))throw Error('VIEW_FIELD_READBACK_MISMATCH');
  result.push(checks[0]);await journal({phase:'view-verified',title,id:checks[0].Id});
 }
 return result;
}

export async function resolveNavigationViews(client,config) {
 const idPattern=/^[a-f0-9-]{36}$/i;
 if(!idPattern.test(config.listId||''))throw Error('EXACT_EXTERNAL_LIST_BINDING_REQUIRED');
 const own=(await client.all("lists(guid'"+config.listId+"')/views?$select=Id,Title")).filter(v=>v.Title==='All Items');
 const localViews=await client.all("lists/getbytitle('PPG Catalogue')/views?$select=Id,Title,ViewQuery");
 const local=localViews.filter(v=>v.Title==='Relationship assessment context');
 if(own.length!==1||local.length!==1||!idPattern.test(own[0].Id)||!idPattern.test(local[0].Id))throw Error('EXACT_NAVIGATION_VIEWS_REQUIRED');
 const localFields=await client.call('GET',"lists/getbytitle('PPG Catalogue')/views(guid'"+local[0].Id+"')/ViewFields");
 if(!localFields.Items?.includes('DocumentUID')||/<Where(?:\s|>)/i.test(local[0].ViewQuery||''))throw Error('LOCAL_NAVIGATION_CONTEXT_REQUIRED');
 const legacy=localViews.filter(v=>v.Title==='All Items');
 if(legacy.length!==1||!idPattern.test(legacy[0].Id))throw Error('EXACT_NAVIGATION_VIEWS_REQUIRED');
 return {externalViewId:own[0].Id,localViewId:local[0].Id,legacyLocalViewId:legacy[0].Id};
}

export async function configureLinks(client,listId,journal,navigation=null) {
 const route="lists(guid'"+listId+"')";
 if(navigation&&![navigation.externalViewId,navigation.localViewId,...(navigation.legacyLocalViewId?[navigation.legacyLocalViewId]:[])].every(v=>/^[a-f0-9-]{36}$/i.test(v||'')))throw Error('EXACT_NAVIGATION_VIEWS_REQUIRED');
 for(const [name,label] of [['OfficialURL','Official source'],['EvidenceURL','Retained original'],['RelatedRecordsURL','Related records']]) {
  const path=route+"/fields/getbyinternalnameortitle('"+name+"')";
  const legacy=JSON.stringify({elmType:'div',children:[{elmType:'a',attributes:{href:'@currentField',target:'_blank',rel:'noopener noreferrer'},style:{display:"=if(@currentField == '', 'none', 'inline')"},txtContent:label},{elmType:'span',style:{display:"=if(@currentField == '', 'inline', 'none')"},txtContent:'None recorded'}]});
  const oldEvidence=JSON.stringify({elmType:'div',children:[{elmType:'a',attributes:{href:"=if(@currentField == '', [$RelatedRecordsURL], @currentField)",target:'_blank',rel:'noopener noreferrer'},style:{display:"=if(@currentField == '' && [$RelatedRecordsURL] == '', 'none', 'inline')"},txtContent:"=if(@currentField == '', 'Related evidence', 'Retained original')"},{elmType:'span',style:{display:"=if(@currentField == '' && [$RelatedRecordsURL] == '', 'inline', 'none')"},txtContent:'No capture linked on this row'}]});
  const currentEvidence=JSON.stringify({elmType:'div',children:[{elmType:'a',attributes:{href:"=if(@currentField == '', [$RelatedRecordsURL], @currentField)",target:'_blank',rel:'noopener noreferrer'},style:{display:"=if(@currentField == '' && [$RelatedRecordsURL] == '', 'none', 'inline')"},txtContent:"=if([$RecordKind] == 'Reference', 'Referring PPG', if(@currentField == '', 'Related evidence', 'Retained original'))"},{elmType:'span',style:{display:"=if(@currentField == '' && [$RelatedRecordsURL] == '', 'inline', 'none')"},txtContent:'No capture linked on this row'}]});
  const unresolved=JSON.stringify({elmType:'div',children:[{elmType:'a',attributes:{href:'@currentField',target:'_blank',rel:'noopener noreferrer'},style:{display:"=if(@currentField == '', 'none', 'inline')"},txtContent:'Related records'},{elmType:'span',style:{display:"=if(@currentField == '', 'inline', 'none')"},txtContent:"=if([$RecordKind] == 'Reference' && [$ReviewState] == 'Proposed', 'Unresolved — no linked target', if([$RecordKind] == 'Resolution' && [$ReviewState] == 'Proposed', 'Unresolved — no linked target', 'None recorded'))"}]});
  const unresolvedV1=JSON.stringify({elmType:'div',children:[{elmType:'a',attributes:{href:'@currentField',target:'_blank',rel:'noopener noreferrer'},style:{display:"=if(@currentField == '', 'none', 'inline')"},txtContent:'Related records'},{elmType:'span',style:{display:"=if(@currentField == '', 'inline', 'none')"},txtContent:"=if(([$RecordKind] == 'Reference' || [$RecordKind] == 'Resolution') && [$ReviewState] == 'Proposed', 'Unresolved — no linked target', 'None recorded')"}]});
  const unpinned=name==='EvidenceURL'?JSON.stringify({elmType:'div',children:[{elmType:'a',attributes:{href:"=if(@currentField == '', [$RelatedRecordsURL], @currentField)",target:'_blank',rel:'noopener noreferrer'},style:{display:"=if(@currentField == '' && [$RelatedRecordsURL] == '', 'none', 'inline')"},txtContent:"=if([$RecordKind] == 'Reference' || [$RecordKind] == 'Resolution', 'Referring PPG', if(@currentField == '', 'Related evidence', 'Retained original'))"},{elmType:'span',style:{display:"=if(@currentField == '' && [$RelatedRecordsURL] == '', 'inline', 'none')"},txtContent:'No capture linked on this row'}]}):name==='RelatedRecordsURL'?unresolved:legacy;
  const parsed=JSON.parse(unpinned);
  if(navigation&&name==='RelatedRecordsURL')parsed.children[0].attributes.href="=@currentField + '&viewid="+navigation.externalViewId+"'";
  if(navigation&&name==='EvidenceURL')parsed.children[0].attributes.href="=if(@currentField == '', [$RelatedRecordsURL] + '&viewid="+navigation.externalViewId+"', if([$RecordKind] == 'Reference' || [$RecordKind] == 'Resolution', @currentField + '&viewid="+navigation.localViewId+"', @currentField))";
  const formatter=JSON.stringify(parsed);
  const oldPinned=JSON.parse(unpinned);
  if(navigation?.legacyLocalViewId&&name==='EvidenceURL')oldPinned.children[0].attributes.href="=if(@currentField == '', [$RelatedRecordsURL] + '&viewid="+navigation.externalViewId+"', if([$RecordKind] == 'Reference' || [$RecordKind] == 'Resolution', @currentField + '&viewid="+navigation.legacyLocalViewId+"', @currentField))";
  const before=await client.call('GET',path+'?$select=CustomFormatter');
  if(before.CustomFormatter&&![legacy,oldEvidence,currentEvidence,unresolvedV1,unresolved,unpinned,formatter,JSON.stringify(oldPinned)].includes(before.CustomFormatter))throw Error('PRESERVE_CHANGED_COLUMN_FORMATTER');
  if(before.CustomFormatter!==formatter){await journal({phase:'formatter-intent',name,preimage:before.CustomFormatter});await client.call('PATCH',path,{CustomFormatter:formatter});}
  const after=await client.call('GET',path+'?$select=CustomFormatter');if(after.CustomFormatter!==formatter)throw Error('FORMATTER_READBACK_MISMATCH');
  await journal({phase:'formatter-verified',name});
 }
 const all=(await client.all(route+'/views?$select=Id,Title')).filter(v=>v.Title==='All Items');
 if(all.length!==1)throw Error('DEFAULT_VIEW_BINDING_DRIFT');
 const path=route+"/views(guid'"+all[0].Id+"')/ViewFields",before=await client.call('GET',path);
 const baseDesired=['LinkTitle','RecordKind','Issuer','SourceStatus','SourceRole','ReviewState','OfficialURL','EvidenceURL','RelatedRecordsURL','PublicationKey','EditionKey','ReferringDocumentUID'];
 const desired=JSON.stringify(before.Items)===JSON.stringify([...baseDesired,'RecordJSON'])?[...baseDesired,'RecordJSON']:baseDesired;
 const legacy=desired.filter(name=>name!=='ReferringDocumentUID');
 if(JSON.stringify(before.Items)===JSON.stringify(['LinkTitle'])){
  for(const name of desired.slice(1)){await journal({phase:'default-field-intent',name});await client.call('POST',path+"/AddViewField('"+name+"')");}
 } else if(JSON.stringify(before.Items)===JSON.stringify(legacy)){
  await journal({phase:'default-field-intent',name:'ReferringDocumentUID'});
  await client.call('POST',path+"/AddViewField('ReferringDocumentUID')");
 } else if(JSON.stringify(before.Items)!==JSON.stringify(desired)) {
  throw Error('PRESERVE_CHANGED_DEFAULT_VIEW_FIELDS');
 }
 const actual=await client.call('GET',path);if(JSON.stringify(actual.Items)!==JSON.stringify(desired))throw Error('DEFAULT_VIEW_READBACK_MISMATCH');
 return {linkColumnsVerified:3,defaultFieldsVerified:desired.length};
}

export async function configureReviewPresentation(client,listId,journal) {
 const route="lists(guid'"+listId+"')",field=route+"/fields/getbyinternalnameortitle('RecordJSON')";
 const contains=value=>({operator:'>=',operands:[{operator:'indexOf',operands:['@currentField',value]},0]});
 const fallback={operator:'?',operands:[contains('"occurrenceClass":"screening-candidate-not-confirmed-citation"'),
  'Unconfirmed citation candidate — unresolved','Open item for recorded provenance']};
 const legacyFormatter=JSON.stringify({elmType:'div',style:{'white-space':'normal'},txtContent:{operator:'?',operands:[
  contains('"versionConflict":true'),'Source version conflict — edition unverified',
  fallback ]}});
 const formatter=JSON.stringify({elmType:'div',style:{'white-space':'normal'},txtContent:{operator:'?',operands:[
  contains('"versionConflict":true'),'Source version conflict — edition unverified',
  {operator:'?',operands:[contains('"screenDisposition":"ambiguous_edition_assertion_requires_source_review"'),
   'Unconfirmed citation — ambiguous edition mention',
   {operator:'?',operands:[contains('"acquisitionState":"metadata only; original not located in this scope"'),
    'Original not located in this scope — metadata retained',fallback]}]} ]}});
 const expected=['LinkTitle','RecordKind','Issuer','SourceStatus','SourceRole','ReviewState','OfficialURL','EvidenceURL','RelatedRecordsURL','PublicationKey','EditionKey','ReferringDocumentUID'];
 const current=await client.call('GET',field+'?$select=InternalName,TypeAsString,CustomFormatter');
 if(current.InternalName!=='RecordJSON'||current.TypeAsString!=='Note'||current.CustomFormatter&&![legacyFormatter,formatter].includes(current.CustomFormatter))throw Error('PRESERVE_CHANGED_REVIEW_FORMATTER');
 const views=await client.all(route+'/views?$select=Id,Title,DefaultView');
 const chosen=views.filter(v=>v.DefaultView||v.Title==='Reference occurrences');
 if(views.filter(v=>v.DefaultView).length!==1||views.filter(v=>v.Title==='Reference occurrences').length!==1)throw Error('EXACT_REVIEW_VIEWS_REQUIRED');
 const planned=[];
 // Complete preflight before changing any presentation object.
 for(const view of chosen){
  const target=route+"/views(guid'"+view.Id+"')/ViewFields",before=await client.call('GET',target);
  if(JSON.stringify(before.Items)!==JSON.stringify(expected)&&JSON.stringify(before.Items)!==JSON.stringify([...expected,'RecordJSON']))throw Error('PRESERVE_CHANGED_REVIEW_VIEW');
  planned.push({view,target,before:before.Items});
 }
 await journal({phase:'review-presentation-preimage',formatter:current.CustomFormatter,views:planned.map(p=>({id:p.view.Id,title:p.view.Title,fields:p.before}))});
 let writes=0;
 const immediate=await client.call('GET',field+'?$select=InternalName,TypeAsString,CustomFormatter');
 if(immediate.CustomFormatter!==current.CustomFormatter)throw Error('REVIEW_FORMATTER_CHANGED_AFTER_PREFLIGHT');
 if(current.CustomFormatter!==formatter){await client.call('PATCH',field,{CustomFormatter:formatter});writes++;}
 const after=await client.call('GET',field+'?$select=InternalName,TypeAsString,CustomFormatter');
 if(after.CustomFormatter!==formatter)throw Error('REVIEW_FORMATTER_READBACK_MISMATCH');
 for(const p of planned){
  const now=await client.call('GET',p.target);
  if(JSON.stringify(now.Items)!==JSON.stringify(p.before))throw Error('REVIEW_VIEW_CHANGED_AFTER_PREFLIGHT');
  if(!now.Items.includes('RecordJSON')){await client.call('POST',p.target+"/AddViewField('RecordJSON')");writes++;}
  const check=await client.call('GET',p.target);
  if(JSON.stringify(check.Items)!==JSON.stringify([...expected,'RecordJSON']))throw Error('REVIEW_VIEW_READBACK_MISMATCH');
  await journal({phase:'review-view-verified',id:p.view.Id,title:p.view.Title,fields:check.Items});
 }
 const result={presentationWrites:writes,itemWrites:0,viewsVerified:chosen.length,formatter};
 await journal({phase:'review-presentation-verified',...result});return result;
}

export async function configureLocalCatalogueLinks(client,config,journal,navigation=null) {
 const listId=config.localCatalogueListId,externalListURL=config.nativeListURL;
 if(!/^[a-f0-9-]{36}$/i.test(listId||''))throw Error('EXACT_LOCAL_CATALOGUE_BINDING_REQUIRED');
 const external=new URL(externalListURL),site=new URL(config.siteUrl);
 if(external.origin!==site.origin||external.search||external.hash||!external.pathname.includes('/Lists/')||!external.pathname.endsWith('/AllItems.aspx'))throw Error('EXACT_EXTERNAL_REFERENCE_VIEW_REQUIRED');
 const route="lists(guid'"+listId+"')",identity=await client.call('GET',route+'?$select=Id,Title');
 if(identity.Id.toLowerCase()!==listId.toLowerCase()||identity.Title!=='PPG Catalogue')throw Error('LOCAL_CATALOGUE_IDENTITY_DRIFT');
 const path=route+"/fields/getbyinternalnameortitle('DocumentUID')",before=await client.call('GET',path+'?$select=TypeAsString,Indexed,EnforceUniqueValues,CustomFormatter');
 if(before.TypeAsString!=='Text'||before.Indexed!==true||before.EnforceUniqueValues!==true)throw Error('LOCAL_DOCUMENT_UID_FIELD_DRIFT');
 if(!before.CustomFormatter)throw Error('LOCAL_DOCUMENT_UID_FORMATTER_REQUIRED');
 let formatter;try{formatter=JSON.parse(before.CustomFormatter);}catch{throw Error('LOCAL_DOCUMENT_UID_FORMATTER_INVALID');}
 if(formatter.elmType!=='div'||!Array.isArray(formatter.children))throw Error('LOCAL_DOCUMENT_UID_FORMATTER_SHAPE_UNSUPPORTED');
 const marker='External standards references';
 const legacyHref="='"+externalListURL+"?FilterField1=ReferringDocumentUID&FilterValue1=' + @currentField";
 if(navigation&&!/^[a-f0-9-]{36}$/i.test(navigation.externalViewId||''))throw Error('EXACT_NAVIGATION_VIEWS_REQUIRED');
 const desiredHref=navigation?legacyHref+" + '&viewid="+navigation.externalViewId+"'":legacyHref;
 const prior=formatter.children.filter(x=>x?.txtContent===marker);
 if(prior.length>1)throw Error('AMBIGUOUS_EXTERNAL_REFERENCE_LINK');
 if(!prior.length){
  const next=structuredClone(formatter);
  next.children.push({elmType:'a',txtContent:marker,attributes:{href:desiredHref,target:'_blank',rel:'noopener noreferrer'}});
  const value=JSON.stringify(next);
  await journal({phase:'local-catalogue-link-intent',listId,field:'DocumentUID',marker});
  await client.call('PATCH',path,{CustomFormatter:value});
  const after=await client.call('GET',path+'?$select=TypeAsString,Indexed,EnforceUniqueValues,CustomFormatter');
  if(after.CustomFormatter!==value||after.TypeAsString!=='Text'||after.Indexed!==true||after.EnforceUniqueValues!==true)throw Error('LOCAL_CATALOGUE_LINK_READBACK_MISMATCH');
  await journal({phase:'local-catalogue-link-verified',listId,field:'DocumentUID',marker});
  return {listId,linkAdded:true,existingChildrenPreserved:formatter.children.length};
 }
 const href=prior[0].attributes?.href||'';
 if(!href.includes('FilterField1=ReferringDocumentUID')||!href.includes(externalListURL))throw Error('PRESERVE_CHANGED_EXTERNAL_REFERENCE_LINK');
 if(navigation&&href!==desiredHref){
  const expected={elmType:'a',txtContent:marker,attributes:{href:legacyHref,target:'_blank',rel:'noopener noreferrer'}};
  if(JSON.stringify(prior[0])!==JSON.stringify(expected))throw Error('PRESERVE_CHANGED_EXTERNAL_REFERENCE_LINK');
  const next=structuredClone(formatter),child=next.children.find(x=>x?.txtContent===marker);child.attributes.href=desiredHref;
  await journal({phase:'local-catalogue-view-pin-intent',listId,preimage:before.CustomFormatter});
  await client.call('PATCH',path,{CustomFormatter:JSON.stringify(next)});
  const after=await client.call('GET',path+'?$select=TypeAsString,Indexed,EnforceUniqueValues,CustomFormatter');
  if(after.CustomFormatter!==JSON.stringify(next)||after.TypeAsString!=='Text'||after.Indexed!==true||after.EnforceUniqueValues!==true)throw Error('LOCAL_CATALOGUE_LINK_READBACK_MISMATCH');
  await journal({phase:'local-catalogue-view-pin-verified',listId,viewId:navigation.externalViewId});
  return {listId,linkAdded:false,viewPinAdded:true,existingChildrenPreserved:formatter.children.length};
 }
 await journal({phase:'local-catalogue-link-verified',listId,field:'DocumentUID',marker,replay:true});
 return {listId,linkAdded:false,existingChildrenPreserved:formatter.children.length};
}

async function main() {
 const [mode,configPath,inputPath,outputPath,journalPath]=process.argv.slice(2);
 if(!['bootstrap','persist','export','views','plan','configure','local-links','review-presentation'].includes(mode)||!outputPath||!journalPath)throw Error('Usage: MODE PRIVATE_CONFIG INPUT NEW_OUTPUT NEW_JOURNAL');
 // Native writes remain disabled until exact notification effects and
 // conditional formatter/preimage behavior have been qualified for this target.
 if(!['plan','export'].includes(mode))throw Error('NATIVE_WRITE_QUALIFICATION_REQUIRED');
 if(fs.existsSync(outputPath))throw Error('NEW_OUTPUT_REQUIRED');
 const fd=fs.openSync(journalPath,'wx',0o600);
 const journal=async event=>{fs.writeSync(fd,JSON.stringify({at:new Date().toISOString(),...event})+'\n');fs.fsyncSync(fd);};
 try {
  const config=JSON.parse(fs.readFileSync(configPath)),client=await connect(config);
  if(mode==='bootstrap') {const binding=await bootstrap(client,journal,config.listTitle);fs.writeFileSync(outputPath,JSON.stringify(binding,null,2),{flag:'wx',mode:0o600});return;}
  if(mode==='local-links') {const result=await configureLocalCatalogueLinks(client,config,journal,await resolveNavigationViews(client,config));fs.writeFileSync(outputPath,JSON.stringify(result,null,2),{flag:'wx',mode:0o600});return;}
  if(!/^[a-f0-9-]{36}$/i.test(config.listId))throw Error('EXACT_LIST_BINDING_REQUIRED');
  const identity=await client.call('GET',"lists(guid'"+config.listId+"')?$select=Id,Title,EnableVersioning");
  if(identity.Title!==(config.listTitle||'PPG External Publications')||identity.EnableVersioning!==true)throw Error('NATIVE_CATALOGUE_IDENTITY_DRIFT');
  if(mode==='views'){const result=await provisionViews(client,config.listId,journal);fs.writeFileSync(outputPath,JSON.stringify(result,null,2),{flag:'wx',mode:0o600});return;}
  if(mode==='configure'){const result=await configureLinks(client,config.listId,journal,await resolveNavigationViews(client,config));fs.writeFileSync(outputPath,JSON.stringify(result,null,2),{flag:'wx',mode:0o600});return;}
  if(mode==='review-presentation'){const result=await configureReviewPresentation(client,config.listId,journal);fs.writeFileSync(outputPath,JSON.stringify(result,null,2),{flag:'wx',mode:0o600});return;}
  const route="lists(guid'"+config.listId+"')";
  const read=()=>client.all(route+'/items?$select=Id,'+fields.join(',')+'&$top=500');
  const rows=mode==='export'?null:JSON.parse(fs.readFileSync(inputPath));
  const result=mode==='export'?await read():mode==='plan'?difference(rows,await read(),config.siteUrl):await persist({rows,read,site:config.siteUrl,
    readOne:key=>client.all(route+'/items?$select=Id,'+fields.join(',')+'&$filter='+encodeURIComponent("RecordKey eq '"+key.replaceAll("'","''")+"'")+'&$top=2'),
    create:row=>client.call('POST',route+'/items',row),journal});
  fs.writeFileSync(outputPath,JSON.stringify(result,null,2),{flag:'wx',mode:0o600});
 } catch(error) {await journal({phase:'failed-or-uncertain',status:error.response?.status??null,message:error.message,response:error.response?.data??null});throw error;
 } finally {fs.closeSync(fd);}
}
if(process.argv[1]&&path.resolve(process.argv[1])===fileURLToPath(import.meta.url))main().catch(e=>{console.error(e.code||e.message);process.exitCode=1;});

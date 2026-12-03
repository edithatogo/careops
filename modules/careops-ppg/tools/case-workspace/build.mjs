// Copyright 2026 PPG Workbench contributors
// SPDX-License-Identifier: Apache-2.0
import {createHash} from 'node:crypto';
export const listWebPartId='f92bf067-bc19-489e-a556-7fe95f508720';
const id=s=>{const h=createHash('sha256').update(s).digest('hex');return `${h.slice(0,8)}-${h.slice(8,12)}-4${h.slice(13,16)}-a${h.slice(17,20)}-${h.slice(20,32)}`;};
export function buildPanels(site,snapshots){
 const url=new URL(site);if(url.protocol!=='https:'||!url.hostname.endsWith('.sharepoint.com')||url.search||url.hash)throw Error('EXACT_SITE_REQUIRED');
 const titles={cases:'Connected case selector',readiness:'Connected case history',assurance:'Connected case history',consultation:'Connected case history'};
 const selector=id('ppg-case-workspace-20261024:cases');
 return Object.entries(titles).map(([key,title])=>{
  const s=snapshots[key],views=s.views.filter(v=>v.Title===title),fields=s.fields.filter(f=>f.InternalName==='CaseUID');
  if(views.length!==1||fields.length!==1||fields[0].TypeAsString!=='Text')throw Error('QUALIFIED_CASE_BINDING_REQUIRED '+key);
  if(!views[0].ViewFields.Items.includes('CaseUID'))throw Error('CASE_KEY_MUST_BE_IN_VIEW '+key);
  // List web-part properties expect decoded server-relative paths, not URL-encoded links.
  const listUrl=decodeURIComponent(new URL(s.meta.DefaultViewUrl,url.origin).pathname).replace(/\/[^/]+\.aspx$/i,'').replace(/\/Forms$/i,'');
  if(!s.folder?.ServerRelativeUrl||s.folder.ServerRelativeUrl!==listUrl)throw Error('NATIVE_LIST_ROOT_MISMATCH');
  if(!listUrl.startsWith(url.pathname+'/'))throw Error('SAME_SITE_LIST_REQUIRED');
  const properties={isDocumentLibrary:false,selectedListId:s.meta.Id,selectedListUrl:listUrl,selectedViewId:views[0].Id,webpartHeightKey:2,hideCommandBar:true,hideSeeAllButton:false,webRelativeListUrl:listUrl.slice(url.pathname.length),listTitle:s.meta.Title};
  if(key!=='cases')Object.assign(properties,{showFilterByControl:true,selectedTargetFieldId:'CaseUID'});
  return {key,instanceId:key==='cases'?selector:id('ppg-case-workspace-20261024:'+key),title:key==='cases'?'Select a case':s.meta.Title,webPartId:listWebPartId,properties,dynamicDataPaths:key==='cases'?{}:{filterBy:`WebPart.${listWebPartId}.${selector}:selectedItems:CaseUID`},dynamicDataValues:key==='cases'?{filterBy:{}}:{}};
 });
}
export function simplifyForm(current,pageUrl){
 const form=structuredClone(current),sections=form.bodyJSONFormatter?.sections;
 if(!Array.isArray(sections))throw Error('EXISTING_GROUPED_FORM_REQUIRED');
 const fields=sections.flatMap(s=>s.fields);
 if(new Set(fields).size!==fields.length||!fields.includes('Next action')||!fields.includes('CaseUID'))throw Error('FORM_FIELDS_REQUIRE_RECONCILIATION');
 const first=['Title','CaseUID','Next action','Target date or condition'];
 if(first.some(f=>!fields.includes(f)))throw Error('FORM_FIELD_MAPPING_DRIFT');
 form.bodyJSONFormatter.sections=[{displayname:'1. Case and next action',fields:first},
 {displayname:'2. Source and working draft',fields:fields.filter(f=>['Linked documents','sourceBaselineRef','Evidence and draft','Attachments'].includes(f))},
 {displayname:'3. Proposed work and review recording',fields:fields.filter(f=>!first.includes(f)&&!['Linked documents','sourceBaselineRef','Evidence and draft','Attachments'].includes(f))}];
 form.headerJSONFormatter={elmType:'div',children:[{elmType:'div',style:{'font-size':'24px','font-weight':'600'},txtContent:"='Case workspace — ' + [$Title]"},{elmType:'p',txtContent:'Start with the recorded next action. Confirm the exact case and source version before recording a finding. Unknown roles, dates and review outcomes may remain unresolved.'}]};
 if(!form.footerJSONFormatter?.children)throw Error('PRESERVE_EXISTING_FOOTER_REQUIRED');
 const u=new URL(pageUrl);if(u.protocol!=='https:'||!u.hostname.endsWith('.sharepoint.com')||u.search||u.hash)throw Error('EXACT_PAGE_URL_REQUIRED');
 form.footerJSONFormatter.children.unshift({elmType:'a',attributes:{href:pageUrl,target:'_blank',rel:'noopener noreferrer'},txtContent:'Open connected case histories — select this CaseUID on the page'});
 return form;
}

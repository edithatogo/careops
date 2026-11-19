import test from 'node:test';
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {spawnSync} from 'node:child_process';
import {persist,difference} from '../tools/external-catalogue/records.mjs';
import {provisionViews,configureLinks,configureLocalCatalogueLinks,readOnlyRequest} from '../tools/external-catalogue/native.mjs';
const row={Title:'Fictional',RecordKey:'pub:fixture',RecordKind:'Publication',PublicationKey:'pub:fixture',EditionKey:null,
 ReferringDocumentUID:null,Issuer:'Fictional',SourceStatus:'Unknown',SourceRole:'Supporting',TrancheKey:'fictional',
 RecordJSON:JSON.stringify({key:'pub:fixture',kind:'Publication',publicationKey:'pub:fixture',editionKey:null,title:'Fictional',issuer:'Fictional',sourceStatus:'Unknown',role:'Supporting'}),PayloadSHA256:'',ReviewState:'Proposed',OfficialURL:'https://www.safetyandquality.gov.au/fixture',EvidenceURL:null,RelatedRecordsURL:null};
row.PayloadSHA256=createHash('sha256').update(row.RecordJSON).digest('hex');
test('create/readback and unchanged replay',async()=>{
 const stored=[],events=[];const options={rows:[row],read:async()=>structuredClone(stored),create:async x=>stored.push({...x,Id:1}),journal:async e=>events.push(e)};
 assert.equal((await persist(options)).created,1);assert.equal((await persist(options)).created,0);
 assert.equal(events.filter(e=>e.phase==='intent').length,1);
 assert.equal(events.filter(e=>e.phase==='verified').length,1);
});
test('native mutation modes fail before configuration or journal access',()=>{
 for(const mode of ['bootstrap','persist','views','configure','local-links','review-presentation']) {
  const r=spawnSync(process.execPath,['tools/external-catalogue/native.mjs',mode,'missing-config','missing-input','new-output','new-journal'],{encoding:'utf8'});
  assert.notEqual(r.status,0);assert.match(r.stderr,/NATIVE_WRITE_QUALIFICATION_REQUIRED/);
 }
});
test('saved-session transport refuses mutations before invoking its client',async()=>{
 const calls=[];const client={request:async options=>{calls.push(options);return {data:'fixture'};}};
 for(const method of ['POST','PATCH','PUT','DELETE','MERGE',undefined,'get']) {
  await assert.rejects(readOnlyRequest(client,{method}),/NATIVE_WRITE_QUALIFICATION_REQUIRED/);
 }
 assert.equal(calls.length,0);
 assert.deepEqual(await readOnlyRequest(client,{method:'GET'}),{data:'fixture'});
 assert.equal(calls.length,1);
});
test('visible metadata cannot contradict the hashed record',()=>{
 for (const [field,value] of [['Title','Different title'],['Issuer','Different issuer'],['SourceStatus','Withdrawn'],['SourceRole','Historical']]) {
  assert.throws(()=>difference([{...row,[field]:value}],[]),/PAYLOAD_DISPLAY_DRIFT/);
 }
});
test('human state conflict refuses every create',async()=>{
 let writes=0;await assert.rejects(persist({rows:[row],read:async()=>[{...row,ReviewState:'Accepted'}],create:async()=>writes++,journal:async()=>{}}),/PRESERVE_CHANGED/);assert.equal(writes,0);
});
test('uncertain creation is reconciled on next invocation without retry',async()=>{
 let stored=[],calls=0;const o={rows:[row],read:async()=>stored,create:async x=>{calls++;stored=[{...x,Id:1}];throw Error('response lost');},journal:async()=>{}};
 await assert.rejects(persist(o),/response lost/);assert.equal((await persist(o)).created,0);assert.equal(calls,1);
});
test('view creation uses modern string array and exact native query spelling',async()=>{
 const stored=[];let savedFields;const client={all:async()=>stored,call:async(method,route,data)=>{
  if(method==='GET')return {Items:savedFields};
  assert.equal(method,'POST');assert.ok(Array.isArray(data.parameters.ViewFields));
  assert.match(data.parameters.Query, /Name="RecordKind" \/>/);
  savedFields=data.parameters.ViewFields;
  stored.push({Title:data.parameters.Title,ViewQuery:data.parameters.Query,Id:String(stored.length+1),RowLimit:100,Paged:true,DefaultView:false,PersonalView:false});
 }};
 assert.equal((await provisionViews(client,'fictional',async()=>{})).length,6);
 assert.equal((await provisionViews(client,'fictional',async()=>{})).length,6);
 assert.equal(stored.length,6);
});
test('view conflict is preserved without a corrective mutation',async()=>{
 let calls=0;await assert.rejects(provisionViews({all:async()=>[{Title:'Publication catalogue',ViewQuery:'human query'}],call:async()=>calls++},'fictional',async()=>{}),/PRESERVE_CHANGED_VIEW/);assert.equal(calls,0);
});
test('link configuration supports absent direct capture and unchanged replay',async()=>{
 const formats=new Map(),columns=['LinkTitle'];let writes=0;
 const client={all:async()=>[{Id:'fixture',Title:'All Items'}],call:async(method,route,data)=>{
  const field=route.match(/getbyinternalnameortitle\('([^']+)'\)/)?.[1];
  if(field){if(method==='GET')return {CustomFormatter:formats.get(field)||''};formats.set(field,data.CustomFormatter);writes++;return {};}
  if(method==='GET')return {Items:[...columns]};
  columns.push(route.match(/AddViewField\('([^']+)'\)/)[1]);writes++;return {};
 }};
 assert.equal((await configureLinks(client,'fixture',async()=>{})).defaultFieldsVerified,12);
 assert.match(formats.get('EvidenceURL'),/Related evidence/);
 assert.match(formats.get('RelatedRecordsURL'),/Unresolved — no linked target/);
 assert.match(formats.get('RelatedRecordsURL'),/RecordKind/);
 assert.match(formats.get('RelatedRecordsURL'),/ReviewState/);const count=writes;
 await configureLinks(client,'fixture',async()=>{});assert.equal(writes,count);
});
test('reference payloads keep publication-only provenance and document navigation distinct',async()=>{
 const data={title:'Reference occurrence',issuer:'Fictional',sourceStatus:'Unknown',role:'Supporting',key:'reference:'+('a'.repeat(64)),kind:'Reference',publicationKey:'pub:fixture',editionKey:null,
  data:{clinicalApplicabilityAccepted:false,referringDocumentUID:'uid-1'}};
 const json=JSON.stringify(data),ref={...row,Title:'Reference occurrence',RecordKey:data.key,RecordKind:'Reference',
  PublicationKey:'pub:fixture',EditionKey:null,ReferringDocumentUID:'uid-1',OfficialURL:null,
  EvidenceURL:'https://example.sharepoint.com/sites/test/Lists/PPG/AllItems.aspx?FilterField1=DocumentUID&FilterValue1=uid-1',
  RelatedRecordsURL:'https://example.sharepoint.com/sites/test/Lists/External/AllItems.aspx?FilterField1=PublicationKey&FilterValue1=pub%3Afixture',RecordJSON:json};
 ref.PayloadSHA256=createHash('sha256').update(json).digest('hex');
 assert.doesNotThrow(()=>difference([ref],[],'https://example.sharepoint.com/sites/test'));
 assert.throws(()=>difference([{...ref,EditionKey:'edition:guessed'}],[],'https://example.sharepoint.com/sites/test'),/PAYLOAD_IDENTITY_DRIFT|REFERENCE_PROVENANCE/);
 assert.throws(()=>difference([{...ref,ReferringDocumentUID:'uid-2'}],[],'https://example.sharepoint.com/sites/test'),/REFERENCE_PROVENANCE/);
});
test('resolution payloads retain local provenance while distinguishing publication and edition links',async()=>{
 const data={title:'Exact edition resolution',issuer:'Fictional',sourceStatus:'Unknown',role:'Supporting',key:'resolution:'+('e'.repeat(64)),kind:'Resolution',publicationKey:'pub:fixture',editionKey:'edition:fixture',
  data:{clinicalApplicabilityAccepted:false,referringDocumentUID:'uid-1',referenceKey:'reference:'+('a'.repeat(64)),
   level:'edition',targetKey:'edition:fixture',targetType:'Publication',
   publicationCandidateKey:'pub:fixture',editionCandidateKey:'edition:fixture'}};
 const json=JSON.stringify(data),resolution={...row,Title:'Exact edition resolution',RecordKey:data.key,RecordKind:'Resolution',
  PublicationKey:'pub:fixture',EditionKey:'edition:fixture',ReferringDocumentUID:'uid-1',OfficialURL:null,
  EvidenceURL:'https://example.sharepoint.com/sites/test/Lists/PPG/AllItems.aspx?FilterField1=DocumentUID&FilterValue1=uid-1',
  RelatedRecordsURL:'https://example.sharepoint.com/sites/test/Lists/External/AllItems.aspx?FilterField1=PublicationKey&FilterValue1=pub%3Afixture',RecordJSON:json};
 resolution.PayloadSHA256=createHash('sha256').update(json).digest('hex');
 assert.doesNotThrow(()=>difference([resolution],[],'https://example.sharepoint.com/sites/test'));
 assert.throws(()=>difference([{...resolution,EditionKey:null}],[],'https://example.sharepoint.com/sites/test'),/EDITION_RESOLUTION_IDENTITY_MISMATCH|PAYLOAD_IDENTITY_DRIFT/);
 const mismatched=structuredClone(data);mismatched.data.targetType='Action';
 const invalidJSON=JSON.stringify(mismatched),invalid={...resolution,RecordJSON:invalidJSON,
  PayloadSHA256:createHash('sha256').update(invalidJSON).digest('hex')};
 assert.throws(()=>difference([invalid],[],'https://example.sharepoint.com/sites/test'),/EDITION_RESOLUTION_IDENTITY_MISMATCH/);
});
test('resolution target types must match publication and action levels',async()=>{
 const common={title:'Resolution',issuer:'Fictional',sourceStatus:'Unknown',role:'Supporting',key:'resolution:'+('d'.repeat(64)),kind:'Resolution',
  data:{clinicalApplicabilityAccepted:false,referringDocumentUID:'uid-1',referenceKey:'reference:'+('a'.repeat(64))}};
 const makeRow=(level,targetType,targetKey,publicationKey,editionKey,publicationCandidateKey,editionCandidateKey)=>{
  const data={...common,publicationKey,editionKey,data:{...common.data,level,targetType,targetKey,publicationCandidateKey,editionCandidateKey}};
  const json=JSON.stringify(data),candidate={...row,Title:'Resolution',RecordKey:data.key,RecordKind:'Resolution',
   PublicationKey:publicationKey,EditionKey:editionKey,ReferringDocumentUID:'uid-1',OfficialURL:null,
   EvidenceURL:'https://example.sharepoint.com/sites/test/Lists/PPG/AllItems.aspx?FilterField1=DocumentUID&FilterValue1=uid-1',
   RelatedRecordsURL:publicationKey?'https://example.sharepoint.com/sites/test/Lists/External/AllItems.aspx?FilterField1=PublicationKey&FilterValue1=pub%3Afixture':null,
   RecordJSON:json};
  candidate.PayloadSHA256=createHash('sha256').update(json).digest('hex');return candidate;
 };
 const badPublication=makeRow('publication','Action','pub:fixture','pub:fixture',null,'pub:fixture',null);
 const badAction=makeRow('action','Publication','nsqhs-2-2021-8.04',null,null,null,null);
 assert.throws(()=>difference([badPublication],[],'https://example.sharepoint.com/sites/test'),/PUBLICATION_RESOLUTION_IDENTITY_MISMATCH/);
 assert.throws(()=>difference([badAction],[],'https://example.sharepoint.com/sites/test'),/ACTION_RESOLUTION_IDENTITY_MISMATCH/);
});
test('a human column formatter is never repaired implicitly',async()=>{
 let writes=0;await assert.rejects(configureLinks({call:async method=>{if(method==='GET')return {CustomFormatter:'human formatter'};writes++;},all:async()=>[]},'fixture',async()=>{}),/PRESERVE_CHANGED_COLUMN_FORMATTER/);assert.equal(writes,0);
});
test('local catalogue navigation appends once and preserves existing formatter children',async()=>{
 const listId='c8c5870d-7b66-4295-9d7f-3df4222be36a';
 const route="lists(guid'"+listId+"')",path=route+"/fields/getbyinternalnameortitle('DocumentUID')";
 let saved=JSON.stringify({elmType:'div',children:[{elmType:'span',txtContent:'@currentField'},{elmType:'a',txtContent:'Existing relationship'}]}),writes=0;
 const client={call:async(method,target,data)=>{
  if(target===route+'?$select=Id,Title')return {Id:listId,Title:'PPG Catalogue'};
  if(target.startsWith(path)) {if(method==='GET')return {TypeAsString:'Text',Indexed:true,EnforceUniqueValues:true,CustomFormatter:saved};saved=data.CustomFormatter;writes++;return {};}
  throw Error('UNEXPECTED_ROUTE '+target);
 }};
 const config={localCatalogueListId:listId,siteUrl:'https://example.sharepoint.com/sites/test',nativeListURL:'https://example.sharepoint.com/sites/test/Lists/External/AllItems.aspx'};
 const events=[];const journal=async e=>events.push(e);
 assert.equal((await configureLocalCatalogueLinks(client,config,journal)).linkAdded,true);
 let parsed=JSON.parse(saved);assert.equal(parsed.children.length,3);assert.equal(parsed.children[1].txtContent,'Existing relationship');
 assert.match(parsed.children[2].attributes.href,/FilterField1=ReferringDocumentUID/);
 assert.equal((await configureLocalCatalogueLinks(client,config,journal)).linkAdded,false);assert.equal(writes,1);
});
test('native links cannot redirect to another site or executable scheme',async()=>{
 let creates=0;const o={site:'https://example.sharepoint.com/sites/fixture',read:async()=>[],create:async()=>creates++,journal:async()=>{}};
 await assert.rejects(persist({...o,rows:[{...row,EvidenceURL:'javascript:alert(1)'}]}),/STABLE_NATIVE_LINK/);
 await assert.rejects(persist({...o,rows:[{...row,EvidenceURL:'https://example.sharepoint.com/sites/other/file.pdf'}]}),/BOUND_NATIVE_LINK/);
 await assert.rejects(persist({...o,rows:[{...row,OfficialURL:'https://example.org/pretend-official'}]}),/OFFICIAL_SOURCE_URL/);
 assert.equal(creates,0);
});
test('a moved official URL for an existing identity is held for review without overwriting the canonical row',async()=>{
 const moved={...row,OfficialURL:'https://www.safetyandquality.gov.au/moved-fixture'};
 let creates=0;
 assert.throws(()=>difference([moved],[{...row,Id:17}],'https://example.sharepoint.com/sites/fixture'),/PRESERVE_CHANGED_NATIVE_RECORD/);
 await assert.rejects(persist({rows:[moved],read:async()=>[{...row,Id:17}],create:async()=>creates++,journal:async()=>{},site:'https://example.sharepoint.com/sites/fixture'}),/PRESERVE_CHANGED_NATIVE_RECORD/);
 assert.equal(creates,0);
 assert.equal(row.OfficialURL,'https://www.safetyandquality.gov.au/fixture');
});

import assert from 'node:assert/strict';
import test from 'node:test';
import {configureReviewPresentation,configureLinks,provisionViews,configureLocalCatalogueLinks,resolveNavigationViews} from '../tools/external-catalogue/native.mjs';

const fields=['LinkTitle','RecordKind','Issuer','SourceStatus','SourceRole','ReviewState','OfficialURL','EvidenceURL','RelatedRecordsURL','PublicationKey','EditionKey','ReferringDocumentUID'];
function fixture(){
 let formatter=null,writes=0;const viewFields=new Map([['default',[...fields]],['references',[...fields]]]);
 const client={all:async()=>[{Id:'default',Title:'All Items',DefaultView:true},{Id:'references',Title:'Reference occurrences',DefaultView:false}],
  call:async(method,route,data)=>{
   if(route.includes('/fields/')){
    if(method==='GET')return {InternalName:'RecordJSON',TypeAsString:'Note',CustomFormatter:formatter};
    assert.equal(method,'PATCH');formatter=data.CustomFormatter;writes++;return {};
   }
   const id=route.match(/views\(guid'([^']+)'\)/)?.[1];assert.ok(viewFields.has(id));
   if(method==='GET')return {Items:[...viewFields.get(id)]};
   assert.equal(method,'POST');assert.ok(route.endsWith("AddViewField('RecordJSON')"));viewFields.get(id).push('RecordJSON');writes++;return {};
  }};
 return {client,get writes(){return writes;},setFormatter:v=>formatter=v,viewFields};
}
function render(ast,value){
 if(typeof ast==='string')return ast==='@currentField'?value:ast;
 if(typeof ast==='number')return ast;
 const a=ast.operands.map(x=>render(x,value));
 if(ast.operator==='indexOf')return a[0].indexOf(a[1]);
 if(ast.operator==='>=')return a[0]>=a[1];
 if(ast.operator==='?')return a[0]?a[1]:a[2];
 throw Error('Unsupported fictional renderer operator');
}
test('review presentation flags conflicts and candidates without changing records; replay writes nothing',async()=>{
 const f=fixture(),events=[];
 const result=await configureReviewPresentation(f.client,'fixture',async e=>events.push(e));
 assert.equal(result.presentationWrites,3);assert.equal(result.itemWrites,0);
 const ast=JSON.parse(result.formatter).txtContent;
 assert.match(render(ast,JSON.stringify({data:{versionConflict:true}})),/^Source version conflict/);
 assert.match(render(ast,JSON.stringify({data:{versionConflict:null,occurrenceClass:'screening-candidate-not-confirmed-citation'}})),/^Unconfirmed citation candidate/);
 assert.match(render(ast,JSON.stringify({data:{screenDisposition:'ambiguous_edition_assertion_requires_source_review'}})),/^Unconfirmed citation — ambiguous edition/);
 assert.match(render(ast,JSON.stringify({data:{acquisitionState:'metadata only; original not located in this scope'}})),/^Original not located in this scope/);
 assert.equal(render(ast,JSON.stringify({data:{versionConflict:false}})),'Open item for recorded provenance');
 assert.equal(render(ast,JSON.stringify({data:{context:'"versionConflict":true'}})),'Open item for recorded provenance');
 assert.equal((await configureReviewPresentation(f.client,'fixture',async()=>{})).presentationWrites,0);
 assert.equal(f.writes,3);assert.equal(events[0].phase,'review-presentation-preimage');
});
test('human formatter or view drift refuses every presentation write',async()=>{
 const a=fixture();a.setFormatter('human formatter');
 await assert.rejects(configureReviewPresentation(a.client,'fixture',async()=>{}),/PRESERVE_CHANGED_REVIEW_FORMATTER/);assert.equal(a.writes,0);
 const b=fixture();b.viewFields.get('references').push('HumanColumn');
 await assert.rejects(configureReviewPresentation(b.client,'fixture',async()=>{}),/PRESERVE_CHANGED_REVIEW_VIEW/);assert.equal(b.writes,0);
});
test('fictional formatter change after preflight is preserved before any write',async()=>{
 const f=fixture(),events=[];
 await assert.rejects(configureReviewPresentation(f.client,'fixture',async event=>{
  events.push(event);
  if(event.phase==='review-presentation-preimage')f.setFormatter('concurrent human formatter');
 }),/REVIEW_FORMATTER_CHANGED_AFTER_PREFLIGHT/);
 assert.equal(f.writes,0);
 assert.equal((await f.client.call('GET',"lists(guid'fixture')/fields/getbyinternalnameortitle('RecordJSON')")).CustomFormatter,'concurrent human formatter');
 assert.equal(events.length,1);
});
test('fictional view change after preflight stops with earlier effect visible',async()=>{
 const f=fixture(),events=[];
 await assert.rejects(configureReviewPresentation(f.client,'fixture',async event=>{
  events.push(event);
  if(event.phase==='review-presentation-preimage')f.viewFields.get('default').push('HumanColumn');
 }),/REVIEW_VIEW_CHANGED_AFTER_PREFLIGHT/);
 assert.equal(f.writes,1); // The prior fictional formatter change needs reconciliation.
 assert.ok(f.viewFields.get('default').includes('HumanColumn'));
 assert.ok(!events.some(event=>event.phase==='review-presentation-verified'));
});
test('ordinary catalogue configuration preserves the supported review column',async()=>{
 const saved=new Map();
 const client={all:async()=>[{Id:'default',Title:'All Items'}],call:async(method,route,data)=>{
  if(route.includes('/fields/')){
   if(method==='GET')return {CustomFormatter:saved.get(route.split('?')[0])??null};
   saved.set(route,data.CustomFormatter);return {};
  }
  assert.equal(method,'GET');assert.ok(route.endsWith('/ViewFields'));return {Items:[...fields,'RecordJSON']};
 }};
 assert.equal((await configureLinks(client,'fixture',async()=>{})).defaultFieldsVerified,13);
 const views=[];
 const viewClient={all:async()=>views,call:async(method,route,data)=>{
  if(method==='POST'){
   views.push({Id:String(views.length),Title:data.parameters.Title,ViewQuery:data.parameters.Query,RowLimit:100,Paged:true,DefaultView:false,PersonalView:false});return {};
  }
  return {Items:[...fields,'RecordJSON']};
 }};
 assert.equal((await provisionViews(viewClient,'fixture',async()=>{})).length,6);
});
test('navigation pins exact destination views and survives unchanged replay',async()=>{
 const own='aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa',local='bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb',legacyLocal='dddddddd-dddd-4ddd-8ddd-dddddddddddd';
 const formatters=new Map();let writes=0;
 const client={all:async route=>route.includes('getbytitle')?[{Id:local,Title:'Relationship assessment context',ViewQuery:''},{Id:legacyLocal,Title:'All Items'}]:[{Id:own,Title:'All Items'}],
  call:async(method,route,data)=>{
   if(route.includes('/fields/')){
    const key=route.split('?')[0];
    if(method==='GET')return {CustomFormatter:formatters.get(key)??null};
    formatters.set(key,data.CustomFormatter);writes++;return {};
   }
   assert.equal(method,'GET');return {Items:route.includes('getbytitle')?['LinkTitle','DocumentUID']:[...fields,'RecordJSON']};
  }};
 const navigation=await resolveNavigationViews(client,{listId:own});
 assert.deepEqual(navigation,{externalViewId:own,localViewId:local,legacyLocalViewId:legacyLocal});
 await configureLinks(client,own,async()=>{},navigation);
 const related=[...formatters].find(([key])=>key.includes("('RelatedRecordsURL')"))[1];
 const evidence=[...formatters].find(([key])=>key.includes("('EvidenceURL')"))[1];
 assert.ok(JSON.parse(related).children[0].attributes.href.includes('&viewid='+own));
 assert.ok(JSON.parse(evidence).children[0].attributes.href.includes('&viewid='+local));
 assert.ok(JSON.parse(evidence).children[0].attributes.href.endsWith(', @currentField))'));
 const count=writes;await configureLinks(client,own,async()=>{},navigation);assert.equal(writes,count);
 const listId='cccccccc-cccc-4ccc-8ccc-cccccccccccc',url='https://example.sharepoint.com/sites/test/Lists/External/AllItems.aspx';
 const legacy={elmType:'a',txtContent:'External standards references',attributes:{href:"='"+url+"?FilterField1=ReferringDocumentUID&FilterValue1=' + @currentField",target:'_blank',rel:'noopener noreferrer'}};
 let saved=JSON.stringify({elmType:'div',children:[{elmType:'span',txtContent:'Human-maintained existing child'},legacy]}),pinWrites=0;
 const reverseClient={call:async(method,route,data)=>{
  if(route.endsWith('?$select=Id,Title'))return {Id:listId,Title:'PPG Catalogue'};
  if(method==='GET')return {TypeAsString:'Text',Indexed:true,EnforceUniqueValues:true,CustomFormatter:saved};
  saved=data.CustomFormatter;pinWrites++;return {};
 }};
 const config={localCatalogueListId:listId,siteUrl:'https://example.sharepoint.com/sites/test',nativeListURL:url};
 assert.equal((await configureLocalCatalogueLinks(reverseClient,config,async()=>{},navigation)).viewPinAdded,true);
 assert.equal(JSON.parse(saved).children[0].txtContent,'Human-maintained existing child');
 assert.ok(JSON.parse(saved).children[1].attributes.href.includes('&viewid='+own));
 await configureLocalCatalogueLinks(reverseClient,config,async()=>{},navigation);assert.equal(pinWrites,1);
});
test('PPG navigation refuses a title-only context view',async()=>{
 const own='aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa',local='bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb';
 const client={all:async route=>[{Id:route.includes('getbytitle')?local:own,Title:route.includes('getbytitle')?'Relationship assessment context':'All Items',ViewQuery:''}],call:async()=>({Items:['LinkTitle']})};
 await assert.rejects(resolveNavigationViews(client,{listId:own}),/LOCAL_NAVIGATION_CONTEXT_REQUIRED/);
});

// SPDX-License-Identifier: Apache-2.0
import test from 'node:test';
import assert from 'node:assert/strict';
import {folderIdentity,selectedArchiveFolder,validate,validLibraryFolder} from '../scripts/activity_observation_archive.mjs';
import {validate as validateOpenCitations} from '../scripts/opencitations_consumer_archive.mjs';
test('the independently selected private folder is exact and safe',()=>{
 const folder='/Documents/Fictional archive';
 assert.equal(selectedArchiveFolder({archiveFolder:folder},folder),true);
 for(const candidate of ['/Documents/../Other','/Documents/a//b',"/Documents/O'Brien",'/Documents/a%2Fb','/Documents/a/']){
  assert.equal(validLibraryFolder(candidate),false);
  assert.equal(selectedArchiveFolder({archiveFolder:candidate},candidate),false);
 }
 assert.equal(selectedArchiveFolder({},folder),false);
 assert.equal(selectedArchiveFolder({archiveFolder:'/Documents/Other'},folder),false);
});
test('a successful path lookup is not existence proof',()=>{
 const folder='/personal/example_operator/Documents/Archive';
 assert.equal(folderIdentity({status:200,data:{ServerRelativeUrl:folder,Exists:false}},folder),null);
 assert.equal(folderIdentity({status:404,data:null},folder),null);
 assert.throws(()=>folderIdentity({status:200,data:{ServerRelativeUrl:folder}},folder));
 assert.throws(()=>folderIdentity({status:403,data:null},folder));
 assert.throws(()=>folderIdentity({status:200,data:{ServerRelativeUrl:'/other',Exists:true,UniqueId:'1'.repeat(36)}},folder));
 assert.equal(folderIdentity({status:200,data:{ServerRelativeUrl:folder,Exists:true,UniqueId:'11111111-1111-1111-1111-111111111111'}},folder),'11111111-1111-1111-1111-111111111111');
});
test('unselected archive targets fail before reading artifacts or authenticating',()=>{
 assert.throws(()=>validate({resources:['https://example.invalid']},{format:'ardc-observation-archive-plan-v1',target:{}},'/not-read'));
});
test('archive clients reject a drifted private folder before reading artifacts',()=>{
 for(const [check,key,format,child] of [
  [validate,'activityArchiveTarget','ardc-observation-archive-plan-v1','ardc-activity-observations-'+'a'.repeat(12)+'-'+'b'.repeat(12)],
  [validateOpenCitations,'opencitationsConsumerTarget','opencitations-consumer-archive-plan-v1','opencitations-consumer-'+'a'.repeat(24)],
 ]){
  const target={site:'https://example.sharepoint.com/personal/example_operator',parent:'/Documents/Fictional archive',child};
  const pin={resources:['https://example.sharepoint.com'],archiveFolder:'/Documents/Other',[key]:target};
  assert.throws(()=>check(pin,{format,target},'/not-read'),/archive/);
 }
});

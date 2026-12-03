// Supplied data only: no network, workbook, Buffer or crypto in the script VM.
import fs from 'node:fs';import vm from 'node:vm';import assert from 'node:assert/strict';
import{createHash}from'node:crypto';import{stripTypeScriptTypes}from'node:module';
const source=fs.readFileSync(new URL('../tools/source-integrity/rss_projection.ts',import.meta.url),'utf8');
const context=vm.createContext({});vm.runInContext(stripTypeScriptTypes(source),context,{timeout:5000});
const row=()=>({id:'fictional-GUID',title:'Fictional café 🧪',primaryLink:'https://www.safetyandquality.gov.au/fictional',
  links:['https://www.safetyandquality.gov.au/fictional'],updatedOn:'0001-01-01 00:00:00Z',
  publishDate:'2020-01-01 00:00:00Z',summary:'<script>text is data</script>',copyright:'',categories:[]});
const call=(content,mode='feed')=>{context.input=JSON.stringify({kind:'ppg-rss-fingerprint-v1',mode,content});
  return JSON.parse(vm.runInContext('main(undefined,input)',context,{timeout:5000}));};
const sorted=item=>Object.fromEntries(Object.keys(item).sort().map(key=>[key,item[key]]));
let checks=0;
for(const items of [[],[row()],[row(),{...row(),summary:'Changed old-dated item'}]]){
  const result=call(JSON.stringify(items));const expected=JSON.stringify({items:items.map(sorted),method:'native-FeedItem-canonical-JSON-v1',sourceURL:'https://www.safetyandquality.gov.au/rss.xml'});
  assert.equal(result.contentJSON,expected);assert.equal(result.snapshotKey,createHash('sha256').update(expected).digest('hex'));
  assert.equal(result.payloadBytes,Buffer.byteLength(expected));assert.equal(result.itemCount,items.length);
  assert.deepEqual(call(expected,'snapshot'),result);assert.equal(result.publicationIdentityAssigned,false);assert.equal(result.checkpointAdvanced,false);checks++;
}
const original=call(JSON.stringify([row()]));const modified=call(JSON.stringify([{...row(),summary:'Edited'}]));
assert.notEqual(original.snapshotKey,modified.snapshotKey);
for(const bad of [{...row(),primaryLink:'https://www.safetyandquality.gov.au.evil.example/x'},
  {...row(),links:['https://other.example/x']},{...row(),categories:[null]},
  {...row(),unknown:'dropped?'},{...row(),title:'\ud800'},null]){
  assert.throws(()=>call(JSON.stringify([bad])));checks++;
}
assert.throws(()=>call(' '+original.contentJSON,'snapshot'));
assert.throws(()=>call(original.contentJSON.replace('rss.xml','other.xml'),'snapshot'));
assert.throws(()=>call(JSON.stringify(Array(201).fill(row()))));
assert.throws(()=>call(JSON.stringify([{...row(),summary:'x'.repeat(500001)}])));
assert.throws(()=>call('[]','other'));
console.log(JSON.stringify({projectionChecks:checks+7,workbookOrNetworkUsed:false,unicodeAndSHA256Parity:true,nativeQualification:false}));

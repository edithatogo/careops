import test from 'node:test';
import assert from 'node:assert/strict';
import crypto from 'node:crypto';
import {checkArtifacts,validateManifest,renderStatus} from '../tools/accreditation/artifact-status.mjs';

const siteUrl='https://example.sharepoint.com/sites/fixture';
const raw=Buffer.from('fictional evidence');
const fixtureId=crypto.randomUUID(), otherFixtureId=crypto.randomUUID();
const row={key:'fixture:version:1.0',fileUniqueId:fixtureId,
 mode:'historical',versionId:512,versionLabel:'1.0',bytes:raw.length,
 sha256:crypto.createHash('sha256').update(raw).digest('hex')};
const manifest=()=>({schemaVersion:1,artifacts:[structuredClone(row)]});
function reader(mode='valid') {
 let reads=0;
 return {calls:[],async get(url,options) {
  this.calls.push(url);
  assert.ok(url.startsWith(siteUrl+'/_api/web/GetFileById('));
  if(mode==='missing'||mode==='denied'||mode==='error')throw Object.assign(Error('sensitive title/token/body'),{status:mode==='missing'?404:mode==='denied'?403:500});
  if(url.endsWith('/$value')){assert.equal(options.binary,true);return mode==='bytes'?Buffer.from('replacement'):raw;}
  if(url.includes('/Versions('))return Buffer.from(JSON.stringify({ID:512,VersionLabel:mode==='wrong-history'?'2.0':'1.0',Size:raw.length}));
  reads++;
  return Buffer.from(JSON.stringify({UniqueId:mode==='identity'?otherFixtureId:row.fileUniqueId,
   ETag:mode==='race'&&reads>1?'"2"':'"1"',UIVersionLabel:'2.0',Length:raw.length}));
 }};
}
test('exact historical bytes remain valid when current file is newer; replay is read-only',async()=>{
 const m=manifest(),frozen=structuredClone(m),r=reader();
 for(let i=0;i<2;i++){
  const report=await checkArtifacts({siteUrl,manifest:m,reader:r});
  assert.equal(report.complete,true);assert.equal(report.nativeWrites,0);
  assert.equal(report.results[0].currentVersion,'2.0');assert.equal(report.results[0].selectedVersion,'1.0');
  assert.equal(report.applicability,'unassessed');assert.equal(report.accreditationAcceptance,false);
 }
 assert.deepEqual(m,frozen);assert.equal(r.calls.length,10);
});
for(const [mode,reason]of [['missing','missing'],['denied','unavailable'],['error','read-failed'],
 ['bytes','changed-or-invalid'],['wrong-history','changed-or-invalid'],['identity','changed-or-invalid'],['race','changed-or-invalid']])
 test(mode+' is held with no native details or acceptance',async()=>{
  const report=await checkArtifacts({siteUrl,manifest:manifest(),reader:reader(mode)});
  assert.equal(report.complete,false);assert.deepEqual(report.results,[{key:row.key,status:'held',reason}]);
  assert.doesNotMatch(JSON.stringify(report),/sensitive|token|body/);
  assert.match(renderStatus(report),/retain the frozen reference/);
 });
test('current bytes cannot stand in for selected historical version',async()=>{
 const m=manifest();m.artifacts[0].mode='current';const r=reader();
 assert.equal((await checkArtifacts({siteUrl,manifest:m,reader:r})).complete,false);
 assert.equal(r.calls.length,1);
});
test('invalid manifests and duplicate keys fail before native reads',async()=>{
 for(const change of [m=>m.artifacts.push({...row}),m=>m.artifacts[0].bytes=true,
  m=>m.artifacts[0].bytes=2000001,m=>m.artifacts[0].versionId=true,
  m=>m.artifacts[0].fileUniqueId="bad')/items",m=>m.artifacts[0].sha256='bad',
  m=>m.artifacts[0].key='<script>',m=>m.artifacts=[]]){
  const m=manifest();change(m);const r=reader();
  assert.throws(()=>validateManifest(m),/INVALID_ARTIFACT_MANIFEST/);
  await assert.rejects(checkArtifacts({siteUrl,manifest:m,reader:r}));assert.equal(r.calls.length,0);
 }
});
test('HTML escapes all output and makes acceptance boundary visible',()=>{
 const html=renderStatus({observedAt:'<time>',results:[{key:'<script>',status:'held',reason:'<error>'}]});
 assert.doesNotMatch(html,/<script>|<error>|<time>/i);assert.match(html,/&lt;script&gt;/);
 assert.match(html,/Applicability is unassessed; no accreditation acceptance/);
});
test('missing, boolean and nondecimal native sizes cannot verify empty files',async()=>{
 const empty=Buffer.alloc(0),m=manifest();m.artifacts[0].bytes=0;
 m.artifacts[0].sha256=crypto.createHash('sha256').update(empty).digest('hex');
 for(const size of [undefined,null,false,true,'0e0','']){
  const r=reader(),get=r.get.bind(r);r.get=async(url,options)=>{
   if(url.includes('/Versions(')&&!url.endsWith('/$value'))return Buffer.from(JSON.stringify({ID:512,VersionLabel:'1.0',Size:size}));
   if(url.endsWith('/$value'))return empty;
   return get(url,options);
  };
  assert.equal((await checkArtifacts({siteUrl,manifest:m,reader:r})).complete,false);
 }
});
test('embedded graph checksums do not replace the complete artifact-byte checksum',async()=>{
 const graph={key:'fictional'},graphHash=crypto.createHash('sha256').update(JSON.stringify(graph)).digest('hex');
 const bytes=Buffer.from(JSON.stringify({graph,manifestSha256:graphHash}));
 const m=manifest();Object.assign(m.artifacts[0],{bytes:bytes.length,sha256:graphHash});
 const r=reader(),get=r.get.bind(r);r.get=async(url,options)=>{
  if(url.includes('/Versions(')&&!url.endsWith('/$value'))return Buffer.from(JSON.stringify({ID:512,VersionLabel:'1.0',Size:bytes.length}));
  if(url.endsWith('/$value'))return bytes;
  return get(url,options);
 };
 assert.equal((await checkArtifacts({siteUrl,manifest:m,reader:r})).complete,false);
 m.artifacts[0].sha256=crypto.createHash('sha256').update(bytes).digest('hex');
 assert.equal((await checkArtifacts({siteUrl,manifest:m,reader:r})).complete,true);
});

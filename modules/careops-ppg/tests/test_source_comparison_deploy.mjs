import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';
import {webcrypto,createHash} from 'node:crypto';

function setup(existing) {
  const calls=[];
  const context=vm.createContext({crypto:webcrypto,TextEncoder,Uint8Array,atob,
    fetch:async(url,options={})=>{
      calls.push({url,method:options.method??'GET'});
      if(url.endsWith('contextinfo'))return {ok:true,text:async()=>JSON.stringify({FormDigestValue:'fictional'})};
      if(url.endsWith('/$value')&&!options.method)return {ok:true,arrayBuffer:async()=>new TextEncoder().encode(existing).buffer};
      throw Error('Unexpected native mutation');
    }});
  vm.runInContext(fs.readFileSync(new URL('../tools/source-comparison/deploy.js',import.meta.url),'utf8'),context);
  return {run:context.deploySourceComparison,calls};
}

test('changed manifest is held before any business mutation',async()=>{
  const {run,calls}=setup('old');
  await assert.rejects(run({sitePath:'/fictional',assets:[],manifest:{path:'/manifest.json',text:'new',expectedSHA256:createHash('sha256').update('old').digest('hex')}}),/manifest differs/);
  assert.deepEqual(calls.map(x=>x.method),['POST','GET']);
});

test('identical manifest is adopted without a write',async()=>{
  const {run,calls}=setup('same');
  const result=await run({sitePath:'/fictional',assets:[],manifest:{path:'/manifest.json',text:'same'}});
  assert.equal(result.sourceWrites,0);
  assert.deepEqual(calls.map(x=>x.method),['POST','GET','GET']);
});

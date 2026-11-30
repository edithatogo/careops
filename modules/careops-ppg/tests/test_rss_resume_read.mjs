import {test} from 'node:test';
import assert from 'node:assert/strict';
import {inspectResume} from '../tools/sourcing/rss-resume-read.mjs';

const config={environment:'fictional-environment',flow:'fictional-flow',folder:'/sites/fictional/Evidence/rss'};
const key='a'.repeat(64),origin='fictional-run';
const valid={claimPinsVerified:true,runAuthorized:false,nativeReadAuthenticated:false,runStatus:'Cancelled',claimSHA256:'b'.repeat(64)};

test('read-only resume operator passes both exact records through validator without authorizing',async()=>{
 let order=[];
 const result=await inspectResume({config,origin,snapshotKey:key,
  readRun:async value=>{order.push('run');assert.equal(value,origin);return {name:origin};},
  readClaim:async value=>{order.push('claim');assert.equal(value,'rss-claim-'+key+'.json');return {bytes:Buffer.from('{}'),pin:{}};},
  validate:async value=>{order.push('validate');assert.equal(value.expectedPath,config.folder+'/rss-claim-'+key+'.json');assert.equal(value.origin,origin);return valid;}});
 assert.deepEqual(order,['run','claim','validate']);assert.equal(result.runAuthorized,false);assert.equal(result.nativeWrites,0);assert.equal(result.destinationEffectsQualified,false);
});

test('missing claim, unsafe IDs, or unverified validation fail closed',async()=>{
 let called=0;
 const input={config,origin,snapshotKey:key,readRun:async()=>({}),readClaim:async()=>null,validate:async()=>{called++;return valid;}};
 await assert.rejects(inspectResume(input),/CLAIM_ABSENT_HOLD/);assert.equal(called,0);
 await assert.rejects(inspectResume({...input,origin:'../other'}),/UNSAFE_ORIGIN_OR_KEY/);
 await assert.rejects(inspectResume({...input,readClaim:async()=>({bytes:Buffer.from('{}'),pin:{}}),validate:async()=>({...valid,claimPinsVerified:false})}),/LOCAL_GUARD_FAILED/);
});

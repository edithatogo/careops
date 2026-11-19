// SPDX-License-Identifier: Apache-2.0
import{execFileSync}from 'node:child_process';import test from 'node:test';import assert from 'node:assert/strict';import{isSdkInitializationBusy}from '../tools/bronze/nhwds-worker.mjs';
const reason='SDK_INITIALIZATION_BUSY_PRESERVE_OWNER_LOCK';
test('known live SDK coordinator hold defers direct and exact preflight failures',()=>{
 assert.equal(isSdkInitializationBusy(Error(reason)),true);
 assert.equal(isSdkInitializationBusy({status:1,bronzeStage:'nhwds_flow_preflight',stderr:Buffer.from('Error: '+reason+'\n    at withSdkInitialization')}),true);
});
test('authorization, cache locks and uncertain/read timeouts remain failures',()=>{
 for(const error of [Error('HTTP_403'),Error('CrossPlatformLockError'),Error('SDK_INITIALIZATION_LOCK_OWNER_DRIFT'),Object.assign(Error('spawnSync ETIMEDOUT'),{code:'ETIMEDOUT'}),{status:1,bronzeStage:'nhwds_flow_preflight',stderr:'Error: SAVED_CLIENT_MISMATCH'}])assert.equal(isSdkInitializationBusy(error),false);
});
test('quoted code or another subprocess cannot masquerade as a preflight hold',()=>{
 assert.equal(isSdkInitializationBusy({status:1,bronzeStage:'nhwds_flow_preflight',stderr:"throw Error('"+reason+"')"}),false);
 assert.equal(isSdkInitializationBusy({status:1,bronzeStage:'another_program',stderr:'Error: '+reason}),false);
});

test('real nonzero child errors defer only with the owning preflight stage',()=>{
 let caught;try{execFileSync(process.execPath,['-e',"console.error('Error: SDK_INITIALIZATION_BUSY_PRESERVE_OWNER_LOCK');process.exitCode=1;"],{stdio:'pipe'});}catch(error){caught=error;}
 assert.equal(caught.status,1);assert.equal(isSdkInitializationBusy(caught),false);caught.bronzeStage='nhwds_flow_preflight';assert.equal(isSdkInitializationBusy(caught),true);
});

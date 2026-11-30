// SPDX-License-Identifier: Apache-2.0
import test from 'node:test';
import assert from 'node:assert/strict';
import {rulesCollection} from '../tools/bronze/sharepoint-client.mjs';
test('only explicit recognized empty collections qualify as no rules',()=>{
 for(const value of [[],{value:[]},{GetAllRules:[]}])assert.deepEqual(rulesCollection(value),[]);
 for(const value of [null,undefined,{},'','[]',{unknown:[]},{value:{}},{GetAllRules:'unrecognized'},{value:[],GetAllRules:[{id:'fictional-rule'}]}])assert.throws(()=>rulesCollection(value),/NOTIFICATION_RULES_RESPONSE_UNKNOWN/);
});
test('a present rule remains present for the native effects gate',()=>{
 const rule={id:'fictional-notification-rule'};
 for(const value of [[rule],{value:[rule]},{GetAllRules:[rule]}])assert.deepEqual(rulesCollection(value),[rule]);
});

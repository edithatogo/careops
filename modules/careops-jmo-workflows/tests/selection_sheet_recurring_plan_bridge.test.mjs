// SPDX-License-Identifier: Apache-2.0
import test from 'node:test';
import assert from 'node:assert/strict';
import {plannerFailure} from '../selection_sheet/recurring_plan_bridge.mjs';

test('planner timeout, process failure and invalid capture remain distinct',()=>{
  assert.equal(plannerFailure({status:null,error:{code:'ETIMEDOUT'}}),'PLANNER_TIMEOUT');
  assert.equal(plannerFailure({status:null,error:{code:'ENOENT'}}),'PLANNER_START_FAILED');
  assert.equal(plannerFailure({status:1}),'CAPTURE_PLANNING_FAILED');
  assert.equal(plannerFailure({status:0}),null);
});

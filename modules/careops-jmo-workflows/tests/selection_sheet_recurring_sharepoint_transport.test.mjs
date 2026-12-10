// SPDX-License-Identifier: Apache-2.0
import test from 'node:test';
import assert from 'node:assert/strict';
import {buildConditionalRequest, conditionalUpdateOnce} from '../selection_sheet/recurring_sharepoint_transport.mjs';
const input = {site:'https://example.sharepoint.com/sites/example', listId:'bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb', itemId:7,
  itemEtag:'"4"', entityType:'SP.Data.TestListItem', digest:'fictional-digest', patch:{SourceStatus:'Received', SourceVersion:'source-v2'}};

test('sends only a conditional source-field merge and no retry', async () => {
  let calls=0;
  const response=await conditionalUpdateOnce(input, async (config, state, guard) => {
    calls++; const actual=guard(structuredClone(config), config, state);
    assert.equal(actual.headers['IF-MATCH'], '"4"'); assert.equal(actual.headers['X-HTTP-Method'], 'MERGE');
    assert.deepEqual(JSON.parse(actual.data), {__metadata:{type:input.entityType}, ...input.patch});
    assert.throws(() => guard(structuredClone(config), config, {attempts: 1}), /INVALID_CONDITIONAL_REQUEST/);
    return {status:412};
  });
  assert.equal(calls,1); assert.equal(response.status,412);
});

test('rejects wildcard versions, staff fields and tampering at the transport boundary', async () => {
  assert.throws(() => buildConditionalRequest({...input,itemEtag:'*'}), /INVALID_CONDITIONAL_REQUEST/);
  assert.throws(() => buildConditionalRequest({...input,patch:{...input.patch,FollowUpStatus:'Done'}}), /INVALID_CONDITIONAL_REQUEST/);
  await assert.rejects(conditionalUpdateOnce(input, async (config,state,guard) => {
    const bad=structuredClone(config); bad.headers['IF-MATCH']='*'; guard(bad,config,state); return {status:204};
  }), /INVALID_CONDITIONAL_REQUEST/);
  await assert.rejects(conditionalUpdateOnce(input, async () => ({status:204})), /INVALID_CONDITIONAL_REQUEST/);
});

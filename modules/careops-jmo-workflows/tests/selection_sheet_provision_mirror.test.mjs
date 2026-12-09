import { test } from 'node:test';
import assert from 'node:assert/strict';
import { provisionMirror } from '../selection_sheet/provision_mirror.mjs';

const binding = { siteUrl: 'https://fictional.sharepoint.com/sites/example', webId: '11111111-1111-1111-1111-111111111111', listId: '22222222-2222-2222-2222-222222222222', identity: 'fictional@example.invalid' };
function fixture() {
  const entries = [], calls = [];
  const state = { target: binding, itemCount: 0, list: { Title: 'JMO workbook mirror', Description: 'Positional source-only workbook mirror.', BaseTemplate: 100, EnableAttachments: false }, fields: [], views: [] };
  const adapter = {
    journal: { read: async () => structuredClone(entries), append: async entry => entries.push(structuredClone(entry)) },
    inspect: async () => structuredClone(state),
    create: async (kind, value) => { calls.push(value); state[kind === 'field' ? 'fields' : 'views'].push(structuredClone(value)); },
    setUnique: async name => { calls.push({ unique: name }); const field = state.fields.find(value => value.name === name); field.xml = field.xml.replace(' Decimals="0"', ' EnforceUniqueValues="TRUE" Decimals="0"'); },
  };
  return { adapter, state, calls, entries };
}
const headers = ['Fictional A', 'Fictional A', ''];

test('creates and reads back all fields, including numeric zero precision', async () => {
  const { adapter, state, calls } = fixture();
  const result = await provisionMirror(adapter, binding, headers);
  assert.deepEqual([result.fieldCount, result.viewCount, calls.length], [8, 1, 10]);
  assert(state.fields.some(field => field.name === 'SourceBinding' && field.type === 'Note' && field.xml.includes('RichText="FALSE"')));
  assert.match(state.fields[0].xml, /Decimals="0"/);
  assert.match(state.fields[0].xml, /Required="TRUE" Indexed="TRUE" EnforceUniqueValues="TRUE"/);
  await provisionMirror(adapter, binding, headers);
  assert.equal(calls.length, 10);
});

test('lost uniqueness acknowledgement resumes from exact saved field without resending', async () => {
  const { adapter, calls, entries } = fixture();
  const setter = adapter.setUnique;
  adapter.setUnique = async (...args) => { await setter(...args); throw new Error('lost unique response'); };
  await assert.rejects(provisionMirror(adapter, binding, headers), /lost unique response/);
  adapter.setUnique = setter;
  await provisionMirror(adapter, binding, headers);
  assert.equal(calls.filter(value => value.unique === 'SourceOrdinal').length, 1);
  assert.equal(entries.filter(entry => entry.key === 'unique:SourceOrdinal' && entry.kind === 'intent').length, 1);
});

test('uncertain uniqueness absent requires manual reconciliation', async () => {
  const { adapter, calls } = fixture();
  const setter = adapter.setUnique;
  adapter.setUnique = async () => { throw new Error('unknown unique response'); };
  await assert.rejects(provisionMirror(adapter, binding, headers), /unknown unique response/);
  adapter.setUnique = setter;
  await assert.rejects(provisionMirror(adapter, binding, headers), /manual reconciliation/);
  assert.equal(calls.filter(value => value.unique).length, 0);
});

test('lost acknowledgement resumes by readback without repeating a send', async () => {
  const { adapter, calls, entries } = fixture();
  const create = adapter.create;
  adapter.create = async (...args) => { await create(...args); throw new Error('lost response'); };
  await assert.rejects(provisionMirror(adapter, binding, headers), /lost response/);
  adapter.create = create;
  await provisionMirror(adapter, binding, headers);
  assert.equal(calls.filter(value => value.name === 'SourceOrdinal').length, 1);
  assert.equal(entries.filter(entry => entry.key === 'field:SourceOrdinal' && entry.kind === 'intent').length, 1);
});

test('uncertain absent send stops all subsequent writes', async () => {
  const { adapter, calls } = fixture();
  const create = adapter.create;
  adapter.create = async () => { throw new Error('unknown'); };
  await assert.rejects(provisionMirror(adapter, binding, headers), /unknown/);
  adapter.create = create;
  await assert.rejects(provisionMirror(adapter, binding, headers), /manual reconciliation/);
  assert.equal(calls.length, 0);
});

test('rejects duplicate fields, wrong List, nonempty List and schema drift', async () => {
  for (const change of [
    state => { state.target.listId = '33333333-3333-3333-3333-333333333333'; },
    state => { state.itemCount = 1; },
    state => { state.list.EnableAttachments = true; },
    state => { state.fields.push({ name: 'SourceOrdinal' }, { name: 'SourceOrdinal' }); },
    state => { state.fields.push({ name: 'SourceOrdinal', xml: 'wrong' }); },
  ]) {
    const { adapter, state, calls } = fixture();
    state.target = structuredClone(binding);
    change(state);
    await assert.rejects(provisionMirror(adapter, binding, headers));
    assert.equal(calls.length, 0);
  }
});

import { test } from 'node:test';
import assert from 'node:assert/strict';
import { MAX_PAYLOAD_BYTES, mirrorKey, mirrorRecord, splitRowPayload, workbookMirrorSchema } from '../selection_sheet/workbook_mirror_schema.mjs';

test('fictional sheet metadata and positional row parts are distinct and reconstructable', () => {
  const sheet = mirrorRecord({ kind: 'sheet', sheetId: 'fictional-sheet', payload: JSON.stringify({ name: 'Empty', rows: 0, columns: 0 }), present: true, version: 'v1' });
  const cells = JSON.stringify(['fictional', null, 7, true]);
  const parts = [cells.slice(0, 8), cells.slice(8)].map((payload, part) => mirrorRecord({ kind: 'row', sheetId: 'fictional-sheet', row: 2, part, partCount: 2, payload, present: true, version: 'v1' }));
  assert.deepEqual(JSON.parse(parts.map(value => value.Payload).join('')), ['fictional', null, 7, true]);
  assert.equal(new Set([sheet.MirrorKey, ...parts.map(value => value.MirrorKey)]).size, 3);
  assert.notEqual(mirrorKey('row', 'fictional-sheet', 2, 0), mirrorKey('row', 'fictional-sheet', 3, 0));
  assert.equal(mirrorKey('workbook', '', 0, 0), 'workbook');
  assert(workbookMirrorSchema.fields.some(field => field.name === 'MirrorKey' && field.unique && field.indexed));
});

test('bounded concatenated keys cannot collide across positions or delimiters', () => {
  const id = 'a'.repeat(120);
  assert.equal(mirrorKey('row', id, 1, 0), `row:${id}:1:0`);
  assert(mirrorKey('row', id, Number.MAX_SAFE_INTEGER, Number.MAX_SAFE_INTEGER).length <= 255);
  assert.notEqual(mirrorKey('row', 'a', 12, 3), mirrorKey('row', 'a', 1, 23));
  assert.notEqual(mirrorKey('sheet', 'a', 0, 0), mirrorKey('row', 'a', 1, 0));
  for (const bad of ['A', 'a:b', 'é', 'a'.repeat(121)]) assert.throws(() => mirrorKey('row', bad, 1, 0));
});

test('offline split preserves emoji and JSON escaping without exceeding the byte bound', () => {
  const serialized = JSON.stringify(['x'.repeat(MAX_PAYLOAD_BYTES - 4) + '😀', 'quote " slash \\', '😀'.repeat(9000)]);
  const parts = splitRowPayload(serialized);
  assert(parts.length > 1);
  assert(parts.every(part => part.isWellFormed() && Buffer.byteLength(part, 'utf8') <= MAX_PAYLOAD_BYTES));
  assert.equal(parts.join(''), serialized);
  assert.deepEqual(JSON.parse(parts.join('')), JSON.parse(serialized));
  assert.deepEqual(splitRowPayload(''), ['']);
  assert.throws(() => splitRowPayload('\ud800'));
});

test('oversized values and ambiguous positions stop before admission', () => {
  const base = { kind: 'row', sheetId: 'fictional', row: 1, part: 0, payload: '', present: true, version: 'v1' };
  for (const change of [{ payload: 'x'.repeat(MAX_PAYLOAD_BYTES + 1) }, { payload: '😀'.repeat(MAX_PAYLOAD_BYTES / 4 + 1) }, { payload: '\ud800' }, { part: 1 }, { row: 0 }, { present: null }, { version: '' }]) {
    assert.throws(() => mirrorRecord({ ...base, ...change }), TypeError);
  }
  assert.throws(() => mirrorKey('sheet', 'fictional', 1, 0));
  assert.throws(() => mirrorKey('workbook', 'fictional', 0, 0));
});

import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { stripTypeScriptTypes } from 'node:module';
import { runInNewContext } from 'node:vm';
import { test } from 'node:test';

import * as schema from '../selection_sheet/workbook_mirror_schema.mjs';
import { rehearseCapture } from '../selection_sheet/workbook_mirror_flow.mjs';

const source = readFileSync(new URL('../selection_sheet/workbook_reader.office.ts', import.meta.url), 'utf8');
const readChunk = runInNewContext(`${stripTypeScriptTypes(source)}\nmain`);

function fictionalWorkbook(sheetId, value) {
  const rows = [[value], ['']];
  const types = [['String'], ['Empty']];
  const worksheet = {
    getId: () => sheetId,
    getName: () => 'Fictional sheet',
    getVisibility: () => 'visible',
    getUsedRange: () => ({ getRowIndex: () => 0, getColumnIndex: () => 0, getRowCount: () => rows.length, getColumnCount: () => 1 }),
    getRangeByIndexes: (start, column, count) => ({
      getValues: () => rows.slice(start, start + count),
      getValueTypes: () => types.slice(start, start + count),
    }),
  };
  return { getWorksheets: () => [worksheet] };
}

function adapter(workbook) {
  const data = new Map();
  return {
    data,
    async source() { return { identity: 'fictional workbook', version: 'fictional version' }; },
    async readChunk(sheet, row) { return readChunk(workbook, sheet, row, 10, 100, 512000); },
    async list() { return { complete: true, items: [...data.values()] }; },
    async put(key, record) { data.set(key, record); },
  };
}

test('fictional reader, flow reference and actual schema reconstruct a long Unicode row', async () => {
  const value = '💚é"\\'.repeat(5000);
  const target = adapter(fictionalWorkbook('sheet-one', value));
  await rehearseCapture(target, schema, 'fictional binding');
  const parts = [...target.data.values()]
    .filter(record => record.RecordKind === 'row' && record.PhysicalRow === 1)
    .sort((a, b) => a.PartIndex - b.PartIndex);
  assert(parts.length > 1);
  assert(parts.every(part => Buffer.byteLength(part.Payload, 'utf8') <= schema.MAX_PAYLOAD_BYTES));
  assert.equal(JSON.parse(parts.map(part => part.Payload).join('')).values[0], value);
  assert.equal(target.data.get('workbook').CaptureState, 'COMPLETE');
});

test('actual schema rejects an unsupported fictional sheet identity before writes', async () => {
  const target = adapter(fictionalWorkbook('unsupported:sheet', 'value'));
  await assert.rejects(rehearseCapture(target, schema, 'fictional binding'));
  assert.equal(target.data.size, 0);
});

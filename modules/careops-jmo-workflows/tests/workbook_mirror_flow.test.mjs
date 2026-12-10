import assert from 'node:assert/strict';
import { test } from 'node:test';
import { blockedDefinition, rehearseCapture } from '../selection_sheet/workbook_mirror_flow.mjs';

// Fictional stand-in for the separately integrated schema module.
const schema = {
  mirrorKey(kind, id, row, part) {
    if (!/^[a-z0-9._{}-]{1,120}$/.test(id)) throw Error('invalid id');
    return `${kind}:${id}:${row}:${part}`;
  },
  splitRowPayload(value) {
    const out = []; let part = '', bytes = 0;
    for (const point of value) { const n = Buffer.byteLength(point); if (bytes + n > 16000) { out.push(part); part = ''; bytes = 0; } part += point; bytes += n; }
    return [...out, part];
  },
  mirrorRecord({ kind, sheetId, row = 0, part = 0, partCount = 1, payload, present, version }) {
    return { MirrorKey: this.mirrorKey(kind, sheetId, row, part), RecordKind: kind, SheetId: sheetId, PhysicalRow: row, PartIndex: part, PartCount: partCount, Payload: payload, SourcePresent: present, SourceVersion: version };
  }
};
const sheets = [
  { id: 'one', name: 'fictional', visibility: 'visible', empty: false, firstRow: 0, firstColumn: 0, rowCount: 3, columnCount: 1 },
  { id: 'two', name: 'empty fictional', visibility: 'hidden', empty: true, firstRow: 0, firstColumn: 0, rowCount: 0, columnCount: 0 }
];
function chunk(index, offset) {
  const values = index === 0 ? [['same'], [''], ['same']] : [];
  const valueTypes = values.map(row => row.map(v => v ? 'String' : 'Empty'));
  const rowParts = values.map((row, i) => ({ physicalRow: i + 1, partIndex: 0, partCount: 1, payload: JSON.stringify({ firstColumn: 0, values: row, valueTypes: valueTypes[i] }) }));
  return { sheets, sheetIndex: index, firstRow: 0, firstColumn: 0, values, valueTypes, rowParts, nextSheetIndex: index + 1, nextRowOffset: 0, complete: index === 1 };
}
function adapter() {
  return { data: new Map(), reads: 0, writes: 0, failWrite: 0, version: 'v1',
    async source() { return { identity: 'fictional', version: this.version }; },
    async readChunk(index, offset) { this.reads++; return chunk(index, offset); },
    async list() { return { complete: true, items: [...this.data.values()] }; },
    async put(key, value) { if (++this.writes === this.failWrite) throw Error('fictional failure'); this.data.set(key, { ...value }); }
  };
}

test('unbound WDL always stops before any connection', () => {
  const flow = blockedDefinition();
  assert.deepEqual(Object.keys(flow.actions), ['Unqualified_whole_workbook']);
  assert.equal(flow.actions.Unqualified_whole_workbook.inputs.runStatus, 'Failed');
  assert.equal(flow.triggers.Scheduled_refresh.runtimeConfiguration.concurrency.runs, 1);
});

test('fictional complete capture preserves duplicates, blanks and empty sheet', async () => {
  const a = adapter(); await rehearseCapture(a, schema, 'fictional binding');
  assert.equal(a.data.get('workbook').CaptureState, 'COMPLETE');
  assert.equal(a.data.get('sheet:two:0:0').SourcePresent, true);
  assert.equal(JSON.parse(a.data.get('row:one:2:0').Payload).values[0], '');
  assert.equal(a.data.get('row:one:1:0').Payload, a.data.get('row:one:3:0').Payload);
  const before = a.writes; a.version = 'v2'; await rehearseCapture(a, schema, 'fictional binding');
  assert.equal(a.writes - before, 2);
});

test('partial writes retain pending and incomplete source cannot publish', async () => {
  const a = adapter(); a.failWrite = 3;
  await assert.rejects(rehearseCapture(a, schema, 'fictional binding'));
  assert.equal(a.data.get('workbook').CaptureState, 'PENDING');
  a.failWrite = 0; await rehearseCapture(a, schema, 'fictional binding');
  assert.equal(a.data.get('workbook').CaptureState, 'COMPLETE');
  const b = adapter(); b.readChunk = async () => ({ ...chunk(0, 0), nextSheetIndex: 0 });
  await assert.rejects(rehearseCapture(b, schema, 'fictional binding'));
  assert.equal(b.writes, 0);
  const c = adapter(); c.source = async function () { return { identity: 'fictional', version: this.reads ? 'v2' : 'v1' }; };
  await assert.rejects(rehearseCapture(c, schema, 'fictional binding'));
  assert.equal(c.writes, 0);
});

test('obsolete records become absent only after complete capture; late drift stays pending', async () => {
  const a = adapter();
  a.data.set('row:old:4:0', { MirrorKey: 'row:old:4:0', SourcePresent: true, Payload: 'fictional' });
  await rehearseCapture(a, schema, 'fictional binding');
  assert.equal(a.data.get('row:old:4:0').SourcePresent, false);
  const b = adapter(); let checks = 0;
  b.source = async () => ({ identity: 'fictional', version: ++checks === 3 ? 'v2' : 'v1' });
  await assert.rejects(rehearseCapture(b, schema, 'fictional binding'));
  assert.equal(b.data.get('workbook').CaptureState, 'PENDING');
});

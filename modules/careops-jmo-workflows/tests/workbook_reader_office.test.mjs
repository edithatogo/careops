import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { stripTypeScriptTypes } from 'node:module';
import { runInNewContext } from 'node:vm';
import { test } from 'node:test';

const script = readFileSync(new URL('../selection_sheet/workbook_reader.office.ts', import.meta.url), 'utf8');
const main = runInNewContext(`${stripTypeScriptTypes(script)}\nmain`);

function sheet(id, visibility, rows, firstRow = 2, firstColumn = 1) {
  const boundary = rows.length ? {
    getRowIndex: () => firstRow, getColumnIndex: () => firstColumn,
    getRowCount: () => rows.length, getColumnCount: () => rows[0].length
  } : undefined;
  return {
    getId: () => id, getName: () => `Fictional ${id}`, getVisibility: () => visibility,
    getUsedRange: (valuesOnly) => { assert.equal(valuesOnly, true); return boundary; },
    getRangeByIndexes: (startRow, startColumn, count, columns) => {
      assert.equal(startColumn, firstColumn); assert.equal(columns, rows[0].length);
      const selected = rows.slice(startRow - firstRow, startRow - firstRow + count);
      return { getValues: () => selected, getValueTypes: () => selected.map(row => row.map(value => value === "" ? "Empty" : typeof value === "string" ? "String" : typeof value === "number" ? "Double" : "Boolean")) };
    }
  };
}

const workbook = { getWorksheets: () => [
  sheet('one', 'visible', [['duplicate', 1], ['', ''], ['duplicate', 1]]),
  sheet('two', 'hidden', [['private fictional', false]], 0, 0),
  sheet('three', 'visible', [])
] };

test('chunks retain duplicate and blank rows, hidden sheets and empty sheet metadata', () => {
  const first = main(workbook, 0, 0, 2, 10, 10000);
  assert.equal(first.sheets.length, 3);
  assert.equal(first.sheets[1].visibility, 'hidden');
  assert.equal(first.sheets[2].empty, true);
  assert.equal(JSON.stringify(first.values), JSON.stringify([['duplicate', 1], ['', '']]));
  assert.equal(first.firstRow, 2);
  const second = main(workbook, first.nextSheetIndex, first.nextRowOffset, 2, 10, 10000);
  assert.equal(JSON.stringify(second.values), JSON.stringify([['duplicate', 1]]));
  const hidden = main(workbook, second.nextSheetIndex, second.nextRowOffset, 2, 10, 10000);
  assert.equal(hidden.firstRow, 0);
  const empty = main(workbook, hidden.nextSheetIndex, hidden.nextRowOffset, 2, 10, 10000);
  assert.equal(empty.values.length, 0);
  assert.equal(empty.complete, true);
});

test('invalid cursor, oversized and incomplete chunks fail without mutations', () => {
  assert.throws(() => main(workbook, 0, 0, 2, 1, 10000));
  assert.throws(() => main(workbook, 0, 0, 2, 10, 10));
  assert.throws(() => main(workbook, 0, 3, 2, 10, 10000));
  const malformed = { getWorksheets: () => [{ ...sheet('x', 'visible', [['a', 'b']]),
    getRangeByIndexes: () => ({ getValues: () => [['a']], getValueTypes: () => [['String', 'String']] }) }] };
  assert.throws(() => main(malformed, 0, 0, 2, 10, 10000));
  assert.equal(Object.keys(workbook).join(','), 'getWorksheets');
});

test('byte limit counts UTF-8 and cell limit reduces chunk size', () => {
  const unicode = { getWorksheets: () => [sheet('utf', 'visible', [['💚', 'é'], ['z', '']])] };
  const result = main(unicode, 0, 0, 10, 2, 10000);
  assert.equal(result.values.length, 1);
  assert.equal(result.nextRowOffset, 1);
  const exactBytes = Buffer.byteLength(JSON.stringify(result), 'utf8');
  assert.throws(() => main(unicode, 0, 0, 10, 2, exactBytes - 1));
  assert.equal(main(unicode, 0, 0, 10, 2, exactBytes).values.length, 1);
});


test('value types preserve reported errors and blank distinctions', () => {
  const fictional = sheet('types', 'hidden', [['#VALUE!', '#VALUE!', '', '']]);
  fictional.getRangeByIndexes = () => ({
    getValues: () => [['#VALUE!', '#VALUE!', '', '']],
    getValueTypes: () => [['Error', 'String', 'Empty', 'String']]
  });
  const result = main({ getWorksheets: () => [fictional] }, 0, 0, 1, 4, 10000);
  assert.equal(JSON.stringify(result.valueTypes), JSON.stringify([['Error', 'String', 'Empty', 'String']]));
  fictional.getRangeByIndexes = () => ({
    getValues: () => [['#VALUE!', '#VALUE!', '', '']], getValueTypes: () => [['Error']]
  });
  assert.throws(() => main({ getWorksheets: () => [fictional] }, 0, 0, 1, 4, 10000));
});


test('long Unicode and escaped row payloads split by UTF-8 code points', () => {
  const content = '💚é"\\\n'.repeat(5000);
  const fictional = { getWorksheets: () => [sheet('long', 'visible', [[content]])] };
  const result = main(fictional, 0, 0, 1, 1, 512000);
  assert.ok(result.rowParts.length > 1);
  assert.ok(result.rowParts.every((part, i) => part.partIndex === i && part.partCount === result.rowParts.length && Buffer.byteLength(part.payload, 'utf8') <= 16000 && part.payload.isWellFormed()));
  const decoded = JSON.parse(result.rowParts.map(part => part.payload).join(''));
  assert.equal(decoded.values[0], content);
  assert.equal(decoded.valueTypes[0], 'String');
  assert.equal(result.rowParts[0].physicalRow, 3);
});

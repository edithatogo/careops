// SPDX-License-Identifier: Apache-2.0
// OFFLINE REFERENCE CONTRACT ONLY. This is not a deployable Power Automate flow.
// The WDL below unconditionally fails before any connection or data access.
// Translating this reference into native actions requires qualified script
// parameters/results, Unicode segmentation, source identity/version, paging,
// permissions, run-history protection and recovery. Publication is non-atomic.

export function blockedDefinition() {
  return {
    $schema: 'https://schema.management.azure.com/providers/Microsoft.Logic/schemas/2016-06-01/workflowdefinition.json#',
    contentVersion: '1.0.0.0',
    parameters: { $authentication: { type: 'SecureObject', defaultValue: {} }, $connections: { type: 'Object', defaultValue: {} } },
    triggers: { Scheduled_refresh: { type: 'Recurrence', recurrence: { frequency: 'Minute', interval: 15 }, runtimeConfiguration: { concurrency: { runs: 1 } } } },
    actions: { Unqualified_whole_workbook: { type: 'Terminate', runAfter: {}, inputs: { runStatus: 'Failed', runError: { code: 'WholeWorkbookFlowNotQualified', message: 'Native whole-workbook capture and publication are not qualified.' } } } },
    outputs: {}
  };
}

const fail = () => { throw new Error('Incomplete or inconsistent fictional workbook capture'); };
const same = (a, b) => JSON.stringify(a) === JSON.stringify(b);

/**
 * Fictional, injected adapter reference for future WDL. No connector operations.
 * adapter methods: source(), readChunk(sheetIndex,rowOffset), list(), put(key,record).
 * schema must supply mirrorKey, mirrorRecord and splitRowPayload from the separate
 * workbook_mirror_schema module. source() must return {identity, version}; native
 * same-file identity and version semantics are not established by this model.
 */
export async function rehearseCapture(adapter, schema, binding, maxChunks = 10000) {
  if (typeof binding !== 'string' || !binding || !Number.isSafeInteger(maxChunks) || maxChunks < 1) fail();
  const start = await adapter.source();
  if (!start || typeof start.identity !== 'string' || !start.identity || typeof start.version !== 'string' || !start.version) fail();
  let sheetIndex = 0, rowOffset = 0, manifest, count = 0, complete = false;
  const records = new Map();
  while (!complete) {
    if (++count > maxChunks) fail();
    const chunk = await adapter.readChunk(sheetIndex, rowOffset);
    if (!chunk || !Array.isArray(chunk.sheets) || !chunk.sheets.length || chunk.sheetIndex !== sheetIndex || !Array.isArray(chunk.values) || !Array.isArray(chunk.valueTypes) || !Array.isArray(chunk.rowParts)) fail();
    if (!manifest) {
      manifest = chunk.sheets;
      const ids = new Set();
      for (const sheet of manifest) {
        if (typeof sheet.id !== 'string') fail();
        const id = sheet.id.toLowerCase();
        if (ids.has(id)) fail();
        ids.add(id);
        const key = schema.mirrorKey('sheet', id, 0, 0);
        records.set(key, schema.mirrorRecord({ kind: 'sheet', sheetId: id, payload: JSON.stringify(sheet), present: true, version: start.version }));
      }
    } else if (!same(manifest, chunk.sheets)) fail();
    const sheet = manifest[sheetIndex];
    if (!sheet || !Number.isSafeInteger(sheet.firstRow) || sheet.firstRow < 0 || !Number.isSafeInteger(sheet.firstColumn) || sheet.firstColumn < 0 || !Number.isSafeInteger(sheet.rowCount) || sheet.rowCount < 0 || !Number.isSafeInteger(sheet.columnCount) || sheet.columnCount < 0 || typeof sheet.empty !== 'boolean' || sheet.empty !== (sheet.rowCount === 0)) fail();
    if (chunk.firstRow !== sheet.firstRow + rowOffset || chunk.firstColumn !== sheet.firstColumn || chunk.values.length !== chunk.valueTypes.length) fail();
    if (sheet.empty ? chunk.values.length !== 0 : chunk.values.length < 1 || sheet.columnCount < 1 || rowOffset + chunk.values.length > sheet.rowCount) fail();
    const id = sheet.id.toLowerCase();
    let partsSeen = 0;
    for (let i = 0; i < chunk.values.length; i++) {
      const values = chunk.values[i], types = chunk.valueTypes[i];
      if (!Array.isArray(values) || !Array.isArray(types) || values.length !== sheet.columnCount || types.length !== sheet.columnCount || values.some(v => !['string', 'number', 'boolean'].includes(typeof v)) || types.some(t => typeof t !== 'string')) fail();
      const payload = JSON.stringify({ firstColumn: sheet.firstColumn, values, valueTypes: types });
      const parts = schema.splitRowPayload(payload);
      const row = sheet.firstRow + rowOffset + i + 1;
      const actual = chunk.rowParts.filter(p => p.physicalRow === row);
      if (actual.length !== parts.length || actual.some((p, index) => p.partIndex !== index || p.partCount !== parts.length || p.payload !== parts[index])) fail();
      partsSeen += actual.length;
      for (let part = 0; part < parts.length; part++) {
        const key = schema.mirrorKey('row', id, row, part);
        if (records.has(key)) fail();
        records.set(key, schema.mirrorRecord({ kind: 'row', sheetId: id, row, part, partCount: parts.length, payload: parts[part], present: true, version: start.version }));
      }
    }
    if (partsSeen !== chunk.rowParts.length) fail();
    const end = sheet.empty || rowOffset + chunk.values.length === sheet.rowCount;
    const expectedSheet = end ? sheetIndex + 1 : sheetIndex;
    const expectedRow = end ? 0 : rowOffset + chunk.values.length;
    const expectedComplete = expectedSheet === manifest.length;
    if (chunk.nextSheetIndex !== expectedSheet || chunk.nextRowOffset !== expectedRow || chunk.complete !== expectedComplete) fail();
    sheetIndex = expectedSheet; rowOffset = expectedRow; complete = expectedComplete;
  }
  if (!same(start, await adapter.source())) fail();
  const existing = await adapter.list();
  if (!existing || existing.complete !== true || !Array.isArray(existing.items)) fail();
  const old = new Map();
  for (const item of existing.items) {
    if (!item || typeof item.MirrorKey !== 'string' || old.has(item.MirrorKey)) fail();
    old.set(item.MirrorKey, item);
  }
  const control = { MirrorKey: 'workbook', RecordKind: 'workbook', SourcePresent: false,
                    SourceVersion: start.version, CaptureBinding: binding, CaptureState: 'PENDING' };
  await adapter.put('workbook', control);
  for (const [key, record] of records) {
    const previous = old.get(key);
    // SourceVersion alone must not cause data writes on a version-only bump.
    if (!previous || previous.SourcePresent !== true || previous.Payload !== record.Payload || previous.PartCount !== record.PartCount) await adapter.put(key, record);
  }
  for (const [key, item] of old) {
    if (key !== 'workbook' && item.SourcePresent === true && !records.has(key)) await adapter.put(key, { ...item, SourcePresent: false });
  }
  if (!same(start, await adapter.source())) fail();
  await adapter.put('workbook', { ...control, CaptureState: 'COMPLETE' });
  return { sheets: manifest.length, records: records.size, sourceVersion: start.version };
}

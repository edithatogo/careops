// SPDX-License-Identifier: Apache-2.0
// Offline values-mirror contract. No SharePoint provisioning or workbook reads.
// Conservative local bound, not a claim about the native List limit.
export const MAX_PAYLOAD_BYTES = 16000;
export const workbookMirrorSchema = {
  edition: 1,
  fields: [
    { name: 'MirrorKey', type: 'Text', required: true, indexed: true, unique: true },
    { name: 'RecordKind', type: 'Text', required: true },
    { name: 'SheetId', type: 'Text' },
    { name: 'PhysicalRow', type: 'Number' },
    { name: 'PartIndex', type: 'Number' },
    { name: 'PartCount', type: 'Number' },
    { name: 'Payload', type: 'Note', richText: false },
    { name: 'SourcePresent', type: 'Boolean' },
    { name: 'SourceVersion', type: 'Text' },
    { name: 'CaptureBinding', type: 'Note', richText: false },
    { name: 'CaptureState', type: 'Text' },
  ],
  defaultView: { filter: { field: 'SourcePresent', equals: true }, order: ['MirrorKey'], paged: true },
  // Sheet records encode name, visibility and used-range origin/dimensions;
  // row parts concatenate in order into typed positional JSON. A workbook
  // control record binds capture configuration and version and records state.
  // Physical row positions can change when users sort or insert rows. This is
  // a values mirror, not formula, style, merged-cell or workbook fidelity.
  // Native field, unique-index, pagination, access and List limits are unqualified.
};

export function mirrorKey(kind, sheetId, row, part) {
  if (kind === 'workbook') {
    if (sheetId !== '' || row !== 0 || part !== 0) throw new TypeError('Invalid workbook control position');
    return 'workbook';
  }
  // A restricted, already-canonical ID avoids delimiter and case collisions in
  // potentially case-insensitive native uniqueness. Unsupported IDs must stop.
  if (!['sheet', 'row'].includes(kind) || typeof sheetId !== 'string' || !/^[a-z0-9._{}-]{1,120}$/.test(sheetId) ||
      !Number.isSafeInteger(row) || !Number.isSafeInteger(part) || part < 0 ||
      (kind === 'sheet' ? row !== 0 || part !== 0 : row < 1)) throw new TypeError('Invalid source position');
  // Standard flow string concatenation and integer-to-string conversion suffice.
  return `${kind}:${sheetId}:${row}:${part}`;
}

// Offline preparation only: concatenate the returned strings to recover input.
export function splitRowPayload(serialized) {
  if (typeof serialized !== 'string' || !serialized.isWellFormed()) throw new TypeError('Invalid Unicode payload');
  const parts = [];
  let current = '', bytes = 0;
  for (const point of serialized) {
    const size = Buffer.byteLength(point, 'utf8');
    if (bytes + size > MAX_PAYLOAD_BYTES) { parts.push(current); current = ''; bytes = 0; }
    current += point; bytes += size;
  }
  parts.push(current);
  return parts;
}

export function mirrorRecord({ kind, sheetId = '', row = 0, part = 0, partCount = 1, payload, present, version }) {
  const key = mirrorKey(kind, sheetId, row, part);
  if (!Number.isSafeInteger(partCount) || partCount < 1 || part >= partCount || (kind !== 'row' && partCount !== 1)) throw new TypeError('Invalid part count');
  if (typeof payload !== 'string' || !payload.isWellFormed() || Buffer.byteLength(payload, 'utf8') > MAX_PAYLOAD_BYTES) throw new TypeError('Invalid or oversized payload');
  if (typeof present !== 'boolean' || typeof version !== 'string' || !version || version.length > 255 || !version.isWellFormed()) throw new TypeError('Source presence and version required');
  return { MirrorKey: key, RecordKind: kind, SheetId: sheetId, PhysicalRow: row, PartIndex: part,
    PartCount: partCount, Payload: payload, SourcePresent: present, SourceVersion: version };
}

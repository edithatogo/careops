/**
 * Read one bounded chunk from the values-only used ranges of all worksheets.
 * Reinvoke with nextSheetIndex/nextRowOffset until complete. The caller must
 * verify a stable workbook version and consistent manifest across all calls.
 * This captures values only, not formulas, formatting or XLSX fidelity.
 * Trailing wholly blank and formatting-only cells are outside this boundary.
 */
interface SheetBoundary {
  id: string;
  name: string;
  visibility: string;
  empty: boolean;
  firstRow: number;
  firstColumn: number;
  rowCount: number;
  columnCount: number;
}

interface RowPart {
  physicalRow: number;
  partIndex: number;
  partCount: number;
  payload: string;
}

interface WorkbookChunk {
  sheets: SheetBoundary[];
  sheetIndex: number;
  firstRow: number;
  firstColumn: number;
  values: (string | number | boolean)[][];
  valueTypes: ExcelScript.RangeValueType[][];
  rowParts: RowPart[];
  nextSheetIndex: number;
  nextRowOffset: number;
  complete: boolean;
}

// Count encoded UTF-8 without depending on browser or Node APIs.
function utf8Bytes(value: string): number {
  let valueTypes: ExcelScript.RangeValueType[][] = [];
  let count = 0;
  for (let i = 0; i < value.length; i++) {
    const c = value.charCodeAt(i);
    if (c < 0x80) count += 1;
    else if (c < 0x800) count += 2;
    else if (c >= 0xd800 && c <= 0xdbff && i + 1 < value.length &&
             value.charCodeAt(i + 1) >= 0xdc00 && value.charCodeAt(i + 1) <= 0xdfff) {
      count += 4;
      i++;
    } else count += 3;
  }
  return count;
}

// Split serialized JSON on Unicode code-point boundaries using a conservative
// 16,000-byte limit. Native Office Scripts and List behavior remain unqualified.
function rowPayloadParts(serialized: string): string[] {
  const parts: string[] = [];
  let part = "";
  let bytes = 0;
  for (let i = 0; i < serialized.length; i++) {
    let point = serialized.charAt(i);
    const c = serialized.charCodeAt(i);
    if (c >= 0xd800 && c <= 0xdbff && i + 1 < serialized.length &&
        serialized.charCodeAt(i + 1) >= 0xdc00 && serialized.charCodeAt(i + 1) <= 0xdfff) {
      point += serialized.charAt(++i);
    }
    const size = utf8Bytes(point);
    if (bytes + size > 16000) { parts.push(part); part = ""; bytes = 0; }
    part += point;
    bytes += size;
  }
  parts.push(part);
  return parts;
}

function main(workbook: ExcelScript.Workbook, sheetIndex: number, rowOffset: number,
              maxRows: number, maxCells: number, maxBytes: number): WorkbookChunk {
  const sheets = workbook.getWorksheets();
  if (!Number.isInteger(sheetIndex) || sheetIndex < 0 || sheetIndex >= sheets.length ||
      !Number.isInteger(rowOffset) || rowOffset < 0 ||
      !Number.isInteger(maxRows) || maxRows < 1 || maxRows > 2000 ||
      !Number.isInteger(maxCells) || maxCells < 1 || maxCells > 100000 ||
      !Number.isInteger(maxBytes) || maxBytes < 1 || maxBytes > 512000) {
    throw new Error("Invalid cursor or chunk limit");
  }
  const boundaries: SheetBoundary[] = sheets.map((sheet: ExcelScript.Worksheet): SheetBoundary => {
    const range = sheet.getUsedRange(true);
    return {
      id: sheet.getId(), name: sheet.getName(), visibility: String(sheet.getVisibility()),
      empty: range === undefined,
      firstRow: range === undefined ? 0 : range.getRowIndex(),
      firstColumn: range === undefined ? 0 : range.getColumnIndex(),
      rowCount: range === undefined ? 0 : range.getRowCount(),
      columnCount: range === undefined ? 0 : range.getColumnCount()
    };
  });
  const current = boundaries[sheetIndex];
  if ((current.empty && rowOffset !== 0) || (!current.empty && rowOffset >= current.rowCount)) {
    throw new Error("Cursor outside used range");
  }
  let values: (string | number | boolean)[][] = [];
  let valueTypes: ExcelScript.RangeValueType[][] = [];
  let count = 0;
  if (!current.empty) {
    if (current.columnCount < 1 || current.columnCount > maxCells) {
      throw new Error("Single row exceeds cell limit");
    }
    count = Math.min(maxRows, Math.floor(maxCells / current.columnCount), current.rowCount - rowOffset);
    const range = sheets[sheetIndex].getRangeByIndexes(current.firstRow + rowOffset,
      current.firstColumn, count, current.columnCount);
    values = range.getValues();
    valueTypes = range.getValueTypes();
    if (values.length !== count || values.some((row: (string | number | boolean)[]) => row.length !== current.columnCount) ||
        valueTypes.length !== count || valueTypes.some((row: ExcelScript.RangeValueType[]) => row.length !== current.columnCount)) {
      throw new Error("Incomplete worksheet chunk");
    }
  }
  const rowParts: RowPart[] = [];
  for (let i = 0; i < values.length; i++) {
    const serialized = JSON.stringify({ firstColumn: current.firstColumn, values: values[i], valueTypes: valueTypes[i] });
    const parts = rowPayloadParts(serialized);
    for (let j = 0; j < parts.length; j++) {
      rowParts.push({ physicalRow: current.firstRow + rowOffset + i + 1,
                      partIndex: j, partCount: parts.length, payload: parts[j] });
    }
  }
  const nextRowOffset = rowOffset + count;
  const nextSheet = current.empty || nextRowOffset === current.rowCount;
  const nextSheetIndex = nextSheet ? sheetIndex + 1 : sheetIndex;
  const result: WorkbookChunk = {
    sheets: boundaries, sheetIndex, firstRow: current.firstRow + rowOffset,
    firstColumn: current.firstColumn, values, valueTypes, rowParts, nextSheetIndex,
    nextRowOffset: nextSheet ? 0 : nextRowOffset, complete: nextSheetIndex === sheets.length
  };
  if (utf8Bytes(JSON.stringify(result)) > maxBytes) throw new Error("Chunk exceeds byte limit");
  return result;
}

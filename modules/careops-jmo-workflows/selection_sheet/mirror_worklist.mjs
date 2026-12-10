// Offline definition only. Qualify native field limits, connector behaviour and access before use.
import { xml } from './worklist.mjs';

function field(name, title, type, extra = {}) {
  const attributes = { Type: type, Name: name, StaticName: name, DisplayName: title, ...extra };
  const schema = Object.entries(attributes).map(([key, value]) => `${key}="${xml(value)}"`).join(' ');
  return { name, title, type, xml: `<Field ${schema}></Field>` };
}

export function mirrorWorklist(headers) {
  if (!Array.isArray(headers) || !headers.length || headers.length > 999) throw new TypeError('Expected 1 to 999 column headers');
  const source = headers.map((header, index) => {
    if (typeof header !== 'string' || /[^\u0009\u000a\u000d\u0020-\ud7ff\ue000-\ufffd\u{10000}-\u{10ffff}]/u.test(header)) {
      throw new TypeError(`Invalid XML header at position ${index + 1}`);
    }
    const ordinal = String(index + 1).padStart(3, '0');
    const label = Array.from(header.trim() || 'Unnamed column').slice(0, 200).join('');
    return field(`Source${ordinal}`, `${ordinal} - ${label}`, 'Note', { RichText: 'FALSE', NumLines: '6' });
  });
  return {
    edition: 1,
    list: { Title: 'JMO workbook mirror', Description: 'Positional source-only workbook mirror.', BaseTemplate: 100, EnableAttachments: false },
    fields: [
      field('SourceOrdinal', 'Source ordinal', 'Number', { Required: 'TRUE', Indexed: 'TRUE', EnforceUniqueValues: 'TRUE', Decimals: '0' }),
      field('SourcePresent', 'Source present', 'Boolean'),
      field('SourceVersion', 'Source version', 'Text'),
      field('SourceBinding', 'Source binding', 'Note', { RichText: 'FALSE', NumLines: '6' }),
      field('SourceReconciledAt', 'Source reconciled at', 'Text'),
      ...source,
    ],
    views: [{
      Title: 'Present positions', ViewFields: { results: ['SourceOrdinal', ...source.map(column => column.name)] },
      Query: '<Where><Eq><FieldRef Name="SourcePresent"/><Value Type="Boolean">1</Value></Eq></Where><OrderBy><FieldRef Name="SourceOrdinal" Ascending="TRUE"/></OrderBy>',
      Paged: true, RowLimit: 50, PersonalView: false, SetAsDefaultView: true,
    }],
  };
}

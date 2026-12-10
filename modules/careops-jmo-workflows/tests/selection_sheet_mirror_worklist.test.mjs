import { test } from 'node:test';
import assert from 'node:assert/strict';
import { mirrorWorklist } from '../selection_sheet/mirror_worklist.mjs';

test('all fictional columns retain positions, including duplicate and blank labels', () => {
  const headers = Array.from({ length: 119 }, (_, i) => `Fictional ${i + 1}`);
  headers[0] = 'A & "B"'; headers[1] = headers[0]; headers[2] = '';
  const mirror = mirrorWorklist(headers);
  assert.equal(mirror.fields.length, 124);
  assert.match(mirror.fields[0].xml, /Required="TRUE" Indexed="TRUE" EnforceUniqueValues="TRUE"/);
  assert.deepEqual(mirror.fields.slice(1, 3).map(field => field.type), ['Boolean', 'Text']);
  assert.equal(mirror.fields.at(-1).name, 'Source119');
  assert.equal(mirror.fields[3].name, 'SourceBinding');
  assert.equal(mirror.fields[4].name, 'SourceReconciledAt');
  assert.equal(mirror.fields[4].type, 'Text');
  assert.match(mirror.fields[5].xml, /A &amp; &quot;B&quot;/);
  assert.notEqual(mirror.fields[5].title, mirror.fields[6].title);
  assert.match(mirror.fields[7].title, /Unnamed column/);
  assert(mirror.fields.slice(5).every(field => field.type === 'Note' && field.xml.includes('RichText="FALSE"')));
  assert.equal(mirror.views[0].ViewFields.results.length, 120);
  assert.match(mirror.views[0].Query, /SourcePresent.*Boolean">1/);
  assert.equal(mirror.views[0].SetAsDefaultView, true);
  assert(!('rules' in mirror));
});

test('invalid header shapes and XML characters fail explicitly', () => {
  for (const invalid of [[], [null], ['bad\u0000header'], ['\ud800'], Array(1000).fill('x')]) {
    assert.throws(() => mirrorWorklist(invalid), TypeError);
  }
});

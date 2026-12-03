// SPDX-License-Identifier: Apache-2.0
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { prepare, run } from '../tools/clinical-registries/owner-bundle.mjs';

function fixture() {
  const row = item => ({ item, etag: 'fictional-etag' });
  const view = { Title: 'Default', DefaultView: true, ServerRelativeUrl: '/fictional/view.aspx', fieldNames: ['Title'], ViewQuery: '' };
  const field = { InternalName: 'Title', TypeAsString: 'Text', SchemaXml: '<Field Name="Title" />' };
  return { kind: 'cqr-fictional-owner-input-v1', capturedAt: '2026-11-15T01:00:00Z', siteOrigin: 'https://example.invalid', nativeWrites: 0,
    realRegistryPopulation: 'deferred', operationalSourceCollection: 'deferred', restrictedUserTesting: 'deferred',
    retainedEvidence: { fixture: '../evidence.json' }, lists: [
      { identity: { Title: 'Registry' }, fields: [field], views: [view], rows: [
        row({ Id: 1, Title: 'FICTIONAL local', RegistryKey: 'fiction:registry:a', NextReviewDate: '2026-11-14T00:00:00Z' }),
        row({ Id: 2, Title: 'FICTIONAL external', RegistryKey: 'fiction:registry:b', NextReviewDate: null }) ] },
      { identity: { Title: 'Participation' }, fields: [field], views: [view], rows: [
        row({ Id: 1, Title: 'FICTIONAL one', ParticipationKey: 'fiction:episode:1', RegistryKey: 'fiction:registry:a', ParticipationState: '=example', PeriodStart: '2026-01-01T00:00:00Z' }),
        row({ Id: 2, Title: 'FICTIONAL two', ParticipationKey: 'fiction:episode:2', RegistryKey: 'fiction:registry:b', SiteServiceRef: 'fiction:site:south', PeriodStart: '2025-01-01T00:00:00Z' }),
        row({ Id: 3, Title: 'FICTIONAL three', ParticipationKey: 'fiction:episode:3', RegistryKey: 'fiction:registry:b', SiteServiceRef: 'fiction:site:south', PeriodStart: '2026-01-01T00:00:00Z', PredecessorParticipationKey: 'fiction:episode:2' }),
        row({ Id: 4, Title: 'FICTIONAL four', ParticipationKey: 'fiction:episode:4', RegistryKey: 'fiction:registry:b', NextReviewDate: '2026-11-15T00:00:00Z' }) ] }
    ] };
}

test('refresh preserves joins, unknown dates and deterministic private output', () => {
  const base = fs.mkdtempSync(path.join(os.tmpdir(), 'cqr-owner-bundle-'));
  const inputs = path.join(base, 'inputs'); fs.mkdirSync(inputs);
  const source = path.join(inputs, 'input.json'); fs.writeFileSync(source, JSON.stringify(fixture()));
  fs.writeFileSync(path.join(base, 'evidence.json'), '{"fixture":true}\n');
  const first = path.join(base, 'bundle-a'), second = path.join(base, 'bundle-b');
  assert.deepEqual(run({ inputPath: source, outputPath: first, asOf: '2026-11-15' }),
    { status: 'created', registries: 2, participations: 4, fieldDefinitions: 2, viewDefinitions: 2, files: 7 });
  run({ inputPath: source, outputPath: second, asOf: '2026-11-15' });
  for (const name of fs.readdirSync(first)) assert.equal(fs.readFileSync(path.join(first, name), 'utf8'), fs.readFileSync(path.join(second, name), 'utf8'), name);
  const snapshot = JSON.parse(fs.readFileSync(path.join(first, 'snapshot.json')));
  const evidence = JSON.parse(fs.readFileSync(path.join(first, 'evidence-index.json')));
  assert(evidence.integrationExamples.every(e => e.nativeLinkVerified === false &&
    (e.status === 'local_fixture_example_only' ? Boolean(e.sourceSha256 && e.targetKey) : e.status === 'unknown_not_bound' && e.targetKey === null)));
  assert.equal(snapshot.registries.find(r => r.key === 'fiction:registry:b').reviewDate, null);
  assert.equal(snapshot.registries.find(r => r.key === 'fiction:registry:a').reviewBucket, 'overdue');
  assert.equal(snapshot.registries.find(r => r.key === 'fiction:registry:b').episodes.find(e => e.key === 'fiction:episode:4').reviewBucket, 'today');
  assert.match(fs.readFileSync(path.join(first, 'snapshot.csv'), 'utf8'), /"'=example"/);
  const before = fs.readFileSync(path.join(first, 'snapshot.json'), 'utf8');
  assert.throws(() => run({ inputPath: source, outputPath: first, asOf: '2026-11-15' }), /EEXIST/);
  assert.equal(fs.readFileSync(path.join(first, 'snapshot.json'), 'utf8'), before);
});

test('rejects non-fictional records, broken joins and invalid dates', () => {
  const real = fixture(); real.lists[0].rows[0].item.Title = 'A real registry';
  assert.throws(() => prepare(real, '2026-11-15', []), /FICTIONAL_KEY_OR_TITLE_INVALID/);
  const broken = fixture(); broken.lists[1].rows[0].item.RegistryKey = 'fiction:registry:missing';
  assert.throws(() => prepare(broken, '2026-11-15', []), /MISSING_REGISTRY_PARENT/);
  assert.throws(() => prepare(fixture(), '2026-02-30', []), /INVALID_DATE/);
});

// SPDX-License-Identifier: Apache-2.0
// A private, fictional-data-only snapshot. This tool never contacts a service.
import fs from 'node:fs';
import path from 'node:path';
import { createHash } from 'node:crypto';
import { fileURLToPath } from 'node:url';

const moduleRoot = fs.realpathSync(path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..'));
function repositoryRoot(start) {
  let current = start;
  while (true) {
    if (fs.existsSync(path.join(current, '.git'))) return fs.realpathSync(current);
    const parent = path.dirname(current);
    if (parent === current) return start;
    current = parent;
  }
}
const repository = repositoryRoot(moduleRoot);
const digest = bytes => createHash('sha256').update(bytes).digest('hex');
const json = value => `${JSON.stringify(value, null, 2)}\n`;
const unknown = value => value === null || value === undefined || value === '' ? null : value;

function dateOnly(value) {
  if (unknown(value) === null) return null;
  const match = /^(\d{4}-\d{2}-\d{2})(?:T.*)?$/.exec(value);
  if (!match || !Number.isFinite(Date.parse(`${match[1]}T00:00:00Z`)) ||
      new Date(`${match[1]}T00:00:00Z`).toISOString().slice(0, 10) !== match[1]) {
    throw Error('INVALID_DATE');
  }
  return match[1];
}

function bucket(value, asOf) {
  const date = dateOnly(value);
  return date === null ? 'unknown' : date < asOf ? 'overdue' : date === asOf ? 'today' : 'future';
}

function csvCell(value) {
  let text = value === null || value === undefined ? '' : String(value);
  if (/^[\s]*[=+\-@]/.test(text)) text = `'${text}`;
  return `"${text.replaceAll('"', '""')}"`;
}

function relativeLink(from, target) {
  return path.relative(from, target).split(path.sep).map(encodeURIComponent).join('/');
}

function within(parent, child) {
  const rel = path.relative(parent, child);
  return rel === '' || (!rel.startsWith(`..${path.sep}`) && rel !== '..' && !path.isAbsolute(rel));
}

function viewLink(list, origin, preferred) {
  const view = list.views.find(v => v.Title === preferred) || list.views.find(v => v.DefaultView);
  if (!view?.ServerRelativeUrl) return null;
  const result = new URL(view.ServerRelativeUrl, origin);
  if (result.origin !== origin || result.username || result.password) throw Error('VIEW_ORIGIN_MISMATCH');
  return result.href;
}

function localLinkExamples(registryKey) {
  const definitions = [
    { targetKind: 'RIMS publication', file: 'modules/careops-rims/examples/module-reference-demo/input.json',
      select: value => value.snapshot?.publications?.find(p => p.CanonicalKey?.startsWith('fictional:') && /^fictional/i.test(p.Title || ''))?.CanonicalKey },
    { targetKind: 'Clinical Hub meeting', file: 'modules/clinical-hub-core/tests/fixtures/pack_preflight.json',
      select: value => /^SYN-/.test(value.meeting_id || '') && /^synthetic/.test(value.pack_source || '') ? value.meeting_id : null },
  ];
  return definitions.map(definition => {
    const file = path.join(repository, definition.file);
    if (!fs.existsSync(file)) return { registryKey, targetKind: definition.targetKind, targetKey: null, status: 'unknown_not_bound', nativeLinkVerified: false };
    const bytes = fs.readFileSync(file), targetKey = definition.select(JSON.parse(bytes)) || null;
    return { registryKey, targetKind: definition.targetKind, targetKey,
      status: targetKey ? 'local_fixture_example_only' : 'unknown_not_bound',
      sourceFixture: definition.file, sourceSha256: digest(bytes), nativeLinkVerified: false };
  });
}

export function prepare(input, asOf, evidence) {
  if (input?.kind !== 'cqr-fictional-owner-input-v1' || input.nativeWrites !== 0 ||
      !Array.isArray(input.lists) || input.lists.length !== 2 ||
      input.realRegistryPopulation !== 'deferred' || input.operationalSourceCollection !== 'deferred' ||
      input.restrictedUserTesting !== 'deferred') throw Error('FICTIONAL_INPUT_REQUIRED');
  if (typeof input.capturedAt !== 'string' || !Number.isFinite(Date.parse(input.capturedAt))) throw Error('CAPTURE_TIME_REQUIRED');
  if (dateOnly(asOf) !== asOf) throw Error('AS_OF_DATE_REQUIRED');
  const origin = new URL(input.siteOrigin);
  if (origin.protocol !== 'https:' || origin.origin !== input.siteOrigin || origin.username || origin.password) {
    throw Error('SITE_ORIGIN_INVALID');
  }
  const [registryList, participationList] = input.lists;
  if (registryList.rows?.length !== 2 || participationList.rows?.length !== 4 ||
      ![registryList, participationList].every(l => Array.isArray(l.fields) && Array.isArray(l.views))) {
    throw Error('SIX_SELECTED_FIXTURES_REQUIRED');
  }
  const keys = new Set();
  const check = (row, keyName) => {
    const item = row?.item;
    if (!item || typeof item.Title !== 'string' || !item.Title.startsWith('FICTIONAL') ||
        typeof item[keyName] !== 'string' || !item[keyName].startsWith('fiction:') || keys.has(item[keyName])) {
      throw Error('FICTIONAL_KEY_OR_TITLE_INVALID');
    }
    keys.add(item[keyName]);
    return item;
  };
  const registries = registryList.rows.map(row => {
    const r = check(row, 'RegistryKey');
    return { key: r.RegistryKey, title: r.Title, operatorModel: unknown(r.OperatorModel),
      classification: unknown(r.Classification), operatingStatus: unknown(r.OperatingStatus),
      reviewDate: dateOnly(r.NextReviewDate), reviewBucket: bucket(r.NextReviewDate, asOf),
      reportingDueDate: dateOnly(r.ReportingDueDate), sourceItemId: r.Id, sourceVersion: unknown(r.OData__UIVersionString), episodes: [] };
  });
  const episodes = participationList.rows.map(row => {
    const r = check(row, 'ParticipationKey');
    return { key: r.ParticipationKey, registryKey: r.RegistryKey, title: r.Title,
      siteService: unknown(r.SiteServiceRef), state: unknown(r.ParticipationState),
      periodStart: dateOnly(r.PeriodStart), periodEnd: dateOnly(r.PeriodEnd),
      predecessorKey: unknown(r.PredecessorParticipationKey), reviewDate: dateOnly(r.NextReviewDate),
      reviewBucket: bucket(r.NextReviewDate, asOf), reportingDueDate: dateOnly(r.ReportingDueDate),
      sourceItemId: r.Id, sourceVersion: unknown(r.OData__UIVersionString) };
  });
  const registryByKey = new Map(registries.map(r => [r.key, r]));
  const episodeByKey = new Map(episodes.map(e => [e.key, e]));
  for (const e of episodes) {
    const parent = registryByKey.get(e.registryKey);
    if (!parent) throw Error('MISSING_REGISTRY_PARENT');
    if (e.predecessorKey) {
      const previous = episodeByKey.get(e.predecessorKey);
      if (!previous || previous.key === e.key || previous.registryKey !== e.registryKey ||
          (previous.siteService && e.siteService && previous.siteService !== e.siteService)) {
        throw Error('INVALID_PREDECESSOR');
      }
    }
    parent.episodes.push(e);
  }
  for (const r of registries) r.episodes.sort((a, b) => (a.periodStart || '9999').localeCompare(b.periodStart || '9999') || a.key.localeCompare(b.key));
  registries.sort((a, b) => a.key.localeCompare(b.key));
  const snapshot = { kind: 'cqr-fictional-operator-snapshot-v1', fictional: true, asOfBrisbane: asOf,
    capturedAt: input.capturedAt, counts: { registries: registries.length, participations: episodes.length },
    registryView: viewLink(registryList, origin.origin, 'CQR N06 Fictional Registry Navigation'),
    participationView: viewLink(participationList, origin.origin, 'CQR N06 Fictional Episode Assurance'), registries };
  const recovery = { kind: 'cqr-fictional-recovery-manifest-v1', capturedAt: input.capturedAt,
    scope: 'portable definitions and fictional payloads; native reconstruction not established',
    caution: 'System fields, source identifiers, view filters and formatter links require target-specific reconciliation before native use.',
    lists: input.lists.map(l => ({ sourceTitle: l.identity?.Title, fields: l.fields, views: l.views,
      fictionalRows: l.rows.map(r => r.item), systemManaged: ['Title', 'ContentType', 'Attachments'] })) };
  const linkExamples = localLinkExamples(registries[0].key);
  const index = { kind: 'cqr-fictional-review-evidence-index-v1', capturedAt: input.capturedAt,
    evidence, integrationExamples: linkExamples, monitoring: 'on-demand result retained; no schedule or notification asserted',
    restrictions: ['real registry population deferred', 'operational-source collection deferred', 'restricted-user testing deferred'] };
  return { snapshot, recovery, index };
}

function render(snapshot, index, inputHash) {
  const lines = ['# Fictional clinical registries — operator snapshot', '',
    `As at ${snapshot.asOfBrisbane} (Brisbane); selected source captured ${snapshot.capturedAt}.`, '',
    `Registries: ${snapshot.counts.registries}. Participation episodes: ${snapshot.counts.participations}.`, '',
    `Registry navigation: ${snapshot.registryView ? `[Open registry view](${snapshot.registryView})` : 'Unknown'}`,
    `Participation navigation: ${snapshot.participationView ? `[Open participation view](${snapshot.participationView})` : 'Unknown'}`, ''];
  const csv = [['kind', 'key', 'registry_key', 'title', 'state', 'period_start', 'period_end', 'predecessor', 'review_date', 'review_bucket', 'reporting_due']];
  for (const r of snapshot.registries) {
    lines.push(`## ${r.title}`, '', `Key: ${r.key}. Operator: ${r.operatorModel || 'Unknown'}. Classification: ${r.classification || 'Unknown'}.`,
      `Review: ${r.reviewDate || 'Unknown'} (${r.reviewBucket}). Reporting due: ${r.reportingDueDate || 'Unknown'}.`, '');
    csv.push(['registry', r.key, r.key, r.title, r.operatingStatus, null, null, null, r.reviewDate, r.reviewBucket, r.reportingDueDate]);
    for (const e of r.episodes) {
      lines.push(`- ${e.title}: ${e.state || 'Unknown'}; ${e.periodStart || 'Unknown'} to ${e.periodEnd || 'Unknown'}; predecessor ${e.predecessorKey || 'None recorded'}; review ${e.reviewDate || 'Unknown'} (${e.reviewBucket}); reporting due ${e.reportingDueDate || 'Unknown'}.`);
      csv.push(['participation', e.key, e.registryKey, e.title, e.state, e.periodStart, e.periodEnd, e.predecessorKey, e.reviewDate, e.reviewBucket, e.reportingDueDate]);
    }
    lines.push('');
  }
  lines.push('Dates are recorded values, not compliance findings. Unknown values remain unknown.');
  const review = ['# Fictional clinical registries — technical review', '',
    `Input SHA-256: ${inputHash}. Captured: ${snapshot.capturedAt}.`, '',
    'The receipts below, where available, document the selected standards, owner-only handoff and shared-evidence work. Their presence does not establish clinical or operational acceptance.', ''];
  for (const e of index.evidence) review.push(`- ${e.label}: ${e.present ? `[receipt](${e.link}) — SHA-256 ${e.sha256}` : 'Unavailable at the recorded path'}.`);
  const recovery = index.evidence.find(e => e.label === 'recovery')?.detail;
  const form = index.evidence.find(e => e.label === 'form')?.detail;
  if (recovery) review.push('', `Isolated recovery readback matched ${recovery.fields} field bindings and selected attributes, ${recovery.views} views and ${recovery.fictionalRows} fictional records. It did not establish byte-for-byte field schema parity. Formatted views retain existing PPG evidence references; one return link uses the isolated default view.`);
  if (form) review.push(`Owner form: ${form.createAndSave}; edit form ${form.editForm}; edit/save ${form.editAndSave}.`);
  review.push('', '## Local-only integration examples', '');
  for (const e of index.integrationExamples) review.push(`- ${e.targetKind}: ${e.targetKey || 'Unknown'} (${e.status}); native link not verified.`);
  review.push('', 'The recovery manifest alone is portable evidence; a linked native receipt is needed for any isolated restore claim.',
    'The evidence-change detector was demonstrated on demand; no schedule or notification is asserted.',
    'Real registry population, operational-source collection and restricted-user testing remain deferred.');
  return { markdown: `${lines.join('\n')}\n`, csv: `${csv.map(row => row.map(csvCell).join(',')).join('\n')}\n`, review: `${review.join('\n')}\n` };
}

export function run({ inputPath, outputPath, asOf }) {
  if (!path.isAbsolute(inputPath) || !path.isAbsolute(outputPath)) throw Error('ABSOLUTE_PATHS_REQUIRED');
  const parent = fs.realpathSync(path.dirname(outputPath));
  const output = path.join(parent, path.basename(outputPath));
  if (within(repository, output)) throw Error('PRIVATE_OUTPUT_OUTSIDE_REPOSITORY_REQUIRED');
  const inputFile = fs.realpathSync(inputPath);
  const raw = fs.readFileSync(inputFile), input = JSON.parse(raw);
  const inputBase = path.dirname(inputFile), evidenceRoot = fs.realpathSync(path.dirname(inputBase));
  const evidence = Object.entries(input.retainedEvidence || {}).sort(([a], [b]) => a.localeCompare(b)).map(([label, relative]) => {
    if (typeof relative !== 'string' || path.isAbsolute(relative)) throw Error('EVIDENCE_REFERENCE_INVALID');
    const target = path.resolve(inputBase, relative);
    if (!within(evidenceRoot, target)) throw Error('EVIDENCE_REFERENCE_OUTSIDE_ROOT');
    if (!fs.existsSync(target)) return { label, present: false };
    const resolved = fs.realpathSync(target);
    if (!within(evidenceRoot, resolved) || !fs.statSync(resolved).isFile()) throw Error('EVIDENCE_REFERENCE_OUTSIDE_ROOT');
    const bytes = fs.readFileSync(resolved);
    let detail;
    if (label === 'recovery' || label === 'form') {
      const value = JSON.parse(bytes);
      if (label === 'recovery' && value.kind === 'cqr-typed-recovery-replay-verification-v1' && value.status === 'read_only_replay_matched' &&
          value.externalPpgReferencesRetained === true && value.episodeBackLink === 'isolated registry default view' &&
          ['fields', 'views', 'fictionalRows'].every(key => Number.isSafeInteger(value[key]) && value[key] >= 0)) {
        detail = { fields: value.fields, views: value.views, fictionalRows: value.fictionalRows };
      }
      if (label === 'form' && value.kind === 'cqr-isolated-owner-form-ui-verification-v1' &&
          value.createAndSave === 'verified_in_signed_in_owner_session_and_native_readback' &&
          value.editForm === 'rendered_with_saved_values' && value.editAndSave === 'not_tested') {
        detail = { createAndSave: 'verified on an isolated fictional list', editForm: 'rendered', editAndSave: 'not tested' };
      }
    }
    return { label, present: true, sha256: digest(bytes), link: relativeLink(output, resolved), ...(detail ? { detail } : {}) };
  });
  const { snapshot, recovery, index } = prepare(input, asOf, evidence);
  const rendered = render(snapshot, index, digest(raw));
  const outputs = { 'snapshot.json': json(snapshot), 'snapshot.csv': rendered.csv, 'snapshot.md': rendered.markdown,
    'recovery-manifest.json': json(recovery), 'review-pack.md': rendered.review, 'evidence-index.json': json(index) };
  fs.mkdirSync(output, { mode: 0o700 });
  for (const [name, body] of Object.entries(outputs)) fs.writeFileSync(path.join(output, name), body, { flag: 'wx', mode: 0o600 });
  const manifest = { kind: 'cqr-owner-bundle-output-manifest-v1', inputSha256: digest(raw), asOfBrisbane: asOf,
    files: Object.entries(outputs).map(([name, body]) => ({ name, sha256: digest(Buffer.from(body)) })) };
  fs.writeFileSync(path.join(output, 'output-manifest.json'), json(manifest), { flag: 'wx', mode: 0o600 });
  return { status: 'created', registries: snapshot.counts.registries, participations: snapshot.counts.participations,
    fieldDefinitions: recovery.lists.reduce((n, l) => n + l.fields.length, 0),
    viewDefinitions: recovery.lists.reduce((n, l) => n + l.views.length, 0), files: Object.keys(outputs).length + 1 };
}

function main(argv) {
  if (argv.shift() !== 'refresh') throw Error('USAGE: refresh --input <private-input.json> --output <new-private-dir> --as-of <YYYY-MM-DD>');
  const values = {};
  while (argv.length) {
    const option = argv.shift(), value = argv.shift();
    if (!['--input', '--output', '--as-of'].includes(option) || !value || values[option]) throw Error('INVALID_ARGUMENTS');
    values[option] = value;
  }
  if (!values['--input'] || !values['--output'] || !values['--as-of']) throw Error('INVALID_ARGUMENTS');
  console.log(JSON.stringify(run({ inputPath: values['--input'], outputPath: values['--output'], asOf: values['--as-of'] })));
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  try { main(process.argv.slice(2)); } catch (error) { console.error(error.message); process.exitCode = 1; }
}

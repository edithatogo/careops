import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs/promises';
import os from 'node:os';
import path from 'node:path';
import {acquire} from '../tools/source-surveillance/acquire-cli.mjs';

const config = JSON.parse(await fs.readFile(new URL('../config/review-intelligence/surveillance-sources-v1.json', import.meta.url)));
const pdf = Buffer.from('%PDF-1.7\nfictional content\n%%EOF');
const html = Buffer.from('<article><h1>Third edition</h1><p>Fictional test</p></article>');
function response(url, bytes, status = 200, type = 'text/html') {
  const r = new Response(bytes, {status, headers: {'content-type': type, etag: '"opaque-test"', 'set-cookie': 'not-retained'}});
  Object.defineProperty(r, 'url', {value: url});
  return r;
}
async function fixture(t) {
  const root = await fs.mkdtemp(path.join(os.tmpdir(), 'ppg-surveillance-'));
  t.after(() => fs.rm(root, {recursive: true, force: true}));
  return path.join(root, 'new-capture');
}
const good = async url => response(url, url.endsWith('.pdf') ? pdf : html, 200, url.endsWith('.pdf') ? 'application/pdf' : 'text/html');

test('exact-source capture retains native opaque token and feeds complete offline observations', async t => {
  const out = await fixture(t), calls = [];
  const result = await acquire(config, out, {fetcher: async (url, options) => {
    calls.push(url); assert.equal(options.method, 'GET'); assert.equal(options.redirect, 'manual');
    assert.equal(options.credentials, 'omit'); return good(url);
  }});
  assert.equal(calls.length, 2); assert.equal(result.captured, 2); assert.equal(result.nativeWrites, 0);
  assert.equal(result.scheduleEnabled, false); assert.equal(result.baselinePromoted, false);
  const observed = JSON.parse(await fs.readFile(path.join(out, 'observations.json')));
  assert.equal(observed.length, 2); assert.equal(observed[0].nativeVersionRef, 'etag: "opaque-test"');
  const receipts = await fs.readFile(path.join(out, 'receipts.json'), 'utf8');
  assert(!receipts.includes('not-retained'));
  assert.equal((await fs.stat(path.join(out, 'observations.json'))).mode & 0o777, 0o600);
});

test('denied, missing and redirect responses retain no body and are never retried or followed', async t => {
  for (const status of [401, 403, 404, 410, 302]) {
    const root = await fixture(t), out = root + '-' + status; let calls = 0;
    const result = await acquire(config, out, {fetcher: async url => {calls++; return response(url, 'MUST-NOT-RETAIN', status);}});
    assert.equal(result.failures, 2); assert.equal(calls, 2);
    assert.deepEqual((await fs.readdir(out)).sort(), ['observations.json', 'receipts.json', 'selected-config.json']);
    const observed = JSON.parse(await fs.readFile(path.join(out, 'observations.json')));
    assert(observed.every(x => Object.keys(x).sort().join(',') === 'capturedAtUtc,sourceKey,status'));
    assert(observed.every(x => x.status === ([401,403].includes(status) ? 'denied' : [404,410].includes(status) ? 'missing' : 'error')));
    assert(!(await fs.readFile(path.join(out, 'receipts.json'), 'utf8')).includes('MUST-NOT-RETAIN'));
  }
});

test('HTML challenge, wrong PDF and oversized content cannot become accepted captures', async t => {
  for (const body of ['<article>Third edition Verify you are human</article>', 'not a PDF', Buffer.alloc(10 * 1024 * 1024 + 1)]) {
    const root = await fixture(t), out = root + '-invalid';
    const result = await acquire(config, out, {fetcher: async url => response(url, body, 200, url.endsWith('.pdf') ? 'application/pdf' : 'text/html')});
    assert.equal(result.failures, 2);
    assert(!(await fs.readdir(out)).some(x => x.endsWith('.raw')));
  }
});

test('source widening, notifications and promotion are refused before fetching or output creation', async t => {
  const changed = [c => c.sources[0].canonicalUrl = 'https://example.invalid/private',
    c => {delete c.sources[0].sourceKey; delete c.sources[0].canonicalUrl;},
    c => c.sources[1] = structuredClone(c.sources[0]), c => c.ownerNotificationsEnabled = true,
    c => c.automaticBaselinePromotion = true, c => c.mode = 'scheduled'];
  for (const change of changed) {
    const out = await fixture(t), c = structuredClone(config); change(c); let calls = 0;
    await assert.rejects(acquire(c, out, {fetcher: async () => {calls++;}}));
    assert.equal(calls, 0); await assert.rejects(fs.stat(out), {code: 'ENOENT'});
  }
});

test('an interrupted/existing output refuses reuse before another source request', async t => {
  const out = await fixture(t); await fs.mkdir(out); await fs.writeFile(path.join(out, 'human.txt'), 'preserve');
  let calls = 0; await assert.rejects(acquire(config, out, {fetcher: async () => {calls++;}}), {code: 'EEXIST'});
  assert.equal(calls, 0); assert.equal(await fs.readFile(path.join(out, 'human.txt'), 'utf8'), 'preserve');
});

test('one transport failure accounts for that source and continues only the other selected source', async t => {
  const out = await fixture(t); let calls = 0;
  const result = await acquire(config, out, {fetcher: async url => {calls++; if (url.endsWith('.pdf')) throw Error('transport'); return good(url);}});
  assert.equal(calls, 2); assert.equal(result.failures, 1); assert.equal(result.captured, 1);
});

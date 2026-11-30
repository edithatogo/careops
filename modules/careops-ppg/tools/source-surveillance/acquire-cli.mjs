/** Apache-2.0. One read-only capture of the selected public NSQHS pair.
 * No authentication, redirect following, retry, schedule or baseline promotion.
 * Feed observations.json to the existing offline capture/compare command.
 */
import fs from 'node:fs/promises';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
import crypto from 'node:crypto';
import assert from 'node:assert/strict';

const selected = {
  'nsqhs-second-edition-2021': 'https://www.safetyandquality.gov.au/sites/default/files/resources/additional/national_safety_and_quality_health_service_nsqhs_standards_second_edition_-_updated_may_2021.pdf',
  'nsqhs-third-edition-development': 'https://www.safetyandquality.gov.au/national-standards/third-edition-engagement-hub'
};
const limit = 10 * 1024 * 1024;
const headers = ['etag', 'last-modified', 'content-type', 'content-encoding', 'content-length', 'date', 'cache-control', 'vary'];

export function validateSelection(config) {
  assert.equal(config.familyId, 'nsqhs-editions-reference-pilot');
  assert.equal(config.mode, 'on_demand');
  assert.equal(config.ownerNotificationsEnabled, false);
  assert.equal(config.automaticBaselinePromotion, false);
  assert.equal(config.sources.length, 2);
  assert.equal(new Set(config.sources.map(s => s.sourceKey)).size, 2);
  for (const source of config.sources) {
    assert(Object.hasOwn(selected, source.sourceKey));
    assert.equal(source.canonicalUrl, selected[source.sourceKey]);
  }
}

export async function acquire(config, destination, {fetcher = fetch, now = () => new Date().toISOString()} = {}) {
  validateSelection(config);
  const output = path.resolve(destination);
  await fs.mkdir(output, {mode: 0o700}); // Existing/partial destinations are never reused.
  const save = (name, data) => fs.writeFile(path.join(output, name), data, {flag: 'wx', mode: 0o600});
  await save('selected-config.json', JSON.stringify(config, null, 2));
  const observations = [], receipts = [];
  for (const source of config.sources) {
    const capturedAtUtc = now();
    let response;
    try {
      response = await fetcher(source.canonicalUrl, {
        method: 'GET', redirect: 'manual', credentials: 'omit',
        headers: {Accept: source.sourceKey === 'nsqhs-second-edition-2021' ? 'application/pdf' : 'text/html', 'Cache-Control': 'no-cache'},
        signal: AbortSignal.timeout(25000)
      });
      const receipt = {sourceKey: source.sourceKey, requestedURL: source.canonicalUrl,
        observedURL: response.url, capturedAtUtc, status: response.status,
        headers: Object.fromEntries(headers.map(k => [k, response.headers.get(k)])),
        redirectFollowed: false, credentialsUsed: false, bodyRetained: false};
      assert.equal(response.url, source.canonicalUrl);
      if (response.status !== 200) {
        await response.body?.cancel();
        const status = response.status === 401 || response.status === 403 ? 'denied'
          : response.status === 404 || response.status === 410 ? 'missing' : 'error';
        observations.push({sourceKey: source.sourceKey, status, capturedAtUtc});
        receipts.push(receipt);
        continue;
      }
      let size = 0;
      const chunks = [];
      for await (const chunk of response.body) {
        size += chunk.length;
        assert(size <= limit, 'capture exceeds 10MiB');
        chunks.push(chunk);
      }
      const bytes = Buffer.concat(chunks);
      assert(bytes.length > 0);
      if (source.sourceKey === 'nsqhs-second-edition-2021') {
        assert(/application\/pdf/i.test(response.headers.get('content-type') ?? ''));
        assert(bytes.subarray(0, 5).equals(Buffer.from('%PDF-')) && bytes.subarray(-1024).includes(Buffer.from('%%EOF')));
      } else {
        const text = bytes.toString('utf8');
        assert(/text\/html/i.test(response.headers.get('content-type') ?? ''));
        assert(/<article[\s>]/i.test(text) && /third edition/i.test(text)
          && !/just a moment|verify you are human|cf-chl-/i.test(text), 'publisher article required');
      }
      const name = source.sourceKey + '.raw';
      const sha256 = crypto.createHash('sha256').update(bytes).digest('hex');
      await save(name, bytes);
      observations.push({sourceKey: source.sourceKey, status: 'captured', canonicalUrl: source.canonicalUrl,
        capturedAtUtc, file: path.join(output, name), sha256,
        nativeVersionRef: response.headers.get('etag') ? 'etag: ' + response.headers.get('etag') : null,
        acquisitionRoute: 'Selected public pair CLI: one exact GET, no auth/redirect/retry; decoded response bytes; receipts.json'});
      receipts.push({...receipt, bodyRetained: true, bytes: bytes.length, sha256});
    } catch (error) {
      observations.push({sourceKey: source.sourceKey, status: 'error', capturedAtUtc});
      receipts.push({sourceKey: source.sourceKey, requestedURL: source.canonicalUrl, capturedAtUtc,
        status: response?.status ?? null, bodyRetained: false, error: error.name});
    }
  }
  await save('observations.json', JSON.stringify(observations, null, 2));
  await save('receipts.json', JSON.stringify(receipts, null, 2));
  return {captured: observations.filter(x => x.status === 'captured').length,
    failures: observations.filter(x => x.status !== 'captured').length,
    scheduleEnabled: false, baselinePromoted: false, nativeWrites: 0};
}

if (process.argv[1] && import.meta.url === pathToFileURL(path.resolve(process.argv[1])).href) {
  const [configFile, destination, ...extra] = process.argv.slice(2);
  if (!configFile || !destination || extra.length) throw Error('Usage: node acquire-cli.mjs CONFIG NEW_OUTPUT_DIRECTORY');
  const result = await acquire(JSON.parse(await fs.readFile(configFile, 'utf8')), destination);
  console.log(JSON.stringify(result));
  if (result.failures) process.exitCode = 2;
}

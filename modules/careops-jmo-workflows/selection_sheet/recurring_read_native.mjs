// SPDX-License-Identifier: Apache-2.0
// Reuses the pinned CLI client under its workload lock; performs exact GETs only.
import fs from 'node:fs';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
import {createHash} from 'node:crypto';

const same = (a, b) => typeof a === 'string' && typeof b === 'string' && a.toLowerCase() === b.toLowerCase();
const json = file => JSON.parse(fs.readFileSync(file, 'utf8'));
const check = (condition, code) => { if (!condition) throw Error(code); };

export async function readExactTargets(binding, {now = () => Date.now(), beforeRenew = null, forceRenew = false, captureContent = false} = {}) {
  const planBytes = fs.readFileSync(binding.planFile), plan = JSON.parse(planBytes);
  check(createHash("sha256").update(planBytes).digest("hex") === binding.planSha256 &&
    same(plan.source?.fileId, binding.sourceId) && same(plan.target?.listId, binding.listId) &&
    plan.source?.site === binding.sourceSite && plan.target?.site === binding.listSite && plan.target?.scope === binding.scope, "BINDING_MISMATCH");
  const pin = json(binding.identityPinFile), sdk = fs.realpathSync(binding.sdkRoot);
  const pkg = json(path.join(sdk, 'package.json'));
  const resource = new URL(binding.sourceSite).origin;
  check(pkg.name === '@pnp/cli-microsoft365' && pkg.version === pin.sdkVersion && pin.resources.includes(resource) &&
    new URL(binding.listSite).origin === resource && /^[a-f0-9-]{36}$/i.test(binding.sourceId) &&
    /^[a-f0-9-]{36}$/i.test(binding.listId) && /^[A-Za-z0-9_-]{1,70}$/.test(binding.scope), 'BINDING_MISMATCH');
  const lock = await import(pathToFileURL(binding.workloadLockModule));
  const guard = await import(pathToFileURL(binding.readGuardModule));
  await lock.acquireWorkloadLock(binding.workloadLockDirectory, {timeoutMs: 20000});
  const stat = fs.statSync(binding.workloadLockDirectory);
  const ownerPath = path.join(binding.workloadLockDirectory, 'owner.json');
  fs.writeFileSync(ownerPath, JSON.stringify({pid: process.pid, task: 'JMO recurring exact target read', at: new Date().toISOString()}), {flag: 'wx', mode: 0o600});
  let auth, originalMethods;
  try {
    ({default: auth} = await import(pathToFileURL(path.join(sdk, 'dist/Auth.js'))));
    const keys = ["getPublicClient", "ensureAccessToken", "ensureAccessTokenSilent", "ensureAccessTokenWithBrowser", "ensureAccessTokenWithDeviceCode", "ensureAccessTokenWithPassword", "retrieveAuthCodeWithBrowser", "ensureAccessTokenWithCertificate", "ensureAccessTokenWithIdentity", "ensureAccessTokenWithFederatedIdentity", "ensureAccessTokenWithSecret"];
    originalMethods = Object.fromEntries(keys.map(key => [key, auth[key]]));
    const {default: request} = await import(pathToFileURL(path.join(sdk, 'dist/request.js')));
    const quiet = {log: async () => {}, logToStderr: async () => {}};
    request.logger = quiet; request.debug = false; guard.installAuthGuard(auth, pin);
    await auth.restoreAuth(); guard.assertConnection(auth, pin);
    const client = await auth.getPublicClient(quiet, false);
    const account = auth.connection.identityId ? await client.getTokenCache().getAccountByLocalId(auth.connection.identityId) : null;
    check(account && same(account.username, pin.username) && same(account.tenantId, pin.tenantId) && same(account.localAccountId, pin.objectId), 'SELECTED_IDENTITY_MISMATCH');
    auth.getPublicClient = async () => client;
    let renewed = false, calls = 0;
    const originalSilent = auth.ensureAccessTokenSilent.bind(auth);
    auth.ensureAccessTokenSilent = async (r, ...args) => {
      check(r === resource && calls++ === 0, 'SECOND_OR_WRONG_RESOURCE_ATTEMPT');
      return originalSilent(r, ...args);
    };
    if (forceRenew || !auth.connection.accessTokens?.[resource]?.accessToken ||
        new Date(auth.connection.accessTokens[resource].expiresOn).getTime() < now() + 300000) {
      check(typeof beforeRenew === "function", "RENEWAL_JOURNAL_REQUIRED");
      await beforeRenew();
      renewed = true;
      await auth.ensureAccessToken(resource, quiet, false, true);
      await auth.restoreAuth(); guard.assertConnection(auth, pin);
      check(calls === 1, "SILENT_RENEWAL_NOT_ENTERED");
    }
    const cached = auth.connection.accessTokens?.[resource], expiry = new Date(cached?.expiresOn ?? 0);
    check(cached?.accessToken && expiry.getTime() >= now() + 60000, 'TOKEN_EXPIRED');
    const claims = JSON.parse(Buffer.from(cached.accessToken.split('.')[1], 'base64url').toString('utf8'));
    const audience = String(claims.aud ?? '').toLowerCase(), host = new URL(resource).hostname;
    check(same(claims.tid, pin.tenantId) && same(claims.oid, pin.objectId) && same(claims.appid ?? claims.azp, pin.appId) &&
      (audience === resource || audience.startsWith('00000003-0000-0ff1-ce00-000000000000/' + host + '@') || audience === '00000003-0000-0ff1-ce00-000000000000'), 'TOKEN_IDENTITY_MISMATCH');
    async function get(url, binary = false) {
      const state = {attempts: 0}, id = request.req.interceptors.request.use(c => guard.guardTransport(c, {url}, state));
      try { return await request.get({url, headers: {accept: binary ? 'application/octet-stream' : 'application/json;odata=verbose'}, responseType: binary ? 'arraybuffer' : 'json', fullResponse: binary, maxRedirects: 0, timeout: 30000}); }
      finally { request.req.interceptors.request.eject(id); }
    }
    const source = binding.sourceSite + "/_api/web/GetFileById(guid'" + binding.sourceId + "')?$select=UniqueId,ETag,UIVersionLabel,Length,TimeLastModified";
    const list = binding.listSite + "/_api/web/lists(guid'" + binding.listId + "')";
    const before = (await get(source))?.d;
    const target = (await get(list + '?$select=Id,Title,EnableVersioning'))?.d;
    check(same(before?.UniqueId, binding.sourceId) && typeof before.ETag === 'string' && before.ETag !== '*' &&
      same(target?.Id, binding.listId) && target.Title === binding.listTitle && target.EnableVersioning === true, 'TARGET_MISMATCH');
    let bytes;
    if (captureContent) {
      const raw = await get(binding.sourceSite + "/_api/web/GetFileById(guid'" + binding.sourceId + "')/$value", true);
      bytes = Buffer.from(raw.data);
      check(bytes.length === Number(before.Length) && bytes.subarray(0, 2).toString('ascii') === 'PK', 'SOURCE_CONTENT_INVALID');
    }
    const fields = 'ID,Title,ApplicationRef,FlowScope,Unit,SourceStatus,SourcePresence,SourceVersion';
    const data = (await get(list + '/items?$select=' + fields + '&$top=500&$filter=' + encodeURIComponent("FlowScope eq '" + binding.scope + "'")))?.d;
    const approved = new Set(plan.records.map(row => row.ApplicationRef));
    const refs = new Set(), ids = new Set();
    check(approved.size === plan.records.length && Array.isArray(data?.results) && !data.__next && data.results.length === approved.size &&
      data.results.every(row => {
        if (row.FlowScope !== binding.scope || !Number.isSafeInteger(row.ID) || row.ID <= 0 || !approved.has(row.ApplicationRef) ||
            (captureContent && (typeof row.__metadata?.etag !== 'string' || !row.__metadata.etag || row.__metadata.etag === '*')) ||
            refs.has(row.ApplicationRef) || ids.has(row.ID)) return false;
        refs.add(row.ApplicationRef); ids.add(row.ID); return true;
      }), 'TARGET_READ_INCOMPLETE');
    const after = (await get(source))?.d;
    check(same(after?.UniqueId, binding.sourceId) && ['ETag','Length','TimeLastModified','UIVersionLabel'].every(k => String(before[k]) === String(after[k])), 'SOURCE_CHANGED_DURING_READ');
    return {kind: 'guarded-exact-target-read', at: new Date().toISOString(), renewed, silentCalls: calls,
      sourceId: binding.sourceId, sourceVersion: before.UIVersionLabel, sourceEtag: before.ETag,
      listId: binding.listId, scope: binding.scope, count: data.results.length, exactReadOnly: true, metadataBeforeAfterMatched: true,
      ...(captureContent ? {bytes, sourceSha256: createHash('sha256').update(bytes).digest('hex'),
        items: data.results.map(row => ({...Object.fromEntries(fields.split(',').map(key=>[key,row[key]])), itemEtag:row.__metadata?.etag}))} : {})};
  } finally {
    if (auth && originalMethods) Object.assign(auth, originalMethods);
    const current = fs.statSync(binding.workloadLockDirectory), owner = json(ownerPath);
    if (current.dev === stat.dev && current.ino === stat.ino && owner.pid === process.pid) { fs.unlinkSync(ownerPath); fs.rmdirSync(binding.workloadLockDirectory); }
  }
}

async function main() {
  const [bindingPath, receiptPath, ...options] = process.argv.slice(2);
  check(bindingPath && receiptPath && options.every(x => ["--renew", "--capture"].includes(x)) && new Set(options).size === options.length && !fs.existsSync(receiptPath), 'USAGE');
  check(fs.realpathSync(path.dirname(bindingPath)) === fs.realpathSync(path.dirname(receiptPath)), "PRIVATE_RECEIPT_REQUIRED");
  const result = await readExactTargets(json(bindingPath), {forceRenew: options.includes("--renew"), captureContent: options.includes("--capture"), beforeRenew: async () => {
    const fd = fs.openSync(receiptPath + ".renew-intent", "wx", 0o600);
    try { fs.writeFileSync(fd, JSON.stringify({at: new Date().toISOString(), operation: "same-client silent renewal"}) + "\n"); fs.fsyncSync(fd); } finally { fs.closeSync(fd); }
  }});
  if (result.bytes) {
    const snapshot = receiptPath + '.xlsx';
    const file = fs.openSync(snapshot, 'wx', 0o600);
    try { fs.writeFileSync(file, result.bytes); fs.fsyncSync(file); } finally { fs.closeSync(file); }
    delete result.bytes; result.snapshot = snapshot;
  }
  const fd = fs.openSync(receiptPath, 'wx', 0o600);
  try { fs.writeFileSync(fd, JSON.stringify(result, null, 2) + '\n'); fs.fsyncSync(fd); } finally { fs.closeSync(fd); }
  console.log(JSON.stringify({result: 'passed', renewed: result.renewed, sourceVersion: result.sourceVersion, count: result.count}));
}
if (process.argv[1] && pathToFileURL(path.resolve(process.argv[1])).href === import.meta.url) {
  main().catch(e => { console.error(JSON.stringify({result: 'stopped', code: e?.status ? 'HTTP_' + e.status : e?.response?.status ? 'HTTP_' + e.response.status : /^[A-Z_]+$/.test(e?.message ?? '') ? e.message : e?.code ?? e?.name ?? 'unknown'})); process.exitCode = 1; });
}

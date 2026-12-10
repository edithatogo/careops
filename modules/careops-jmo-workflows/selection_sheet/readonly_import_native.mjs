// SPDX-License-Identifier: Apache-2.0
// Exact-target SharePoint adapter for the version-bound, create-only bootstrap.
import fs from 'node:fs';
import path from 'node:path';
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { pathToFileURL } from 'node:url';
import { runBatch, validatePlan } from './readonly_import.mjs';

const same = (a, b) => typeof a === 'string' && typeof b === 'string' && a.toLowerCase() === b.toLowerCase();
const sha = bytes => createHash('sha256').update(bytes).digest('hex');
const json = file => JSON.parse(fs.readFileSync(file, 'utf8'));
const guid = /^[a-f0-9]{8}(?:-[a-f0-9]{4}){3}-[a-f0-9]{12}$/i;

export function guardNativeRequest(config, expected, state) {
  assert.equal(config.method?.toUpperCase(), expected.method);
  assert.equal(config.url, expected.url);
  assert.equal(config.data, expected.body);
  assert.equal(state.attempts++, 0, 'Repeated native request blocked');
  config.maxRedirects = 0;
  config.timeout = 30000;
  return config;
}

function collection(result) {
  const value = result?.d ?? result;
  const rows = Array.isArray(value) ? value : Array.isArray(value?.value) ? value.value :
    Array.isArray(value?.results) ? value.results : Array.isArray(value?.GetAllRules) ? value.GetAllRules : null;
  if (!Array.isArray(rows) || result?.['@odata.nextLink'] || result?.['odata.nextLink'] || value?.__next) throw Error('INCOMPLETE_COLLECTION');
  return rows;
}

export function openJournal(file, binding, planHash) {
  const header = { phase: 'bound', planSha256: planHash, listId: binding.listId, sourceId: binding.sourceId };
  let events;
  if (!fs.existsSync(file)) {
    const fd = fs.openSync(file, 'wx', 0o600);
    fs.writeSync(fd, JSON.stringify({ at: new Date().toISOString(), ...header }) + '\n');
    fs.fsyncSync(fd);
    fs.closeSync(fd);
    events = [header];
  } else {
    events = fs.readFileSync(file, 'utf8').trim().split('\n').map(line => JSON.parse(line));
    if (!events.length || events[0].phase !== header.phase || events[0].planSha256 !== header.planSha256 ||
        !same(events[0].listId, header.listId) || !same(events[0].sourceId, header.sourceId)) throw Error('JOURNAL_BINDING_MISMATCH');
  }
  const intents = new Set(), verified = new Set();
  for (const event of events) {
    if (event.phase === 'intent') {
      if (!event.reference || intents.has(event.reference)) throw Error('DUPLICATE_JOURNAL_INTENT');
      intents.add(event.reference);
    }
    if (event.phase === 'verified') {
      if (!intents.has(event.reference) || verified.has(event.reference)) throw Error('INVALID_JOURNAL_RESULT');
      verified.add(event.reference);
    }
  }
  const unresolved = [...intents].filter(ref => !verified.has(ref));
  const fd = fs.openSync(file, 'a', 0o600);
  return {
    unresolved,
    async append(event) { fs.writeSync(fd, JSON.stringify({ at: new Date().toISOString(), ...event }) + '\n'); fs.fsyncSync(fd); },
    close() { fs.closeSync(fd); },
  };
}

async function main(argv) {
  const [mode, bindingPath, receiptPath, limitArg] = argv;
  if (!['preview', 'apply'].includes(mode) || !bindingPath || !receiptPath || argv.length > 4) throw Error('USAGE');
  const limit = limitArg === undefined ? 1 : Number(limitArg);
  if (!Number.isSafeInteger(limit) || limit < 1 || limit > 25 || fs.existsSync(receiptPath)) throw Error('INVALID_RECEIPT_OR_LIMIT');
  const binding = json(bindingPath), planBytes = fs.readFileSync(binding.planFile), planHash = sha(planBytes);
  if (binding.planSha256 !== planHash) throw Error('PLAN_HASH_MISMATCH');
  const plan = validatePlan(JSON.parse(planBytes));
  if (!same(binding.listId, plan.target.listId) || !same(binding.sourceId, plan.source.fileId) || binding.scope !== plan.target.scope ||
      binding.sourceSite !== plan.source.site || binding.listSite !== plan.target.site || !guid.test(binding.listId) || !guid.test(binding.sourceId)) throw Error('BINDING_MISMATCH');
  const pin = json(binding.identityPinFile), sdk = fs.realpathSync(binding.sdkRoot), pkg = json(path.join(sdk, 'package.json'));
  if (pkg.name !== '@pnp/cli-microsoft365' || pkg.version !== pin.sdkVersion || !pin.resources?.includes(new URL(plan.source.site).origin)) throw Error('SDK_OR_RESOURCE_MISMATCH');
  const adapter = await import(pathToFileURL(binding.readGuardModule));
  const helper = await import(pathToFileURL(binding.workloadLockModule));
  const localLock = binding.journalFile + '.lock';
  fs.mkdirSync(localLock, { mode: 0o700 });
  const localStat = fs.statSync(localLock);
  fs.writeFileSync(path.join(localLock, 'owner.json'), JSON.stringify({ pid: process.pid, mode, at: new Date().toISOString() }), { flag: 'wx', mode: 0o600 });
  let workloadStat, journal;
  try {
    await helper.acquireWorkloadLock(binding.workloadLockDirectory, { timeoutMs: 20000 });
    workloadStat = fs.statSync(binding.workloadLockDirectory);
    fs.writeFileSync(path.join(binding.workloadLockDirectory, 'owner.json'), JSON.stringify({ pid: process.pid, task: 'JMO read-only-source bootstrap', at: new Date().toISOString() }), { flag: 'wx', mode: 0o600 });
    const { default: auth } = await import(pathToFileURL(path.join(sdk, 'dist/Auth.js')));
    const { default: request } = await import(pathToFileURL(path.join(sdk, 'dist/request.js')));
    const quiet = { log: async () => {}, logToStderr: async () => {} };
    request.logger = quiet; request.debug = false;
    adapter.installAuthGuard(auth, pin);
    auth.ensureAccessTokenSilent = async () => { throw Error('NO_UNEXPIRED_SHAREPOINT_TOKEN'); };
    await auth.restoreAuth(); adapter.assertConnection(auth, pin);
    const resource = new URL(plan.source.site).origin, cached = auth.connection.accessTokens?.[resource];
    const minimumLifetime = mode === 'apply' ? 90000 : 10000;
    if (!cached?.accessToken || new Date(cached.expiresOn).getTime() < Date.now() + minimumLifetime) throw Error('NO_UNEXPIRED_SHAREPOINT_TOKEN');
    const claims = JSON.parse(Buffer.from(cached.accessToken.split('.')[1], 'base64url').toString('utf8'));
    if (!same(claims.tid, pin.tenantId) || !same(claims.oid, pin.objectId) || !same(claims.appid ?? claims.azp, pin.appId)) throw Error('TOKEN_IDENTITY_MISMATCH');
    const aud = String(claims.aud ?? '').toLowerCase();
    if (aud !== resource && !aud.startsWith('00000003-0000-0ff1-ce00-000000000000/' + new URL(resource).hostname + '@') && aud !== '00000003-0000-0ff1-ce00-000000000000') throw Error('TOKEN_AUDIENCE_MISMATCH');

    const web = plan.target.site + '/_api/web';
    const list = web + "/lists(guid'" + plan.target.listId + "')";
    const source = plan.source.site + "/_api/web/GetFileById(guid'" + plan.source.fileId + "')";
    const itemFields = 'ID,Title,ApplicationRef,FlowScope,Unit,SourceStatus,SourcePresence,SourceVersion,FollowUpStatus,ReceivedDate';
    let entityType, requestDigest;
    async function send(method, url, body, headers = {}) {
      const encoded = body === undefined ? undefined : JSON.stringify(body), state = { attempts: 0 };
      const iid = request.req.interceptors.request.use(c => guardNativeRequest(c, { method, url, body: encoded }, state));
      try {
        const response = await request.req.request({ method, url, data: encoded, headers: {
          authorization: 'Bearer ' + cached.accessToken, accept: 'application/json;odata=nometadata',
          ...(body === undefined ? {} : { 'content-type': 'application/json;odata=nometadata' }), ...headers,
        }, responseType: 'json', maxRedirects: 0, timeout: 30000, validateStatus: () => true });
        if (response.status < 200 || response.status >= 300) { const e = Error('HTTP_' + response.status); e.status = response.status; throw e; }
        return response.data?.d ?? response.data;
      } finally { request.req.interceptors.request.eject(iid); }
    }
    const get = url => send('GET', url);
    const post = (url, body, headers) => send('POST', url, body, headers);
    const io = {
      async source() {
        const r = await get(source + '?$select=UniqueId,ETag');
        return { fileId: r.UniqueId, etag: r.ETag };
      },
      async target() {
        const m = await get(list + '?$select=Id,Title,EnableVersioning,HasUniqueRoleAssignments,EffectiveBasePermissions,ListItemEntityTypeFullName');
        if (!same(m.Id, plan.target.listId) || m.Title !== binding.listTitle || !m.HasUniqueRoleAssignments ||
            (BigInt(m.EffectiveBasePermissions.Low) & 2n) === 0n || !/^SP\.Data\.[A-Za-z0-9_]+ListItem$/.test(m.ListItemEntityTypeFullName ?? '')) throw Error('TARGET_ACCESS_MISMATCH');
        entityType = m.ListItemEntityTypeFullName;
        const a = await get(list + "/fields/getbyinternalnameortitle('ApplicationRef')?$select=Required,Indexed,EnforceUniqueValues");
        const f = await get(list + "/fields/getbyinternalnameortitle('FlowScope')?$select=Indexed");
        return { listId: m.Id, required: a.Required, indexed: a.Indexed, unique: a.EnforceUniqueValues, scopeIndexed: f.Indexed, versioned: m.EnableVersioning };
      },
      async effects() {
        const me = await get(web + '/currentuser?$select=Id,Email,IsSiteAdmin');
        if (!same(me.Email, pin.username) || !me.IsSiteAdmin) throw Error('CURRENT_USER_MISMATCH');
        const role = collection(await get(list + '/roleassignments?$expand=Member,RoleDefinitionBindings'));
        const admins = collection(await get(web + '/siteusers?$select=Id,IsSiteAdmin&$filter=' + encodeURIComponent('IsSiteAdmin eq true') + '&$top=100'));
        if (admins.length > 50 || admins.some(x => !Number.isSafeInteger(x.Id))) throw Error('ADMIN_INVENTORY_INCOMPLETE');
        const inspectedAlerts = [];
        for (const userId of new Set([me.Id, ...admins.map(x => x.Id)])) {
          const alerts = collection(await get(web + '/siteusers/getbyid(' + userId + ')/alerts?$select=ID,ListID'));
          inspectedAlerts.push({ userId, complete: true, listIds: alerts.map(x => x.ListID) });
        }
        const rules = collection(await post(list + '/GetAllRules()', { includeQuicksteps: true, includeAutomaticRules: true }));
        return {
          listId: plan.target.listId, rules, subscriptions: collection(await get(list + '/subscriptions')),
          receivers: collection(await get(list + '/eventreceivers')), currentUserId: me.Id,
          directAssignments: role.map(x => ({ id: x.Member?.Id, type: x.Member?.PrincipalType })),
          siteAdminIds: admins.map(x => x.Id), inspectedAlerts,
        };
      },
      async subscriptions() { return collection(await get(list + '/subscriptions')); },
      async scope(scope) {
        const r = await get(list + '/items?$select=' + itemFields + '&$top=500&$filter=' + encodeURIComponent("FlowScope eq '" + scope + "'"));
        return { complete: true, rows: collection(r) };
      },
      async byReference(reference) {
        const r = await get(list + '/items?$select=' + itemFields + '&$top=2&$filter=' + encodeURIComponent("ApplicationRef eq '" + reference + "'"));
        return collection(r);
      },
      async prepareCreate() {
        if (mode !== 'apply') throw Error('PREVIEW_CANNOT_CREATE');
        if (!requestDigest) {
          const context = await post(plan.target.site + '/_api/contextinfo', undefined);
          requestDigest = context?.FormDigestValue ?? context?.GetContextWebInformation?.FormDigestValue;
          if (!requestDigest) throw Error('MISSING_REQUEST_DIGEST');
        }
      },
      async assertReady() {
        if (new Date(cached.expiresOn).getTime() < Date.now() + 60000) throw Error('NO_UNEXPIRED_SHAREPOINT_TOKEN');
      },
      async create(payload) {
        if (mode !== 'apply' || !requestDigest) throw Error('CREATE_NOT_PREPARED');
        return post(list + '/items', { __metadata: { type: entityType }, ...payload }, {
          accept: 'application/json;odata=verbose', 'content-type': 'application/json;odata=verbose', 'X-RequestDigest': requestDigest,
        });
      },
    };
    journal = mode === 'apply' ? openJournal(binding.journalFile, binding, planHash) : { unresolved: [], append: async () => {} };
    const result = await runBatch(plan, io, journal, { mode, limit, uncertainRefs: journal.unresolved });
    const receipt = { at: new Date().toISOString(), kind: 'version-bound-read-only-source-bootstrap', planSha256: planHash,
      sourceVersion: plan.source.version, targetScope: plan.target.scope, tokenExpiresAt: new Date(cached.expiresOn).toISOString(),
      result, sourceWorkbookWrites: false, emailActions: 0 };
    fs.writeFileSync(receiptPath, JSON.stringify(receipt, null, 2) + '\n', { flag: 'wx', mode: 0o600 });
    console.log(JSON.stringify(receipt));
  } finally {
    journal?.close?.();
    if (workloadStat) {
      const current = fs.statSync(binding.workloadLockDirectory), owner = json(path.join(binding.workloadLockDirectory, 'owner.json'));
      if (current.dev === workloadStat.dev && current.ino === workloadStat.ino && owner.pid === process.pid) {
        fs.unlinkSync(path.join(binding.workloadLockDirectory, 'owner.json')); fs.rmdirSync(binding.workloadLockDirectory);
      }
    }
    const localNow = fs.statSync(localLock), owner = json(path.join(localLock, 'owner.json'));
    if (localNow.dev === localStat.dev && localNow.ino === localStat.ino && owner.pid === process.pid) {
      fs.unlinkSync(path.join(localLock, 'owner.json')); fs.rmdirSync(localLock);
    }
  }
}

if (process.argv[1] && pathToFileURL(path.resolve(process.argv[1])).href === import.meta.url) {
  main(process.argv.slice(2)).catch(error => {
    const allowed = new Set(['USAGE', 'INVALID_RECEIPT_OR_LIMIT', 'PLAN_HASH_MISMATCH', 'BINDING_MISMATCH', 'SDK_OR_RESOURCE_MISMATCH',
      'NO_UNEXPIRED_SHAREPOINT_TOKEN', 'TOKEN_IDENTITY_MISMATCH', 'TOKEN_AUDIENCE_MISMATCH', 'TARGET_ACCESS_MISMATCH',
      'CURRENT_USER_MISMATCH', 'ADMIN_INVENTORY_INCOMPLETE', 'INCOMPLETE_COLLECTION', 'MISSING_REQUEST_DIGEST',
      'INVALID_PLAN', 'INVALID_BATCH', 'SOURCE_CHANGED', 'TARGET_UNQUALIFIED', 'NOTIFICATION_EFFECTS_UNQUALIFIED',
      'TARGET_READ_INCOMPLETE', 'TARGET_SCOPE_CONFLICT', 'REFERENCE_COLLISION_OR_UNCERTAIN', 'UNCERTAIN_NEEDS_RECONCILIATION',
      'CREATE_OUTCOME_UNCERTAIN', 'READBACK_UNCERTAIN', 'JOURNAL_BINDING_MISMATCH', 'DUPLICATE_JOURNAL_INTENT', 'INVALID_JOURNAL_RESULT']);
    console.error(JSON.stringify({ result: 'stopped', code: allowed.has(error?.message) ? error.message : error?.status ? 'HTTP_' + error.status : error?.code ?? error?.name ?? 'unknown' }));
    process.exitCode = 1;
  });
}

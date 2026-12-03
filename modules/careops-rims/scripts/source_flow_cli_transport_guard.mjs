/** One-send, exact-rowversion Dataverse definition save for a reviewed source plan. */
import fs from 'node:fs';
import path from 'node:path';

const canonical = value => JSON.stringify(sort(value));
function sort(value) {
  if (Array.isArray(value)) return value.map(sort);
  if (value && typeof value === 'object') return Object.fromEntries(Object.keys(value).sort().map(k => [k, sort(value[k])]));
  return value;
}
export function normalizeDefinition(value) {
  const copy = structuredClone(value);
  function walk(node) {
    if (!node || typeof node !== 'object') return;
    if (node.type === 'Recurrence' && Object.hasOwn(node, 'evaluatedRecurrence')
        && canonical(node.evaluatedRecurrence) === canonical(node.recurrence)) {
      delete node.evaluatedRecurrence;
    }
    if (node.type === 'OpenApiConnection') {
      const inputs = node.inputs;
      if (inputs?.authentication === "@parameters('$authentication')") delete inputs.authentication;
      const host = inputs?.host;
      if (host && Object.hasOwn(host, 'connectionName') && !Object.hasOwn(host, 'connectionReferenceName')) {
        host.connectionReferenceName = host.connectionName;
        delete host.connectionName;
      }
    }
    Object.values(node).forEach(walk);
  }
  walk(copy);
  return copy;
}
function assert(condition, message) { if (!condition) throw new Error(`SOURCE_FLOW_GUARD: ${message}`); }
function existingIntent(file) { return fs.existsSync(file) && fs.readFileSync(file, 'utf8').split('\n').filter(Boolean).some(line => JSON.parse(line).event === 'patch-intent'); }
function durableExclusive(file, content) {
  const fd = fs.openSync(file, 'wx', 0o600);
  try { fs.writeFileSync(fd, content); fs.fsyncSync(fd); } finally { fs.closeSync(fd); }
}
function journal(file, entry) {
  const fd = fs.openSync(file, 'a', 0o600);
  try { fs.writeFileSync(fd, JSON.stringify({at: new Date().toISOString(), ...entry}) + '\n'); fs.fsyncSync(fd); } finally { fs.closeSync(fd); }
}
export function createGuardedFetch(plan, transport) {
  assert(typeof transport === 'function', 'fetch transport required');
  const target = new URL(plan.workflowUrl);
  assert(target.protocol === 'https:' && !target.username && !target.password && !target.search && !target.hash, 'exact HTTPS workflow URL required');
  assert(/^[0-9a-f-]{36}$/i.test(plan.flowId) && /^[0-9a-f-]{36}$/i.test(plan.workflowId), 'pinned flow/workflow identity required');
  assert(target.pathname.endsWith(`/api/data/v9.2/workflows(${plan.workflowId})`), 'workflow URL identity differs');
  assert(plan.beforeDefinition && plan.candidateDefinition, 'before/candidate definitions required');
  assert(path.isAbsolute(plan.journalPath) && path.isAbsolute(plan.preimagePath) && plan.journalPath !== plan.preimagePath, 'separate absolute evidence paths required');
  assert(!existingIntent(plan.journalPath), 'a prior intent already consumes this plan');
  let preimage, etag, attempted = false;
  const allowed = plan.allowedGetOrigins?.map(x => new URL(x).origin);
  const guardedFetch = async function guardedFetch(input, init = {}) {
    const request = input instanceof Request ? input : null;
    const url = new URL(request ? request.url : String(input));
    const method = (init.method || request?.method || 'GET').toUpperCase();
    assert(url.protocol === 'https:' && !url.username && !url.password, 'HTTPS native transport required');
    if (method === 'GET') {
      assert(!allowed || allowed.includes(url.origin), 'GET origin outside approved plan');
      const response = await transport(input, {...init, redirect: 'error'});
      const selected = (url.searchParams.get('$select') || '').split(',').map(x => x.trim());
      if (url.origin === target.origin && url.pathname === target.pathname
          && selected.includes('clientdata') && response.ok) {
        const row = await response.clone().json();
        assert(row && typeof row.clientdata === 'string', 'workflow read omitted clientdata');
        const observedPath = plan.preimagePath + '.observed.json';
        if (!fs.existsSync(observedPath)) {
          durableExclusive(observedPath, JSON.stringify({workflowUrl: target.href,
            etag: row['@odata.etag'] || response.headers.get('etag'), clientdata: row.clientdata}, null, 2) + '\n');
        }
        if (row.workflowid) assert(row.workflowid.toLowerCase() === plan.workflowId.toLowerCase(), 'workflow response identity differs');
        const content = JSON.parse(row.clientdata);
        assert(canonical(normalizeDefinition(content.properties?.definition)) === canonical(normalizeDefinition(plan.beforeDefinition)), 'current definition drift');
        const observed = row['@odata.etag'] || response.headers.get('etag');
        assert(typeof observed === 'string' && /^(W\/)?"[^"\r\n]+"$/.test(observed), 'exact observed OData rowversion required');
        if (row['@odata.etag'] && response.headers.get('etag')) {
          assert(row['@odata.etag'] === response.headers.get('etag'), 'workflow ETag representations differ');
        }
        if (!preimage) {
          durableExclusive(plan.preimagePath, JSON.stringify({workflowUrl: target.href, etag: observed, clientdata: content}, null, 2) + '\n');
          preimage = content; etag = observed;
        } else {
          assert(canonical(content) === canonical(preimage) && etag === observed, 'workflow changed between reads');
        }
      }
      return response;
    }
    assert(plan.diagnosticOnly !== true, 'diagnostic-only plan forbids every native mutation');
    assert(method === 'PATCH' && url.href === target.href, 'non-GET operation outside the single exact workflow PATCH');
    assert(preimage && etag, 'verified current workflow read required before PATCH');
    assert(!attempted && !existingIntent(plan.journalPath), 'second native mutation forbidden');
    let raw = init.body;
    if (raw === undefined && request) raw = await request.clone().text();
    assert(typeof raw === 'string', 'JSON string PATCH body required');
    const body = JSON.parse(raw);
    assert(body && canonical(Object.keys(body)) === canonical(['clientdata']) && typeof body.clientdata === 'string', 'only clientdata may be patched');
    const next = JSON.parse(body.clientdata);
    assert(canonical(normalizeDefinition(next.properties?.definition)) === canonical(normalizeDefinition(plan.candidateDefinition)), 'candidate definition differs');
    const withoutDefinition = value => { const x = structuredClone(value); delete x.properties.definition; return x; };
    assert(canonical(withoutDefinition(next)) === canonical(withoutDefinition(preimage)), 'non-definition clientdata changed');
    const headers = new Headers(init.headers || request?.headers);
    headers.set('If-Match', etag);
    attempted = true;
    journal(plan.journalPath, {event:'patch-intent', flowId:plan.flowId, workflowId:plan.workflowId, etag});
    // Intent persists even after a transport failure: the controller must reconcile
    // effects, never retry or permit the engine's fallback write.
    try {
      const response = await transport(input, {...init, method:'PATCH', body:raw, headers, redirect:'error'});
      journal(plan.journalPath, {event:'patch-response', status:response.status});
      return response;
    } catch (error) {
      journal(plan.journalPath, {event:'patch-transport-failed'});
      throw error;
    }
  };
  return async function diagnosticGuardedFetch(input, init = {}) {
    try {
      return await guardedFetch(input, init);
    } catch (error) {
      if (error instanceof Error && error.message.startsWith('SOURCE_FLOW_GUARD:')) {
        const request = input instanceof Request ? input : null;
        const url = new URL(request ? request.url : String(input));
        journal(plan.journalPath, {event:'guard-refusal',
          method:(init.method || request?.method || 'GET').toUpperCase(),
          pathname:url.pathname, message:error.message});
      }
      throw error;
    }
  };
}

export function installFromEnvironment(env = process.env) {
  if (!env.RIMS_SOURCE_FLOW_GUARD_PLAN) return false;
  const file = path.resolve(env.RIMS_SOURCE_FLOW_GUARD_PLAN);
  const plan = JSON.parse(fs.readFileSync(file, 'utf8'));
  globalThis.fetch = createGuardedFetch(plan, globalThis.fetch.bind(globalThis));
  return true;
}
installFromEnvironment();

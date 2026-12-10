// SPDX-License-Identifier: Apache-2.0
// Offline qualification helpers only. No SDK session or native mutation is implemented.
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { isDeepStrictEqual } from 'node:util';
import { mirrorWorklist } from './mirror_worklist.mjs';
import { provisionMirror } from './provision_mirror.mjs';
import { guardNativeRequest } from './recurring_apply_native.mjs';
import fs from 'node:fs';
import path from 'node:path';

const guid = /^[a-f0-9]{8}(?:-[a-f0-9]{4}){3}-[a-f0-9]{12}$/i;

// Request descriptors follow the retained provision_worklist routes. They do not
// send requests or stand in for pinned-client, lock, ACL or native-read qualification.
export function schemaRequest(binding, headers, operation) {
  assert(guid.test(binding.listId), 'Exact List ID required');
  const site = new URL(binding.siteUrl);
  assert(site.protocol === 'https:' && site.hostname.endsWith('.sharepoint.com') && !site.username && !site.password && !site.port && !site.search && !site.hash, 'Exact web URL required');
  const web = site.href.replace(/\/$/, '');
  const list = `${web}/_api/web/lists(guid'${binding.listId.toLowerCase()}')`;
  const definition = mirrorWorklist(headers);
  if (operation.kind === 'field') {
    const expected = definition.fields.find(field => field.name === operation.value?.name);
    assert(expected, 'Unknown field');
    const field = expected.name === 'SourceOrdinal' ? { ...expected, xml: expected.xml.replace(' EnforceUniqueValues="TRUE"', '') } : expected;
    assert(isDeepStrictEqual(operation.value, field), 'Unexpected field definition');
    return { method: 'POST', url: `${list}/fields/CreateFieldAsXml`, body: { parameters: { SchemaXml: field.xml, Options: 9 } }, contentType: 'application/json;odata=nometadata' };
  }
  if (operation.kind === 'view') {
    const view = definition.views.find(value => value.Title === operation.value?.Title);
    assert(view && isDeepStrictEqual(operation.value, view), 'Unexpected view definition');
    return { method: 'POST', url: `${list}/views/add`, body: { parameters: view }, contentType: 'application/json;odata=verbose' };
  }
  assert(operation.kind === 'unique' && operation.name === 'SourceOrdinal' && guid.test(operation.fieldId), 'Unknown unique setter');
  const fieldId = operation.fieldId.toLowerCase(), listId = binding.listId.toLowerCase();
  const body = '<Request AddExpandoFieldTypeSuffix="true" SchemaVersion="15.0.0.0" LibraryVersion="16.0.0.0" ApplicationName="JMO selection sheet pilot" xmlns="http://schemas.microsoft.com/sharepoint/clientquery/2009">' +
    '<Actions><ObjectPath Id="9" ObjectPathId="5"/><SetProperty Id="6" ObjectPathId="5" Name="EnforceUniqueValues"><Parameter Type="Boolean">true</Parameter></SetProperty><Method Id="7" ObjectPathId="5" Name="UpdateAndPushChanges"><Parameters><Parameter Type="Boolean">false</Parameter></Parameters></Method></Actions>' +
    '<ObjectPaths><StaticProperty Id="1" TypeId="{3747adcd-a3c3-41b9-bfab-4a64dd2f1e0a}" Name="Current"/><Property Id="2" ParentId="1" Name="Web"/><Property Id="3" ParentId="2" Name="Lists"/>' +
    `<Method Id="8" ParentId="3" Name="GetById"><Parameters><Parameter Type="Guid">${listId}</Parameter></Parameters></Method><Property Id="4" ParentId="8" Name="Fields"/>` +
    `<Method Id="5" ParentId="4" Name="GetById"><Parameters><Parameter Type="Guid">${fieldId}</Parameter></Parameters></Method></ObjectPaths></Request>`;
  return { method: 'POST', url: `${web}/_vti_bin/client.svc/ProcessQuery`, body, contentType: 'text/xml' };
}

export function roleFingerprint(assignments) {
  assert(Array.isArray(assignments), 'Complete role assignments required');
  const principals = new Set();
  const normalized = assignments.map(({ principalId, roleIds }) => {
    assert(Number.isSafeInteger(principalId) && principalId > 0 && !principals.has(principalId), 'Invalid or duplicate principal');
    principals.add(principalId);
    assert(Array.isArray(roleIds) && roleIds.length > 0 && roleIds.every(id => Number.isSafeInteger(id) && id > 0), 'Incomplete role definitions');
    assert.equal(new Set(roleIds).size, roleIds.length, 'Duplicate role definition');
    return { principalId, roleIds: [...roleIds].sort((a, b) => a - b) };
  }).sort((a, b) => a.principalId - b.principalId);
  return createHash('sha256').update(JSON.stringify(normalized)).digest('hex');
}

// This checks only the captured assignment IDs. Group membership, site admins,
// independently verified inheritance and receipt provenance require separate proof.
export function checkCapturedBinding(expected, observed) {
  for (const key of ['siteUrl', 'webId', 'listId', 'identity', 'tenantId', 'appId', 'resource', 'sdkVersion']) {
    assert(typeof expected[key] === 'string' && expected[key].length > 0 && expected[key] === observed[key], `Binding mismatch: ${key}`);
  }
  assert.equal(observed.itemCount, 0, 'List must be empty');
  assert.equal(observed.hasUniqueRoleAssignments, true, 'Unique List permissions required');
  assert.match(expected.roleFingerprint ?? '', /^[a-f0-9]{64}$/);
  assert.equal(roleFingerprint(observed.assignments), expected.roleFingerprint, 'Role fingerprint differs');
}

// `readMetadata` is a separately qualified, metadata-only exact-target reader;
// this module does not claim to normalize arbitrary SharePoint XML or ACLs.
// The caller supplies the pinned SDK request object and an exclusive workload lock.
export async function provisionMirrorNative() {
  throw new Error('NATIVE_RELEASE_NOT_QUALIFIED');
}

// Retained for review only. No exported path invokes this unqualified adapter.
async function unqualifiedAdapter({ binding, headers, pin, receipt, sdk, readMetadata, withWorkloadLock, journalPath, digest } = {}) {
  assert(binding && pin && receipt && sdk && typeof readMetadata === 'function' && typeof withWorkloadLock === 'function', 'NATIVE_SCHEMA_ADAPTER_UNQUALIFIED');
  assert.equal(receipt.kind, 'mirror-empty-list-qualification');
  assert(typeof receipt.id === 'string' && receipt.id.length > 0, 'Exact access receipt required');
  assert.equal(receipt.complete, true);
  assert.equal(receipt.metadataOnly, true);
  assert.equal(receipt.uniqueAccessVerified, true);
  assert.equal(receipt.normalizationQualified, true);
  assert.equal(receipt.clientVerified, true);
  assert.equal(receipt.target.siteUrl, binding.siteUrl);
  assert.equal(receipt.target.webId, binding.webId);
  assert.equal(receipt.target.listId, binding.listId);
  assert.equal(receipt.target.identity, binding.identity);
  assert.equal(receipt.tenantId, pin.tenantId);
  assert.equal(receipt.appId, pin.appId);
  assert.equal(receipt.objectId, pin.objectId);
  assert.equal(receipt.sdkVersion, pin.sdkVersion);
  assert.equal(sdk.name, '@pnp/cli-microsoft365');
  assert.equal(sdk.version, pin.sdkVersion);
  assert.equal(pin.resource, new URL(binding.siteUrl).origin);
  assert.equal(receipt.resource, pin.resource);
  assert(typeof sdk.assertConnection === 'function' && sdk.assertConnection(pin) === true, 'Pinned SDK connection required');
  assert(typeof sdk.token === 'string', 'Cached token required');
  const claims = JSON.parse(Buffer.from(sdk.token.split('.')[1] ?? '', 'base64url').toString('utf8'));
  assert.equal(claims.tid, pin.tenantId);
  assert.equal(claims.oid, pin.objectId);
  assert.equal(claims.appid ?? claims.azp, pin.appId);
  assert.equal(claims.aud, pin.resource);
  assert(Number.isFinite(claims.exp) && claims.exp * 1000 > Date.now() + 90000, 'Cached token expired');
  assert.equal(typeof digest, 'string');
  assert(digest.length > 0 && typeof journalPath === 'string' && journalPath.length > 0);
  const expected = { ...binding, tenantId: pin.tenantId, appId: pin.appId, resource: pin.resource, sdkVersion: pin.sdkVersion, roleFingerprint: receipt.roleFingerprint };
  return withWorkloadLock(async () => {
    const lockPath = journalPath + '.lock';
    const lock = fs.openSync(lockPath, 'wx', 0o600);
    const lockStat = fs.fstatSync(lock);
    let fd;
    try {
      fs.writeFileSync(lock, `${process.pid}\n`); fs.fsyncSync(lock);
      fd = fs.openSync(journalPath, 'a+', 0o600);
      const directory = fs.openSync(path.dirname(journalPath), 'r');
      try { fs.fsyncSync(directory); } finally { fs.closeSync(directory); }
      const journal = {
        async read() {
          const raw = fs.readFileSync(journalPath, 'utf8');
          assert(!raw || raw.endsWith('\n'), 'Incomplete journal');
          return raw ? raw.trimEnd().split('\n').map(JSON.parse) : [];
        },
        async append(entry) { fs.writeSync(fd, JSON.stringify(entry) + '\n'); fs.fsyncSync(fd); },
      };
      async function inspect(target) {
        const snapshot = await readMetadata(target);
        checkCapturedBinding(expected, snapshot.observed);
        assert.equal(snapshot.accessReceiptId, receipt.id, 'Access receipt mismatch');
        return snapshot.schema;
      }
      async function send(operation) {
        const descriptor = schemaRequest(binding, headers, operation);
        const encoded = typeof descriptor.body === 'string' ? descriptor.body : JSON.stringify(descriptor.body);
        const state = { attempts: 0 };
        const interceptor = sdk.request.req.interceptors.request.use(config => guardNativeRequest(config, { method: descriptor.method, url: descriptor.url, body: encoded }, state));
        try {
          const response = await sdk.request.req.request({ method: descriptor.method, url: descriptor.url, data: encoded,
            headers: { authorization: 'Bearer ' + sdk.token, 'content-type': descriptor.contentType, 'X-RequestDigest': digest }, timeout: 30000, maxRedirects: 0, validateStatus: () => true });
          assert(response.status >= 200 && response.status < 300, `HTTP_${response.status}`);
          if (operation.kind === 'unique') {
            const result = typeof response.data === 'string' ? JSON.parse(response.data) : response.data;
            assert(Array.isArray(result) && result[0] && !result[0].ErrorInfo, 'CSOM setter failed');
          }
        } finally { sdk.request.req.interceptors.request.eject(interceptor); }
      }
      return await provisionMirror({ journal, inspect, create: (kind, value) => send({ kind, value }),
        async setUnique(name, target) {
          const snapshot = await readMetadata(target);
          checkCapturedBinding(expected, snapshot.observed);
          assert.equal(snapshot.accessReceiptId, receipt.id, 'Access receipt mismatch');
          assert(guid.test(snapshot.fieldIds?.SourceOrdinal), 'Exact field ID required');
          await send({ kind: 'unique', name, fieldId: snapshot.fieldIds.SourceOrdinal });
        },
      }, binding, headers);
    } finally {
      if (fd !== undefined) fs.closeSync(fd);
      const current = fs.lstatSync(lockPath);
      fs.closeSync(lock);
      if (current.dev === lockStat.dev && current.ino === lockStat.ino) fs.unlinkSync(lockPath);
    }
  });
}

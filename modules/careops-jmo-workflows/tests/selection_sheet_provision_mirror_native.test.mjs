import { test } from 'node:test';
import assert from 'node:assert/strict';
import { checkCapturedBinding, provisionMirrorNative, roleFingerprint, schemaRequest } from '../selection_sheet/provision_mirror_native.mjs';
import { mirrorWorklist } from '../selection_sheet/mirror_worklist.mjs';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';

test('fictional schema descriptors allow only exact retained operations', () => {
  const binding = { siteUrl: 'https://fictional.sharepoint.com/sites/example', listId: '22222222-2222-2222-2222-222222222222' };
  const headers = ['Fictional'];
  const schema = mirrorWorklist(headers);
  const ordinal = { ...schema.fields[0], xml: schema.fields[0].xml.replace(' EnforceUniqueValues="TRUE"', '') };
  const create = schemaRequest(binding, headers, { kind: 'field', value: ordinal });
  assert.match(create.url, /CreateFieldAsXml$/);
  assert(!create.body.parameters.SchemaXml.includes('EnforceUniqueValues'));
  const unique = schemaRequest(binding, headers, { kind: 'unique', name: 'SourceOrdinal', fieldId: '33333333-3333-3333-3333-333333333333' });
  assert.match(unique.body, /Name="EnforceUniqueValues"><Parameter Type="Boolean">true/);
  assert.match(unique.url, /client.svc\/ProcessQuery$/);
  assert.match(schemaRequest(binding, headers, { kind: 'view', value: schema.views[0] }).url, /views\/add$/);
  assert.throws(() => schemaRequest(binding, headers, { kind: 'field', value: schema.fields[0] }));
  assert.throws(() => schemaRequest(binding, headers, { kind: 'unique', name: 'Other', fieldId: '33333333-3333-3333-3333-333333333333' }));
});

test('fictional ACL fingerprint is insensitive to assignment and role order', () => {
  const assignments = [{ principalId: 2, roleIds: [8, 7] }, { principalId: 1, roleIds: [4] }];
  const reversed = [{ principalId: 1, roleIds: [4] }, { principalId: 2, roleIds: [7, 8] }];
  assert.equal(roleFingerprint(assignments), roleFingerprint(reversed));
  assert.throws(() => roleFingerprint([...assignments, assignments[0]]));
  assert.throws(() => roleFingerprint([{ principalId: 1, roleIds: [4, 4] }]));
});

test('fictional binding rejects changed ACL, inheritance, identity and nonempty Lists', () => {
  const assignments = [{ principalId: 1, roleIds: [2] }];
  const expected = { siteUrl: 'fictional', webId: 'web', listId: 'list', identity: 'user', tenantId: 'tenant', appId: 'app', resource: 'resource', sdkVersion: 'version', roleFingerprint: roleFingerprint(assignments) };
  const observed = { ...expected, itemCount: 0, hasUniqueRoleAssignments: true, assignments };
  checkCapturedBinding(expected, observed);
  for (const change of [{ identity: 'other' }, { listId: 'other' }, { itemCount: 1 }, { hasUniqueRoleAssignments: false }, { assignments: [{ principalId: 1, roleIds: [3] }] }]) {
    assert.throws(() => checkCapturedBinding(expected, { ...observed, ...change }));
  }
});

test('native operations fail closed while the two-send contract is unqualified', async () => {
  await assert.rejects(provisionMirrorNative(), /NATIVE_RELEASE_NOT_QUALIFIED/);
});

test('apparently complete dependencies cannot execute through native entry', async () => {
  const folder = fs.mkdtempSync(path.join(os.tmpdir(), 'mirror-fictional-'));
  try {
    const binding = { siteUrl: 'https://fictional.sharepoint.com/sites/test', webId: '11111111-1111-1111-1111-111111111111', listId: '22222222-2222-2222-2222-222222222222', identity: 'fictional@example.invalid' };
    const pin = { tenantId: 'tenant', objectId: 'user', appId: 'app', resource: 'https://fictional.sharepoint.com', sdkVersion: 'test' };
    const assignments = [{ principalId: 1, roleIds: [2] }];
    const receipt = { kind: 'mirror-empty-list-qualification', id: 'fictional', complete: true, metadataOnly: true, uniqueAccessVerified: true, normalizationQualified: true, clientVerified: true, target: binding, ...pin, roleFingerprint: roleFingerprint(assignments) };
    const schema = mirrorWorklist(['Fictional']);
    const state = { target: binding, list: schema.list, itemCount: 0, fields: [], views: [] };
    const observed = { ...binding, ...pin, itemCount: 0, hasUniqueRoleAssignments: true, assignments };
    const token = `x.${Buffer.from(JSON.stringify({ tid: pin.tenantId, oid: pin.objectId, appid: pin.appId, aud: pin.resource, exp: Math.floor(Date.now() / 1000) + 3600 })).toString('base64url')}.x`;
    let interceptor, calls = 0, failOnce = true;
    const req = { interceptors: { request: { use: fn => { interceptor = fn; return 1; }, eject: () => { interceptor = null; } } },
      async request(config) {
        interceptor(config); calls++;
        if (config.url.endsWith('CreateFieldAsXml')) {
          const xml = JSON.parse(config.data).parameters.SchemaXml;
          const field = schema.fields.find(value => value.xml === xml || value.xml.replace(' EnforceUniqueValues="TRUE"', '') === xml);
          state.fields.push({ ...field, xml });
          if (failOnce) { failOnce = false; throw new Error('lost acknowledgement'); }
        } else if (config.url.endsWith('/views/add')) state.views.push(schema.views[0]);
        else state.fields[0] = schema.fields[0];
        return { status: 200, data: config.url.endsWith('ProcessQuery') ? [{}] : {} };
      },
    };
    const args = { binding, headers: ['Fictional'], pin, receipt, sdk: { name: '@pnp/cli-microsoft365', version: 'test', token, assertConnection: () => true, request: { req } }, digest: 'fictional', journalPath: path.join(folder, 'journal'), withWorkloadLock: async fn => fn(), readMetadata: async () => ({ observed, schema: structuredClone(state), accessReceiptId: receipt.id, fieldIds: { SourceOrdinal: '33333333-3333-3333-3333-333333333333' } }) };
    let locks = 0, reads = 0, connections = 0;
    args.withWorkloadLock = async fn => { locks++; return fn(); };
    args.readMetadata = async () => { reads++; throw new Error('unexpected read'); };
    args.sdk.assertConnection = () => { connections++; return true; };
    await assert.rejects(provisionMirrorNative(args), /NATIVE_RELEASE_NOT_QUALIFIED/);
    assert.deepEqual([calls, locks, reads, connections], [0, 0, 0, 0]);
    assert.equal(fs.existsSync(args.journalPath), false);
  } finally { fs.rmSync(folder, { recursive: true, force: true }); }
});

// Apply the worklist to an explicitly bound SharePoint web through its retained session.

import assert from 'node:assert/strict';
import { open, readFile } from 'node:fs/promises';
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';
import { worklist, xml } from './worklist.mjs';

const content = 'application/json;odata=nometadata';
const listProperties = [...Object.keys(worklist.list), 'Id', 'ItemCount', ...Object.keys(worklist.validation)];
const fieldProperties = 'Id,InternalName,Title,TypeAsString,Indexed,Required,EnforceUniqueValues,SchemaXml,CustomFormatter';
const viewProperties = 'Id,Title,ViewQuery,RowLimit,Paged,DefaultView,PersonalView';

function guid(value) {
  assert.match(value ?? '', /^[a-f\d]{8}(?:-[a-f\d]{4}){3}-[a-f\d]{12}$/i, 'Expected a GUID');
  return value.toLowerCase();
}

export function target(binding) {
  const site = new URL(binding.siteUrl);
  assert(site.protocol === 'https:' && site.hostname.endsWith('.sharepoint.com') &&
    !site.search && !site.hash && !site.username && !site.password && !site.port,
  'Use the exact SharePoint Online web URL');
  return {
    siteUrl: site.href.replace(/\/$/, ''),
    webId: guid(binding.webId),
    listId: binding.listId ? guid(binding.listId) : undefined,
  };
}

function collection(response) {
  assert(Array.isArray(response.value) && !response['odata.nextLink'] && !response['@odata.nextLink'],
    'Incomplete SharePoint readback');
  return response.value;
}

function transport(session, site, note) {
  let digest;
  async function send(method, path, data, headers = {}) {
    // Return every HTTP response to this caller. The CLI's generic exception handler retries 429/503.
    const response = await session.request[method]({
      url: site + path, data, headers: { accept: content, 'content-type': content, ...headers },
      responseType: 'json', timeout: 25_000, maxRedirects: 0, fullResponse: true,
      validateStatus: () => true,
    });
    assert(response.status >= 200 && response.status < 300, `SharePoint HTTP ${response.status}`);
    return response.data;
  }
  return {
    get: path => send('get', '/_api/' + path),
    async mutate(label, path, data, { merge = false, csom = false } = {}) {
      if (!digest) {
        const context = await send('post', '/_api/contextinfo');
        digest = context.FormDigestValue;
        assert(digest, 'Missing SharePoint request digest');
      }
      await note({ state: 'intent', label, path });
      const headers = { 'X-RequestDigest': digest };
      if (merge) Object.assign(headers, { 'IF-MATCH': '*', 'X-HTTP-Method': 'MERGE' });
      if (csom) Object.assign(headers, { accept: 'application/json', 'content-type': 'text/xml' });
      // Views.Add expects the verbose OData collection envelope for ViewFields.
      if (path.endsWith('/views/add')) headers['content-type'] = 'application/json;odata=verbose';
      let result = await send('post', csom ? '/_vti_bin/client.svc/ProcessQuery' : '/_api/' + path, data, headers);
      if (csom) {
        if (typeof result === 'string') result = JSON.parse(result);
        assert(Array.isArray(result) && result[0] && !result[0].ErrorInfo, 'SharePoint rejected the column update');
      }
      await note({ state: 'response', label, id: result?.Id ?? null });
      return result;
    },
  };
}

function setField(listId, fieldId, name, type, value) {
  // Typed setter follows the same CSOM field route as CLI for Microsoft 365.
  return '<Request AddExpandoFieldTypeSuffix="true" SchemaVersion="15.0.0.0" LibraryVersion="16.0.0.0"' +
    ' ApplicationName="JMO selection sheet pilot" xmlns="http://schemas.microsoft.com/sharepoint/clientquery/2009">' +
    '<Actions><ObjectPath Id="9" ObjectPathId="5"/>' +
    `<SetProperty Id="6" ObjectPathId="5" Name="${name}"><Parameter Type="${type}">${xml(value)}</Parameter></SetProperty>` +
    '<Method Id="7" ObjectPathId="5" Name="UpdateAndPushChanges"><Parameters><Parameter Type="Boolean">false</Parameter></Parameters></Method></Actions>' +
    '<ObjectPaths><StaticProperty Id="1" TypeId="{3747adcd-a3c3-41b9-bfab-4a64dd2f1e0a}" Name="Current"/>' +
    '<Property Id="2" ParentId="1" Name="Web"/><Property Id="3" ParentId="2" Name="Lists"/>' +
    `<Method Id="8" ParentId="3" Name="GetById"><Parameters><Parameter Type="Guid">${listId}</Parameter></Parameters></Method>` +
    '<Property Id="4" ParentId="8" Name="Fields"/>' +
    `<Method Id="5" ParentId="4" Name="GetById"><Parameters><Parameter Type="Guid">${fieldId}</Parameter></Parameters></Method>` +
    '</ObjectPaths></Request>';
}

function fieldAttribute(schema, name) {
  const match = schema.match(new RegExp(`\\s${name}=(["'])(.*?)\\1`, 'i'));
  return match?.[2];
}

function checkField(actual, expected) {
  assert.equal(actual.Title, expected.title, expected.name + ' display name');
  assert.equal(actual.TypeAsString, expected.type, expected.name + ' field type');
  for (const name of ['Format', 'ShowInNewForm', 'ShowInEditForm']) {
    const value = fieldAttribute(expected.xml, name);
    if (value) assert.equal(fieldAttribute(actual.SchemaXml, name)?.toLowerCase(), value.toLowerCase(), expected.name + ' ' + name);
  }
  if (expected.name === 'ApplicationRef' || expected.name === 'FlowScope') {
    assert.equal(actual.Indexed, true, expected.name + ' index');
  }
  if (expected.name === 'ApplicationRef') assert.equal(actual.Required, true, 'ApplicationRef is required');
  if (expected.name === 'FollowUpOwner') {
    const mode = fieldAttribute(actual.SchemaXml, 'UserSelectionMode')?.toLowerCase();
    assert(['0', 'peopleonly'].includes(mode), 'Assign an individual officer');
    assert.notEqual(fieldAttribute(actual.SchemaXml, 'Mult')?.toLowerCase(), 'true', 'One officer per case');
  }
  if (expected.name === 'FollowUpStatus') {
    assert.equal(actual.SchemaXml.match(/<Default>([^<]+)<\/Default>/i)?.[1], 'Unreviewed');
    assert.deepEqual(
      [...actual.SchemaXml.matchAll(/<CHOICE>([^<]+)<\/CHOICE>/gi)].map(match => match[1]),
      ['Unreviewed', 'Outstanding', 'Received'],
    );
    assert.notEqual(fieldAttribute(actual.SchemaXml, 'FillInChoice')?.toLowerCase(), 'true');
  }
}

const caml = value => value.replace(/'/g, '"').replace(/\s+\/>/g, '/>').replace(/>\s+</g, '><').trim();
const formula = value => (value ?? '').replace(/^=/, '');

async function inspect(api, id, path) {
  const list = await api.get(path + '?$select=' + listProperties.join(','));
  assert.equal(guid(list.Id), id, 'Unexpected List ID');
  for (const name of ['Title', 'Description', 'BaseTemplate']) {
    assert.equal(list[name], worklist.list[name], 'The List is outside the selection-sheet pilot: ' + name);
  }
  const fields = collection(await api.get(path + '/fields?$select=' + fieldProperties + '&$top=500'));
  const views = collection(await api.get(path + '/views?$select=' + viewProperties + '&$top=100'));
  assert(fields.some(field => field.InternalName === 'Title' && field.TypeAsString === 'Text'), 'Missing Title field');
  const missingFields = worklist.fields.filter(expected => {
    const actual = fields.find(field => field.InternalName === expected.name);
    if (actual) checkField(actual, expected);
    return !actual;
  });
  const reference = fields.find(field => field.InternalName === 'ApplicationRef');
  let formatNeeded = true;
  if (reference?.CustomFormatter) {
    assert.deepEqual(JSON.parse(reference.CustomFormatter), worklist.referenceFormatter, 'Existing reference formatting differs');
    formatNeeded = false;
  }
  const missingViews = [];
  for (const expected of worklist.views) {
    const matches = views.filter(view => view.Title === expected.Title);
    assert(matches.length <= 1, 'Duplicate view name: ' + expected.Title);
    if (!matches.length) {
      missingViews.push(expected);
      continue;
    }
    const [actual] = matches;
    assert.equal(caml(actual.ViewQuery), caml(expected.Query), expected.Title + ' query');
    assert.equal(actual.Paged, true, expected.Title + ' pagination');
    assert.equal(actual.RowLimit, expected.RowLimit, expected.Title + ' row limit');
    assert.equal(actual.DefaultView, expected.SetAsDefaultView, expected.Title + ' default');
    assert.equal(actual.PersonalView, false, expected.Title + ' visibility');
    const viewFields = await api.get(`${path}/views(guid'${guid(actual.Id)}')/viewfields`);
    assert.deepEqual(viewFields.Items ?? viewFields.value, expected.ViewFields.results, expected.Title + ' fields');
  }
  if (list.ValidationFormula) {
    assert.equal(formula(list.ValidationFormula), formula(worklist.validation.ValidationFormula), 'Existing List validation differs');
  }
  const { EnableVersioning, EnableAttachments, DisableGridEditing } = worklist.list;
  const settings = { EnableVersioning, EnableAttachments, DisableGridEditing, ...worklist.validation };
  const changeSettings = Object.entries(settings).some(([name, value]) =>
    name === 'ValidationFormula' ? formula(list[name]) !== formula(value) : list[name] !== value);
  return { list, missingFields, reference, formatNeeded, missingViews, settings, changeSettings };
}

function pending(state) {
  return state.missingFields.length || state.reference?.EnforceUniqueValues !== true ||
    state.formatNeeded || state.missingViews.length || state.changeSettings;
}

export async function configure(session, binding, mode, note) {
  const { siteUrl, webId, listId } = target(binding);
  assert(['apply', 'verify'].includes(mode));
  assert(mode === 'apply' ? typeof note === 'function' : listId, 'Apply requires a journal and verify requires a List ID');
  const api = transport(session, siteUrl, note);
  const web = await api.get('web?$select=Id,Url,EffectiveBasePermissions');
  assert.equal(guid(web.Id), webId, 'Unexpected SharePoint web ID');
  assert.equal(web.Url.replace(/\/$/, '').toLowerCase(), siteUrl.toLowerCase(), 'Unexpected SharePoint web URL');
  const user = await api.get('web/currentuser?$select=Email');
  assert(session.upn && user.Email?.toLowerCase() === session.upn.toLowerCase(), 'Unexpected SharePoint user');
  if (mode === 'apply') {
    assert((BigInt(web.EffectiveBasePermissions.Low) & (1n << 11n)) !== 0n, 'Manage Lists permission is required');
  }
  let id = listId;
  if (!id) {
    const matches = collection(await api.get(`web/lists?$select=Id,Title&$filter=Title%20eq%20'${encodeURIComponent(worklist.list.Title)}'`));
    assert.equal(matches.length, 0, 'A List of that title already exists. Read back its identity before resuming.');
    id = guid((await api.mutate('create list', 'web/lists', worklist.list)).Id);
  }
  const path = `web/lists(guid'${id}')`;
  let state = await inspect(api, id, path);
  if (mode === 'apply' && pending(state)) {
    assert.equal(state.list.ItemCount, 0, 'Provision only an empty pilot List');
    for (const field of state.missingFields) {
      // Read back the index before requesting uniqueness through the typed SharePoint setter.
      const schema = field.xml.replace(' EnforceUniqueValues="TRUE"', '');
      const added = await api.mutate('create ' + field.name, path + '/fields/CreateFieldAsXml',
        { parameters: { SchemaXml: schema, Options: 9 } });
      assert.equal(added.InternalName, field.name);
    }
    state = await inspect(api, id, path);
    const referenceId = guid(state.reference?.Id);
    if (state.reference.EnforceUniqueValues !== true) {
      await api.mutate('require unique application reference', 'field ' + referenceId,
        setField(id, referenceId, 'EnforceUniqueValues', 'Boolean', 'true'), { csom: true });
    }
    if (state.changeSettings) await api.mutate('set List and receipt validation', path, state.settings, { merge: true });
    if (state.formatNeeded) {
      await api.mutate('format receipt action', 'field ' + referenceId,
        setField(id, referenceId, 'CustomFormatter', 'String', JSON.stringify(worklist.referenceFormatter)), { csom: true });
    }
    for (const view of state.missingViews) {
      await api.mutate('create view ' + view.Title, path + '/views/add', { parameters: view });
    }
    state = await inspect(api, id, path);
  }
  assert(!pending(state), 'The pilot List is missing required fields, views or receipt rules');
  return { edition: worklist.edition, siteUrl, webId, listId: id, views: worklist.views.map(view => view.Title) };
}

async function main(args) {
  const [mode, bindingFile, sessionFile, journalFile] = args;
  if (mode === 'definition' && args.length === 1) {
    console.log(JSON.stringify(worklist, null, 2));
    return;
  }
  assert((mode === 'verify' && args.length === 3) || (mode === 'apply' && args.length === 4),
    'Usage: provision_worklist.mjs definition | verify BINDING SESSION | apply BINDING SESSION JOURNAL');
  const binding = target(JSON.parse(await readFile(bindingFile, 'utf8')));
  const adapter = await import(pathToFileURL(resolve(sessionFile)).href);
  const session = await adapter.session();
  const journal = mode === 'apply' ? await open(journalFile, 'wx', 0o600) : undefined;
  const note = async event => {
    await journal.write(JSON.stringify({ at: new Date().toISOString(), ...event }) + '\n');
    await journal.sync();
  };
  try {
    if (journal) await note({ state: 'bound', ...binding, edition: worklist.edition });
    const result = await configure(session, binding, mode, note);
    if (journal) await note({ state: 'verified', ...result });
    console.log(JSON.stringify(result, null, 2));
  } finally {
    await journal?.close();
  }
}

if (process.argv[1] && pathToFileURL(resolve(process.argv[1])).href === import.meta.url) {
  try {
    await main(process.argv.slice(2));
  } catch (error) {
    console.error(error.code === 'ERR_ASSERTION' ? error.message : 'SharePoint setup stopped before verification. Inspect the private journal and read back the target.');
    process.exitCode = 1;
  }
}

import assert from 'node:assert/strict';
import { test } from 'node:test';
import { readFileSync } from 'node:fs';

import { worklist } from '../selection_sheet/worklist.mjs';

const fieldsByName = Object.fromEntries(worklist.fields.map(field => [field.name, field]));

test('the List definition exposes the sync contract and the officer fields', () => {
  assert.equal(worklist.list.EnableVersioning, true);
  assert.equal(worklist.list.DisableGridEditing, true);
  const workflow = readFileSync(new URL('../selection_sheet/flow.py', import.meta.url), 'utf8');
  for (const name of ['ApplicationRef', 'FlowScope', 'Unit', 'SourceStatus',
    'SourcePresence', 'SourceVersion', 'SourceCheckedAt']) {
    assert.ok(new RegExp(`\\b${name}\\b`).test(workflow), name);
    assert.match(fieldsByName[name].xml, /ShowInEditForm="FALSE"/);
  }
  assert.match(fieldsByName.ApplicationRef.xml, /Required="TRUE"/);
  assert.match(fieldsByName.ApplicationRef.xml, /Indexed="TRUE"/);
  assert.match(fieldsByName.ApplicationRef.xml, /EnforceUniqueValues="TRUE"/);
  assert.match(fieldsByName.FlowScope.xml, /Indexed="TRUE"/);
  assert.match(fieldsByName.FollowUpStatus.xml, /<Default>Unreviewed<\/Default>/);
  assert.match(fieldsByName.FollowUpOwner.xml, /Type="User".*UserSelectionMode="PeopleOnly"/);
  for (const name of ['DueDate', 'ReceivedDate']) {
    assert.match(fieldsByName[name].xml, /Format="DateOnly"/);
  }
});

test('the native views use follow-up state, current owner and recorded receipt', () => {
  const [review, outstanding] = worklist.views;
  assert.equal(review.Title, 'Needs review');
  assert.equal(review.SetAsDefaultView, true);
  assert.match(review.Query, /<Value Type="Choice">Unreviewed<\/Value>/);
  assert.match(review.Query, /<Value Type="Text">Not seen - review<\/Value>/);
  assert.equal(outstanding.Title, 'My outstanding documents');
  assert.match(outstanding.Query, /<FieldRef Name="FollowUpOwner" LookupId="TRUE"\s*\/><Value Type="Integer"><UserID\s*\/><\/Value>/);
  assert.match(outstanding.Query, /<Value Type="Choice">Outstanding<\/Value>/);
  for (const view of worklist.views) {
    assert.equal(view.Paged, true);
    assert.match(view.Query, /<IsNull><FieldRef Name="ReceivedDate"\s*\/><\/IsNull>/);
    assert.ok(view.ViewFields.results.includes('FollowUpStatus'), 'formatter context field');
  }
});

test('receipt paired validation and native item edit are in the setup definition', () => {
  assert.equal(worklist.validation.ValidationFormula,
    '=IF([Follow-up status]="Received",NOT(ISBLANK([Date received])),ISBLANK([Date received]))');
  assert.match(worklist.validation.ValidationMessage, /Save.*together/);
  const action = worklist.referenceFormatter.children.find(child => child.elmType === 'button');
  assert.equal(action.customRowAction.action, 'editProps');
  assert.match(action.txtContent, /Record receipt/);
});

const { configure } = await import('../selection_sheet/provision_worklist.mjs');
const web = { siteUrl: 'https://fictional.sharepoint.com/sites/rehearsal', webId: '11111111-1111-4111-8111-111111111111' };
const listId = '22222222-2222-4222-8222-222222222222';

function fakeSite() {
  let list;
  const fields = [{ InternalName: 'Title', TypeAsString: 'Text' }];
  const views = [];
  const writes = [];
  let nextFailure;
  const currentUser = 'officer@example.invalid';
  const reply = data => ({ status: 200, data });
  const request = {
    get: async options => {
      const p = options.url.split('/_api/')[1];
      if (p.startsWith('web?')) return reply({ Id: web.webId, Url: web.siteUrl, EffectiveBasePermissions: { Low: '2048' } });
      if (p.startsWith('web/currentuser?')) return reply({ Email: currentUser });
      if (p.startsWith('web/lists?')) return reply({ value: list ? [{ Id: listId, Title: list.Title }] : [] });
      assert(p.startsWith(`web/lists(guid'${listId}')`));
      if (p.includes('/fields?')) return reply({ value: fields });
      if (p.endsWith('/viewfields')) {
        const row = views.find(view => p.includes(view.Id));
        return reply({ Items: row.columns });
      }
      if (p.includes('/views?')) return reply({ value: views });
      return reply(list);
    },
    post: async options => {
      assert.equal(options.maxRedirects, 0);
      assert.equal(options.fullResponse, true);
      assert.equal(options.validateStatus(503), true, 'return throttling without CLI retry');
      if (options.url.endsWith('/contextinfo')) return reply({ FormDigestValue: 'fictional' });
      assert.equal(options.headers['X-RequestDigest'], 'fictional');
      const { data } = options;
      assert(!options.url.includes('/items'));
      writes.push({ url: options.url, data });
      if (options.url.endsWith('/_api/web/lists')) {
        assert(!list, 'a List of this name already exists');
        list = { ...data, Id: listId, ItemCount: 0 };
        if (nextFailure === 'create commit') {
          nextFailure = undefined;
          return { status: 503 };
        }
        return reply(list);
      }
      if (options.url.endsWith('/fields/CreateFieldAsXml')) {
        const schema = data.parameters.SchemaXml;
        const name = schema.match(/ Name="([^"]+)"/)[1];
        assert(!fields.some(field => field.InternalName === name));
        const expected = fieldsByName[name];
        const col = {
          Id: '33333333-3333-4333-8333-' + String(fields.length).padStart(12, '0'),
          InternalName: name, Title: expected.title, TypeAsString: expected.type, SchemaXml: schema,
          Indexed: schema.includes('Indexed="TRUE"'), Required: schema.includes('Required="TRUE"'),
          EnforceUniqueValues: false,
        };
        fields.push(col);
        return reply(col);
      }
      if (options.url.endsWith('/client.svc/ProcessQuery')) {
        const ref = fields.find(field => field.InternalName === 'ApplicationRef');
        assert.ok(data.includes(ref.Id));
        assert.ok(data.includes(listId));
        if (data.includes('Name="EnforceUniqueValues"')) {
          assert.match(data, /<Parameter Type="Boolean">true<\/Parameter>/);
          assert.equal(ref.Indexed, true);
          ref.EnforceUniqueValues = true;
        } else {
          assert.match(data, /Name="CustomFormatter"><Parameter Type="String">/);
          ref.CustomFormatter = JSON.stringify(worklist.referenceFormatter);
          if (nextFailure === 'format commit') {
            nextFailure = undefined;
            return { status: 503 };
          }
        }
        return reply([{}]);
      }
      if (options.url.endsWith('/views/add')) {
        assert.equal(options.headers['content-type'], 'application/json;odata=verbose');
        const view = data.parameters;
        assert(!views.some(row => row.Title === view.Title));
        const saved = {
          Id: '44444444-4444-4444-8444-' + String(views.length).padStart(12, '0'),
          Title: view.Title, ViewQuery: view.Query, Paged: view.Paged, RowLimit: view.RowLimit,
          DefaultView: view.SetAsDefaultView, PersonalView: view.PersonalView, columns: view.ViewFields.results,
        };
        views.push(saved);
        return reply(saved);
      }
      assert.equal(options.headers['X-HTTP-Method'], 'MERGE');
      Object.assign(list, data);
      return reply(null);
    },
  };
  return {
    session: { request, upn: currentUser },
    writes, fields, views,
    fault(point) { nextFailure = point; },
    populated() { list.ItemCount = 1; },
  };
}

test('provisioning reads back its List and is a no-op on repeat', async () => {
  const fake = fakeSite();
  const journal = [];
  const result = await configure(fake.session, web, 'apply', event => journal.push(event));
  assert.deepEqual(result.views, ['Needs review', 'My outstanding documents']);
  assert.equal(result.listId, listId);
  assert.equal(fake.fields.find(field => field.InternalName === 'ApplicationRef').EnforceUniqueValues, true);
  assert.equal(journal.length, fake.writes.length * 2);
  assert.ok(journal.every((event, i) => event.state === (i % 2 ? 'response' : 'intent')));
  const count = fake.writes.length;
  await configure(fake.session, { ...web, listId }, 'verify');
  fake.populated();
  await configure(fake.session, { ...web, listId }, 'apply', () => assert.fail('unexpected write'));
  assert.equal(fake.writes.length, count);
});

test('an uncertain List creation is located by readback before resuming by ID', async () => {
  const fake = fakeSite();
  fake.fault('create commit');
  await assert.rejects(configure(fake.session, web, 'apply', () => {}), /503/);
  assert.equal(fake.writes.length, 1);
  await assert.rejects(configure(fake.session, web, 'apply', () => {}), /already exists/);
  assert.equal(fake.writes.length, 1);
  await configure(fake.session, { ...web, listId }, 'apply', () => {});
  assert.equal(fake.writes.filter(write => write.url.endsWith('/_api/web/lists')).length, 1);
});

test('a failed formatter response is read back without sending it twice', async () => {
  const fake = fakeSite();
  fake.fault('format commit');
  await assert.rejects(configure(fake.session, web, 'apply', () => {}), /503/);
  await configure(fake.session, { ...web, listId }, 'apply', () => {});
  const formats = fake.writes.filter(write => String(write.data).includes('Name="CustomFormatter"'));
  assert.equal(formats.length, 1);
  assert.equal(fake.views.length, 2);
});

test('wrong identity or a divergent view prevents a write', async () => {
  const fake = fakeSite();
  await assert.rejects(configure({ ...fake.session, upn: 'other@example.invalid' }, web, 'apply', () => {}), /Unexpected SharePoint user/);
  assert.equal(fake.writes.length, 0);
  await configure(fake.session, web, 'apply', () => {});
  fake.views[0].ViewQuery = '<OrderBy><FieldRef Name="ID"/></OrderBy>';
  const count = fake.writes.length;
  await assert.rejects(configure(fake.session, { ...web, listId }, 'apply', () => {}), /Needs review query/);
  assert.equal(fake.writes.length, count);
});

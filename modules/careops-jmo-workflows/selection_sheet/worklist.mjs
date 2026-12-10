// Native SharePoint schema for the selection-sheet pilot.

const statuses = ['Unreviewed', 'Outstanding', 'Received'];
const followUpStatus = 'Follow-up status';
const dateReceived = 'Date received';

export function xml(value) {
  return String(value).replaceAll('&', '&amp;').replaceAll('<', '&lt;')
    .replaceAll('>', '&gt;').replaceAll('"', '&quot;').replaceAll("'", '&apos;');
}

function field(name, title, type = 'Text', { source = false, attributes = {}, body = '' } = {}) {
  const schema = {
    Type: type, Name: name, StaticName: name, DisplayName: title, ...attributes,
  };
  if (source) {
    schema.ShowInNewForm = 'FALSE';
    schema.ShowInEditForm = 'FALSE';
  }
  const properties = Object.entries(schema).map(([key, value]) => `${key}="${xml(value)}"`).join(' ');
  return { name, title, type, xml: `<Field ${properties}>${body}</Field>` };
}

const fields = [
  field('ApplicationRef', 'Application reference', 'Text', {
    source: true, attributes: { Required: 'TRUE', Indexed: 'TRUE', EnforceUniqueValues: 'TRUE' },
  }),
  field('FlowScope', 'Refresh scope', 'Text', {
    source: true, attributes: { Indexed: 'TRUE' },
  }),
  field('Unit', 'Unit', 'Text', { source: true }),
  field('SourceStatus', 'Workbook status', 'Text', { source: true }),
  field('SourcePresence', 'Workbook presence', 'Text', { source: true }),
  field('SourceVersion', 'Workbook version', 'Text', { source: true }),
  field('SourceCheckedAt', 'Last source change', 'DateTime', {
    source: true, attributes: { Format: 'DateTime' },
  }),
  field('FollowUpOwner', 'Assigned officer', 'User', {
    attributes: { UserSelectionMode: 'PeopleOnly', List: 'UserInfo', Mult: 'FALSE' },
  }),
  field('DueDate', 'Due date', 'DateTime', { attributes: { Format: 'DateOnly' } }),
  field('FollowUpStatus', followUpStatus, 'Choice', {
    attributes: {
      Format: 'Dropdown', FillInChoice: 'FALSE',
      Description: 'Choose Received and enter Date received in the same edit.',
    },
    body: `<Default>${statuses[0]}</Default><CHOICES>${statuses.map(value => `<CHOICE>${value}</CHOICE>`).join('')}</CHOICES>`,
  }),
  field('ReceivedDate', dateReceived, 'DateTime', {
    attributes: { Format: 'DateOnly', Description: 'Enter the date Workforce received the selection sheet.' },
  }),
];

const equal = (name, type, value) =>
  `<Eq><FieldRef Name="${name}"/><Value Type="${type}">${xml(value)}</Value></Eq>`;
const blank = name => `<IsNull><FieldRef Name="${name}"/></IsNull>`;
const and = (a, b) => `<And>${a}${b}</And>`;
const or = (a, b) => `<Or>${a}${b}</Or>`;
const outstanding = equal('FollowUpStatus', 'Choice', 'Outstanding');
const ownerIsMe = '<Eq><FieldRef Name="FollowUpOwner" LookupId="TRUE"/>' +
  '<Value Type="Integer"><UserID/></Value></Eq>';
const requiresReview = or(
  or(equal('FollowUpStatus', 'Choice', 'Unreviewed'), blank('FollowUpStatus')),
  and(outstanding, or(blank('FollowUpOwner'), equal('SourcePresence', 'Text', 'Not seen - review'))),
);

function view(title, columns, clause, sorting, isDefault = false) {
  return {
    Title: title,
    ViewFields: { results: columns },
    Query: `<Where>${and(blank('ReceivedDate'), clause)}</Where><OrderBy>${sorting}</OrderBy>`,
    Paged: true,
    RowLimit: 50,
    PersonalView: false,
    SetAsDefaultView: isDefault,
  };
}

export const worklist = {
  edition: 1,
  list: {
    Title: 'JMO selection sheet pilot',
    Description: 'JMO selection sheet follow-up pilot worklist.',
    BaseTemplate: 100,
    EnableVersioning: true,
    EnableAttachments: false,
    DisableGridEditing: true,
  },
  fields,
  validation: {
    ValidationFormula: `=IF([${followUpStatus}]="Received",NOT(ISBLANK([${dateReceived}])),ISBLANK([${dateReceived}]))`,
    ValidationMessage: 'Save Received and Date received together. Clear Date received before saving an open status.',
  },
  views: [
    view('Needs review', [
      'ApplicationRef', 'Unit', 'FollowUpStatus', 'SourceStatus', 'SourcePresence',
      'FollowUpOwner', 'DueDate', 'SourceCheckedAt',
    ], requiresReview, '<FieldRef Name="Modified" Ascending="FALSE"/><FieldRef Name="ID"/>', true),
    view('My outstanding documents', [
      'ApplicationRef', 'Unit', 'DueDate', 'FollowUpStatus', 'FollowUpOwner',
      'SourceStatus', 'SourcePresence', 'SourceCheckedAt',
    ], and(outstanding, ownerIsMe),
    '<FieldRef Name="DueDate" Ascending="TRUE"/><FieldRef Name="ApplicationRef"/>'),
  ],
  referenceFormatter: {
    $schema: 'https://developer.microsoft.com/json-schemas/sp/v2/column-formatting.schema.json',
    elmType: 'div',
    style: { display: 'flex', 'align-items': 'center', 'flex-wrap': 'wrap', gap: '6px' },
    children: [
      { elmType: 'span', txtContent: '@currentField' },
      {
        elmType: 'button',
        txtContent: "=if([$FollowUpStatus] == 'Outstanding', 'Record receipt', 'Review follow-up')",
        customRowAction: { action: 'editProps' },
        attributes: {
          'aria-label': "=if([$FollowUpStatus] == 'Outstanding', 'Record receipt for ', 'Review follow-up for ') + @currentField",
          class: 'ms-fontColor-themePrimary ms-bgColor-transparent',
        },
        style: {
          display: "=if([$FollowUpStatus] == 'Received', 'none', 'inline-flex')",
          border: '0', padding: '4px', cursor: 'pointer', 'text-decoration': 'underline',
        },
      },
    ],
  },
};

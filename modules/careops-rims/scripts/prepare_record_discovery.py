"""Add a relevance-aware discovery reader to an exact existing model preimage.

No confirmed tables, relationships, schedules or source registers are changed.
SPDX-License-Identifier: Apache-2.0
"""
import base64
import copy
import json
from scripts.deploy_report_definition import parts, fingerprint
from scripts.prepare_outcome_binding import expression
from scripts.prepare_outcome_reader import emit

COLUMNS = ('RecordScope', 'RecordKey', 'Title', 'Source', 'SourceStatus', 'ReviewStatus',
           'SourceURL', 'ObservedUTC', 'Verification', 'RelevanceState', 'RelevanceReason')


def literal(value):
    return '"' + value.replace('#', '#(#)').replace('"', '""') + '"'


def source(qgip_rows, assertions_target):
    if set(assertions_target) != {'site', 'list_id'}:
        raise ValueError('Exact existing source assertion target required')
    # Validate the target through the existing source-binding URL validator.
    expression(dict(listUrl=assertions_target['site'] + "/_api/web/lists(guid'" + assertions_target['list_id'] + "')",
                    itemId=1, journalField='RelevanceJournal', projectionField='RelevanceProjection'))
    rows = []
    for row in qgip_rows:
        if row.get('ReviewStatus') != 'Needs Review' or row.get('IdentityStatus') != 'CandidateUnproven':
            raise ValueError('Retained QGIP source-only discovery rows required')
        if not isinstance(row.get('SourceID'), str) or not row['SourceID'].strip():
            raise ValueError('Stable QGIP Service ID required')
        rows.append(dict(RecordScope='qgip', RecordKey=row['SourceID'], Title=row['Title'], Source='QGIP',
                         SourceStatus=row['SourceStatus'], ReviewStatus=row['ReviewStatus'],
                         SourceURL=row['URL'], ObservedUTC=row['RetrievedUTC'],
                         Verification='Retained annual catalogue; current availability unverified'))
    if len({r['RecordKey'] for r in rows}) != len(rows):
        raise ValueError('Duplicate QGIP discovery key')
    encoded = literal(json.dumps(rows, ensure_ascii=False, separators=(',', ':'), allow_nan=False))
    return '''let
    TextValue = (R as record, N as text) as nullable text => let V=Record.FieldOrDefault(R,N,null) in if V=null then null else Text.From(V,"en-US"),
    Project = (T as table, Scope as text, Key as text, Names as list, Verification as text) as table => Table.FromRecords(List.Transform(Table.ToRecords(T), (R) => [RecordScope=Scope, RecordKey=TextValue(R,Key), Title=TextValue(R,Names{0}), Source=TextValue(R,Names{1}), SourceStatus=TextValue(R,Names{2}), ReviewStatus=TextValue(R,Names{3}), SourceURL=TextValue(R,Names{4}), ObservedUTC=TextValue(R,Names{5}), Verification=Verification]), {"RecordScope","RecordKey","Title","Source","SourceStatus","ReviewStatus","SourceURL","ObservedUTC","Verification"}, MissingField.UseNull),
    Grants = Project(#"Grants Registry", "opportunity", "OpportunityKey", {"Title","Source","Status","ReviewStatus","URL","RetrievedUTC"}, "Source record; relevance is separate from review"),
    Activities = Project(#"DORA Activity Registry", "dora-activities", "DORAActivityKey", {"Title","DORAResourceName","__unknown__","__unknown__","DORASourceURL","DORAObservedUTC"}, "Source activity; project/output links require separate confirmation"),
    Publications = Project(Publication, "publication", "CanonicalKey", {"Title","SourceSet","PublicationNotice","RegisterReviewStatus","PubMedURL","RefreshedAtUTC"}, "Existing publication register; classifications retain their own review state"),
    AssertionLists = SharePoint.Tables(''' + literal(assertions_target['site']) + ''', [Implementation="2.0", ViewMode="All"]),
    AssertionItems = AssertionLists{[Id=''' + literal(assertions_target['list_id']) + ''']}[Items],
    Assertions = Project(AssertionItems, "source-assertions", "SourceKey", {"Title","Source","ContextKind","__unknown__","SourceURL","__unknown__"}, "Candidate source assertion; not a confirmed identity or relationship"),
    QGIP = Table.FromRecords(Json.Document(''' + encoded + '''), {"RecordScope","RecordKey","Title","Source","SourceStatus","ReviewStatus","SourceURL","ObservedUTC","Verification"}, MissingField.Error),
    Combined = Table.Buffer(Table.Combine({Grants,Activities,Publications,Assertions,QGIP})),
    ValidKeys = List.AllTrue(List.Transform(Table.ToRecords(Combined), each [RecordKey]<>null and Text.Trim([RecordKey])<>"" and [RecordKey]=Text.Trim([RecordKey]))),
    UniqueKeys = Table.RowCount(Table.Distinct(Table.SelectColumns(Combined,{"RecordScope","RecordKey"})))=Table.RowCount(Combined),
    Checked = if ValidKeys and UniqueKeys then Combined else error "Missing or duplicate typed discovery identity; reconcile before display",
    Policy = Json.Document(RelevanceProjection),
    Decisions = Table.FromRecords(Policy[decisions], {"scope","record_key","excluded","reason"}, MissingField.Error),
    UniqueDecisions = Table.RowCount(Table.Distinct(Table.SelectColumns(Decisions,{"scope","record_key"})))=Table.RowCount(Decisions),
    Joined = if UniqueDecisions then Table.NestedJoin(Checked,{"RecordScope","RecordKey"},Decisions,{"scope","record_key"},"Decision",JoinKind.LeftOuter) else error "Duplicate relevance decision",
    Expanded = Table.ExpandTableColumn(Joined,"Decision",{"excluded","reason"},{"Excluded","RelevanceReason"}),
    State = Table.AddColumn(Expanded,"RelevanceState",each if [Excluded]=true then "Excluded" else "Included",type text),
    Result = Table.RemoveColumns(State,{"Excluded"})
in Result'''


def prepare(model, *, expected_sha256, relevance_target, assertions_target, qgip_rows):
    if fingerprint(model) != expected_sha256 or model.get('definition', {}).get('format') != 'TMDL':
        raise ValueError('Exact complete TMDL preimage required')
    original = parts(model)
    required = {'definition/tables/Publication.tmdl', 'definition/tables/Grants Registry.tmdl',
                'definition/tables/DORA Activity Registry.tmdl', 'definition/expressions.tmdl', 'definition/model.tmdl'}
    if not required <= set(original):
        raise ValueError('Existing register tables required')
    if (relevance_target.get('journalField'), relevance_target.get('projectionField')) != ('RelevanceJournal', 'RelevanceProjection'):
        raise ValueError('Dedicated relevance binding required')
    path = 'definition/tables/DiscoveryRecords.tmdl'
    expressions = original['definition/expressions.tmdl'].decode()
    model_text = original['definition/model.tmdl'].decode()
    if path in original or 'RelevanceProjection' in expressions or 'DiscoveryRecords' in model_text:
        raise ValueError('Existing discovery reader requires reconciliation')
    binding = expression(relevance_target).replace('expression OutcomeProjection =', 'expression RelevanceProjection =')
    binding = binding.replace('{"journal_sha256", "context", "OutcomeProject", "TranslationEvent", "OutcomeObservation", "EventProject", "ObservationProject", "OutcomeEvidenceDetail"}', '{"history_sha256", "head", "decisions"}')
    lines = ['/// Discovery records, included by default. Counts never imply confirmed relationships.', 'table DiscoveryRecords',
             "\tmeasure 'Visible discovery records' = COUNTROWS(DiscoveryRecords)", '\t\tformatString: #,0']
    for column in COLUMNS:
        lines += ['\tcolumn '+column, '\t\tdataType: string', '\t\tsummarizeBy: none', '\t\tsourceColumn: '+column]
    lines += ['\tpartition DiscoveryRecords = m', '\t\tmode: import', '\t\tsource =']
    lines += ['\t\t\t'+line for line in source(qgip_rows, assertions_target).splitlines()]
    result = copy.deepcopy(model)
    emit(result, path, '\n'.join(lines)+'\n')
    for name, text in [('definition/expressions.tmdl', expressions+'\n'+binding),
                       ('definition/model.tmdl', model_text+'\nref table DiscoveryRecords\n')]:
        part = next(p for p in result['definition']['parts'] if p['path'] == name)
        part['payload'] = base64.b64encode(text.encode()).decode()
    return {'candidate': result, 'recovery': model,
            'changed_paths': [path, 'definition/expressions.tmdl', 'definition/model.tmdl'],
            'qgip_discovery_rows': len(qgip_rows), 'native_acceptance': False,
            'confirmed_tables_changed': False, 'schedule_changes': 0}

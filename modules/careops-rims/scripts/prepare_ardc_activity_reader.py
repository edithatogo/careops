"""Admit an immutable retained activity catalogue into the existing discovery model.

SPDX-License-Identifier: Apache-2.0
"""
import base64
import copy
import json
import re
from urllib.parse import urlsplit
from scripts.deploy_report_definition import parts, fingerprint
from scripts.prepare_outcome_reader import emit
from scripts.prepare_record_discovery import literal

TABLE = 'ARDCActivityObservations'
PATH = 'definition/tables/' + TABLE + '.tmdl'
DISCOVERY = 'definition/tables/DiscoveryRecords.tmdl'
COLUMNS = ('SourceKey', 'SourceID', 'RegistryKey', 'Title', 'Source', 'ActivityTypeRaw',
           'SourceDatestampRaw', 'SourceURL', 'SourcePageSHA256', 'SourceManifestSHA256',
           'Generation', 'SnapshotUntilRaw', 'SourceStatus', 'ReviewStatus')


def require_private_archive_target(target, profile):
    """Match the selected target to an independent private archive binding."""
    if not isinstance(target, dict) or not isinstance(profile, dict):
        raise ValueError('Private archive target and binding required')
    site_text, parent = target.get('site'), target.get('parent')
    if (not isinstance(site_text, str) or not isinstance(parent, str)
            or profile.get('archiveSite') != site_text
            or profile.get('archiveFolder') != parent):
        raise ValueError('Private archive binding differs from target')
    site = urlsplit(site_text)
    try:
        bad_port = site.port is not None
    except ValueError as exc:
        raise ValueError('Invalid archive site port') from exc
    parts = parent.removeprefix('/').split('/')
    if (site.scheme != 'https' or not (site.hostname or '').endswith('.sharepoint.com')
            or site.username or site.password or bad_port or site.query or site.fragment
            or not re.fullmatch(r'/personal/[A-Za-z0-9_-]+', site.path)
            or not parent.startswith('/Documents/')
            or any(not part or part in {'.', '..'} or part != part.strip()
                   or not re.fullmatch(r'[A-Za-z0-9 _.-]+', part) for part in parts)):
        raise ValueError('Safe exact SharePoint archive binding required')


def prepare(model, *, expected_sha256, target, manifest, profile):
    if fingerprint(model) != expected_sha256 or model.get('definition', {}).get('format') != 'TMDL':
        raise ValueError('Exact complete model preimage required')
    old = parts(model)
    if PATH in old or TABLE in old['definition/model.tmdl'].decode():
        raise ValueError('Existing activity reader requires reconciliation')
    require_private_archive_target(target, profile)
    if not re.fullmatch(r'ardc-activity-observations-[a-f0-9]{12}-[a-f0-9]{12}', target['child']):
        raise ValueError('Selected retained native archive target required')
    if (manifest['format'] != 'rims-ardc-activity-observations-v1' or manifest['records'] != 73731
            or len(manifest['files']) != 74 or manifest['native_admission'] is not False):
        raise ValueError('Complete unconfirmed retained activity projection required')
    folders = target['parent'].strip('/').split('/') + [target['child']]
    m = '''let
    Root = SharePoint.Contents(SITE, [ApiVersion=15]),
    Folder = List.Accumulate(FOLDERS,Root,(Current,Segment)=>
        let Matches=Table.SelectRows(Current,each [Name]=Segment)
        in if Table.RowCount(Matches)=1 and Value.Is(Matches{0}[Content],type table)
        then Matches{0}[Content] else error "Missing/duplicate activity archive folder"),
    ReadFile = (Name as text) as binary =>
        let Matches=Table.SelectRows(Folder,each [Name]=Name)
        in if Table.RowCount(Matches)=1 then Binary.Buffer(Matches{0}[Content])
        else error "Missing/duplicate committed activity file",
    ExpectedFiles = Json.Document(FILES),
    Marker = Json.Document(ReadFile("complete.json")),
    ValidMarker = Marker[format]="rims-ardc-activity-observations-commit-v1" and
        Marker[complete]=true and Marker[records]=73731 and Marker[files]=ExpectedFiles and
        Marker[source_key_sha256]=KEYHASH and Marker[confirmed_relationships]=0 and
        Marker[current_provider_snapshot_verified]=false and Marker[native_model_admission]=false,
    Names = List.Transform(ExpectedFiles,each _[name]),
    Actual = Table.SelectRows(Folder,each Text.StartsWith([Name],"ardc-activity-observations-",Comparer.Ordinal)
        and Text.EndsWith([Name],".json",Comparer.Ordinal)),
    ValidFiles = Table.RowCount(Actual)=74 and List.Sort(Actual[Name])=List.Sort(Names),
    ReadRows = (F as record) as list =>
        let Bytes=ReadFile(F[name]),Body=if Binary.Length(Bytes)=F[bytes] then Json.Document(Bytes)
            else error "Activity shard length differs",
            Rows=if Body[format]="rims-ardc-activity-observations-v1" and List.Count(Body[rows])=F[rows]
                then Body[rows] else error "Activity shard shape/count differs",
            Index=List.PositionOf(Names,F[name]),
            Projected=List.Transform(Rows,(R)=>
                if R[SourceKey]="ardc-activity:" & R[SourceID] and R[AffiliationConfirmed]=false and
                    R[BusinessRelationshipConfirmed]=false and R[CurrentProviderSnapshotVerified]=false
                then [SourceKey=R[SourceKey],SourceID=R[SourceID],RegistryKey=R[RegistryKey],Title=R[Title],
                    Source="ARDC",ActivityTypeRaw=R[ActivityTypeRaw],SourceDatestampRaw=R[SourceDatestampRaw],
                    SourceURL=SITE & Text.Combine(List.Transform(Text.Split(R[SourceArchiveFolder] & "/" & R[SourcePage],"/"),each Uri.EscapeDataString(_)),"/"),
                    SourcePageSHA256=R[SourcePageSHA256],SourceManifestSHA256=R[SourceManifestSHA256],
                    Generation=R[Generation],SnapshotUntilRaw=Marker[as_of],SourceStatus="Retained activity metadata",
                    ReviewStatus="Not reviewed",SourceShardIndex=Index,AffiliationConfirmed=false,
                    BusinessRelationshipConfirmed=false,CurrentProviderSnapshotVerified=false]
                else error "Activity observation identity/confirmation differs")
        in Projected,
    Records = if ValidMarker and ValidFiles then List.Combine(List.Transform(ExpectedFiles,ReadRows))
        else error "Uncommitted or different activity generation",
    Catalogue = Table.Buffer(Table.FromRecords(Records)),
    ValidKeys = Table.RowCount(Catalogue)=73731 and List.Count(List.Distinct(Catalogue[SourceKey]))=73731,
    Typed = if ValidKeys then Table.TransformColumnTypes(Catalogue,TYPES,"en-US")
        else error "Activity catalogue membership differs"
in Typed'''
    types = '{' + ','.join('{' + literal(n) + ',type text}' for n in COLUMNS) + ',{"SourceShardIndex",Int64.Type},{"AffiliationConfirmed",type logical},{"BusinessRelationshipConfirmed",type logical},{"CurrentProviderSnapshotVerified",type logical}}'
    for token, value in [('SITE', literal(target['site'])), ('FOLDERS', '{' + ','.join(map(literal, folders)) + '}'),
                         ('FILES', literal(json.dumps(manifest['files'], separators=(',', ':')))),
                         ('KEYHASH', literal(manifest['source_key_sha256'])), ('TYPES', types)]:
        m = m.replace(token, value)
    lines = ['/// Retained ARDC metadata. No confirmed affiliation or business relationships.', 'table ' + TABLE,
             "\tmeasure 'Retained ARDC activity records' = COUNTROWS(" + TABLE + ')', '\t\tformatString: #,0']
    for column in (*COLUMNS, 'SourceShardIndex', 'AffiliationConfirmed', 'BusinessRelationshipConfirmed', 'CurrentProviderSnapshotVerified'):
        kind = 'int64' if column == 'SourceShardIndex' else 'boolean' if column.endswith(('Confirmed', 'Verified')) else 'string'
        lines += ['\tcolumn ' + column, '\t\tdataType: ' + kind, '\t\tsummarizeBy: none', '\t\tsourceColumn: ' + column]
    lines += ['\tpartition ' + TABLE + ' = m', '\t\tmode: import', '\t\tsource =']
    lines += ['\t\t\t\t' + line for line in m.splitlines()]
    discovery = old[DISCOVERY].decode()
    needle = 'Combined = Table.Buffer(Table.Combine({Grants,Activities,Publications,Assertions,QGIP}))'
    if discovery.count(needle) != 1:
        raise ValueError('Qualified buffered discovery source shape required')
    insertion = 'ARDCTyped = Project(ARDCActivityObservations, "ardc-activities", "SourceKey", {"Title","Source","SourceStatus","ReviewStatus","SourceURL","__unknown__"}, "Retained global ARDC activity; affiliation, current availability and project links unconfirmed"),\n\t\t\t\t    '
    discovery = discovery.replace(needle, insertion + needle.replace('Assertions,QGIP}', 'Assertions,QGIP,ARDCTyped}'))
    result = copy.deepcopy(model)
    emit(result, PATH, '\n'.join(lines) + '\n')
    for name, text in [(DISCOVERY, discovery), ('definition/model.tmdl', old['definition/model.tmdl'].decode() + '\nref table ' + TABLE + '\n')]:
        for part in result['definition']['parts']:
            if part['path'] == name: part['payload'] = base64.b64encode(text.encode()).decode()
    changed = [PATH, DISCOVERY, 'definition/model.tmdl']
    if any(parts(result)[p] != raw for p, raw in old.items() if p not in changed):
        raise ValueError('Protected model part changed')
    return {'candidate': result, 'recovery': model, 'changed_paths': changed, 'native_admission': False}

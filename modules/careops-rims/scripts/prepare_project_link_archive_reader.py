"""Bind the existing project-link reader to an exact immutable archive pointer.

SPDX-License-Identifier: Apache-2.0
"""
import base64
import copy
import json
import re
from scripts.deploy_report_definition import parts, fingerprint
from scripts.prepare_ardc_activity_reader import literal, require_private_archive_target

PATH = 'definition/expressions.tmdl'


def prepare(model, *, expected_sha256, target, marker, profile):
    if fingerprint(model) != expected_sha256:
        raise ValueError('Exact complete model preimage required')
    require_private_archive_target(target, profile)
    if not re.fullmatch(r'project-links-[a-f0-9]{24}',target['child']):
        raise ValueError('Selected immutable project-link archive required')
    if marker['source_records'] != 442 or marker['legacy_records'] != 1 or marker['reviewed_bridges'] != 0:
        raise ValueError('Frozen candidate scope required')
    original = parts(model); text = original[PATH].decode()
    pattern = r'(?ms)^expression ProjectLinkProjection =\n.*?(?=^expression |\Z)'
    matches = list(re.finditer(pattern,text))
    if len(matches) != 1:
        raise ValueError('Existing single project-link binding required')
    old = matches[0].group()
    needle = 'Validated = if Record.HasFields(Parsed, Required) then Payload else error "Incomplete project-link projection"'
    if old.count(needle) != 1:
        raise ValueError('Exact legacy binding differs')
    folders = target['parent'].strip('/').split('/') + [target['child']]
    addition = '''IsArchive = Record.FieldOrDefault(Parsed,"format",null)="rims-project-link-archive-pointer-v1",
            Root = if IsArchive then SharePoint.Contents(SITE,[ApiVersion=15]) else null,
            Folder = if IsArchive then List.Accumulate(FOLDERS,Root,(Current,Segment)=>
                let Matches=Table.SelectRows(Current,each [Name]=Segment)
                in if Table.RowCount(Matches)=1 and Value.Is(Matches{0}[Content],type table)
                then Matches{0}[Content] else error "Missing/duplicate project archive folder") else null,
            ReadFile = (Name as text) as binary =>
                let Matches=Table.SelectRows(Folder,each [Name]=Name)
                in if Table.RowCount(Matches)=1 then Binary.Buffer(Matches{0}[Content]) else error "Missing/duplicate project archive file",
            ExpectedFiles = Json.Document(FILES),
            Marker = if IsArchive then Json.Document(ReadFile("complete.json")) else null,
            PointerValid = if IsArchive then Parsed[site]=SITE and Parsed[parent]=PARENT and Parsed[child]=CHILD and
                Parsed[file]="projection.json" and Parsed[files]=ExpectedFiles and
                Marker[format]="rims-project-link-archive-commit-v1" and Marker[complete]=true and
                Marker[files]=ExpectedFiles and Marker[source_records]=442 and Marker[legacy_records]=1 and
                Marker[source_identity_adjudication]=false and Marker[reviewed_bridges]=0 and
                List.Sort(Marker[source_keys])=Json.Document(KEYS) else false,
            ArchiveBytes = if PointerValid then ReadFile("projection.json") else null,
            ExpectedProjection = List.Single(List.Select(ExpectedFiles,each _[name]="projection.json")),
            Archive = if PointerValid and Binary.Length(ArchiveBytes)=ExpectedProjection[bytes]
                then Json.Document(ArchiveBytes) else null,
            ArchiveSource = if PointerValid then List.Select(Archive[records],each _[identity_scope]="dora-source") else {},
            CandidateValid = if PointerValid then List.Count(Archive[records])=443 and List.Count(ArchiveSource)=442 and
                List.AllTrue(List.Transform(ArchiveSource,each _[status]="candidate" and _[output_kind]="dora" and
                    Text.StartsWith(_[project_id],"dora-project:",Comparer.Ordinal))) and
                List.Sort(List.Transform(ArchiveSource,each _[output_id]))=Json.Document(KEYS) and
                List.AllTrue(List.Transform(Record.FieldValues(Archive[bridges]),each List.IsEmpty(_))) and
                Archive[source_identity_adjudication]=false else false,
            Validated = if IsArchive then if CandidateValid and Record.HasFields(Archive,Required)
                then Text.FromBinary(ArchiveBytes,TextEncoding.Utf8) else error "Project archive identity/candidate boundary differs"
                else if Record.HasFields(Parsed,Required) then Payload else error "Incomplete project-link projection"'''
    replacements = {'SITE':literal(target['site']),'PARENT':literal(target['parent']),'CHILD':literal(target['child']),
                    'FOLDERS':'{'+','.join(map(literal,folders))+'}',
                    'FILES':literal(json.dumps(marker['files'],separators=(',',':'))),
                    'KEYS':literal(json.dumps(marker['source_keys'],separators=(',',':')))}
    addition = re.sub(r'\b(SITE|PARENT|CHILD|FOLDERS|FILES|KEYS)\b',lambda m:replacements[m[0]],addition)
    changed = old.replace(needle,addition.replace('\n','\n\t\t\t'))
    result = copy.deepcopy(model)
    for p in result['definition']['parts']:
        if p['path']==PATH:p['payload']=base64.b64encode((text[:matches[0].start()]+changed+text[matches[0].end():]).encode()).decode()
    return {'candidate':result,'recovery':model,'changed_paths':[PATH],'native_admission':False}

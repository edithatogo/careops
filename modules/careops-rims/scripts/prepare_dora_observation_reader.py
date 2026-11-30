"""Repair only the DoRA observation projection with the existing SharePoint route.

SPDX-License-Identifier: Apache-2.0
"""
import copy
import re
import base64
from scripts.deploy_report_definition import fingerprint, parts

PATH = 'definition/tables/DORA Activity Registry.tmdl'


def prepare(model, *, expected_sha256):
    if fingerprint(model) != expected_sha256:
        raise ValueError('Exact model preimage required')
    original = parts(model); text = original[PATH].decode()
    if 'ObservationRowsV1' in text:
        raise ValueError('Observation repair already present')
    site = re.findall(r'SharePoint.Tables\("([^"]+)", \[Implementation = "2.0", ViewMode = "All"\]\)', text)
    ident = re.findall(r'Source\{\[Id = "([a-f0-9-]{36})"\]\}\[Items\]', text)
    if len(site) != 1 or len(ident) != 1 or 'DORAObservedUTC requires an explicit UTC source timestamp' not in text:
        raise ValueError('Qualified existing DoRA source shape required')
    start = text.index('\n\t\tsource =', text.index("partition 'DORA Activity Registry' = m"))
    end = text.index('\n\tannotation PBI_ResultType', start)
    m = f'''let
    Source = SharePoint.Tables("{site[0]}", [Implementation="2.0", ViewMode="All"]),
    Base = Source{{[Id="{ident[0]}"]}}[Items],
    ObservationRowsV1 = Table.SelectColumns(
        SharePoint.Tables("{site[0]}", [ApiVersion=15]){{[Id="{ident[0]}"]}}[Items],
        {{"DORAActivityKey","DORAObservedUTC"}}),
    ObservationRows = Table.Buffer(ObservationRowsV1),
    BaseKeys = Table.Column(Base,"DORAActivityKey"),
    ObservationKeys = Table.Column(ObservationRows,"DORAActivityKey"),
    ValidKeys = List.Count(BaseKeys)=List.Count(List.Distinct(BaseKeys)) and
        List.Count(ObservationKeys)=List.Count(List.Distinct(ObservationKeys)) and
        List.AllTrue(List.Transform(BaseKeys,each Value.Is(_,type text) and _<>"")) and
        List.Sort(BaseKeys)=List.Sort(ObservationKeys),
    ToUTC = (V as any) as datetime =>
        if Value.Is(V,type datetimezone) then DateTimeZone.RemoveZone(DateTimeZone.ToUtc(V))
        else if Value.Is(V,type text) and
            (Text.EndsWith(Text.Trim(V),"Z") or Text.EndsWith(Text.Trim(V),"+00:00"))
        then DateTimeZone.RemoveZone(DateTimeZone.ToUtc(DateTimeZone.FromText(Text.Trim(V),[Culture="en-US"])))
        else error "Missing or unqualified explicit UTC activity observation",
    TypedObservations = if ValidKeys then Table.TransformColumns(ObservationRows,
        {{{{"DORAObservedUTC",ToUTC,type datetime}}}}) else error "DoRA observation identity sets differ",
    Joined = Table.NestedJoin(Table.RemoveColumns(Base,{{"DORAObservedUTC"}}),
        {{"DORAActivityKey"}},TypedObservations,{{"DORAActivityKey"}},"__Observation",JoinKind.LeftOuter),
    Expanded = Table.ExpandTableColumn(Joined,"__Observation",{{"DORAObservedUTC"}},{{"DORAObservedUTC"}})
in
    Expanded'''
    replacement = '\n\t\tsource =\n' + '\n'.join('\t\t\t\t' + line for line in m.splitlines()) + '\n'
    result = copy.deepcopy(model)
    for part in result['definition']['parts']:
        if part['path'] == PATH:
            part['payload'] = base64.b64encode((text[:start] + replacement + text[end:]).encode()).decode()
    if any(parts(result)[p] != raw for p, raw in original.items() if p != PATH):
        raise ValueError('Unrelated model part changed')
    return {'candidate': result, 'recovery': model, 'changed_paths': [PATH], 'native_ready': False}

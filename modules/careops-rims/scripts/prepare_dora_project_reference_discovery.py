"""Expose explicit DoRA source project references without confirming business links.

SPDX-License-Identifier: Apache-2.0
"""
import base64
import copy
from scripts.deploy_report_definition import parts, fingerprint

PATH = 'definition/tables/DiscoveryRecords.tmdl'


def prepare(model, *, expected_sha256):
    if fingerprint(model) != expected_sha256:
        raise ValueError('Exact model preimage required')
    old = parts(model); text = old[PATH].decode()
    if 'DoRAProjectReferences =' in text:
        raise ValueError('Source project references already present')
    needle = 'Combined = Table.Buffer(Table.Combine({Grants,Activities,Publications,Assertions,QGIP,ARDCTyped}))'
    if text.count(needle) != 1:
        raise ValueError('Accepted buffered ARDC discovery generation required')
    source = '''DoRAProjectReferences = Table.FromRecords(List.Transform(Table.ToRecords(#"DORA Activity Registry"),(R)=>
                    let P=TextValue(R,"Project ID"),Resource=TextValue(R,"DORAResourceID"),Activity=TextValue(R,"DORAActivityKey")
                    in if P<>null and P<>"" and Resource<>null and Resource<>"" and Activity<>null and Activity<>""
                    then [RecordScope="dora-project-links",RecordKey=Activity,
                        Title="DoRA source project " & P & " — activity " & TextValue(R,"DORARecordID"),
                        Source="DoRA source project references",SourceStatus="Explicit source reference",ReviewStatus="Candidate",
                        SourceURL=TextValue(R,"DORASourceURL"),ObservedUTC=TextValue(R,"DORAObservedUTC"),
                        Verification="Source-scoped project dora-project:" & Resource & ":" & P &
                            "; raw ethics reference: " & TextValue(R,"HREC (Ethics) Reference Number") &
                            "; no canonical project match, ethics adjudication or confirmed business relationship inferred"]
                    else error "Missing literal source project/activity identity")),
                '''
    text = text.replace(needle, source + needle.replace('QGIP,ARDCTyped}', 'QGIP,ARDCTyped,DoRAProjectReferences}'))
    result = copy.deepcopy(model)
    for part in result['definition']['parts']:
        if part['path'] == PATH:
            part['payload'] = base64.b64encode(text.encode()).decode()
    if any(parts(result)[p] != raw for p, raw in old.items() if p != PATH):
        raise ValueError('Protected canonical model part changed')
    return {'candidate': result, 'recovery': model, 'changed_paths': [PATH], 'native_admission': False}

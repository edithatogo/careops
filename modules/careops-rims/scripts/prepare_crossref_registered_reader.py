"""Add registered Crossref observations without changing publication membership.

No network or native writes. SPDX-License-Identifier: Apache-2.0
"""
import base64
import copy

from scripts.deploy_report_definition import fingerprint, parts

PATH = 'definition/tables/Publication.tmdl'
CROSSREF_COVERAGE_EXPRESSION = (
    "CALCULATE([Publications], "
    "KEEPFILTERS(NOT ISBLANK(Publication[RegisterCrossrefCitationCount])), "
    "KEEPFILTERS(Publication[RegisterCrossrefCitationCount] >= 0))"
)


def prepare(model, *, expected_sha256):
    if fingerprint(model) != expected_sha256:
        raise ValueError('Exact model preimage required')
    before = parts(model)
    text = before[PATH].decode()
    if 'RegisterCrossrefCitationCount' in text:
        raise ValueError('Crossref reader already present; reconcile')
    replacements = {
        '{"NativeModified", {"Modified"}}':
            '{"RegisteredCrossrefDOI", {"DOI", "field_11"}},\n'
            '\t\t\t\t                {"RegisteredCrossrefCitationCount", {"CitationCount_Crossref"}},\n'
            '\t\t\t\t                {"NativeModified", {"Modified"}}',
        '{"NativeItemID", "NativeModified"})':
            '{"NativeItemID", "NativeModified", "RegisteredCrossrefCitationCount"})',
        'Typed = Table.TransformColumns(Renamed, List.Transform(TextNames, each {_, AsText, type nullable text})),':
            'CrossrefCount = (V as any) as nullable number => if V=null then null else '
            'if not Value.Is(V,type number) then error "Crossref count must be numeric" else '
            'if V>=0 and V<=9007199254740991 and Number.RoundDown(V)=V then Int64.From(V) '
            'else error "Crossref count must be a nonnegative safe integer",\n'
            '\t\t\t\t            Typed = Table.TransformColumns(Renamed, '
            'List.Transform(TextNames, each {_, AsText, type nullable text}) & '
            '{{"RegisteredCrossrefCitationCount",CrossrefCount,Int64.Type}}),',
        '"RegisteredClinicalTrialID", "NativeModifiedRawJSON"':
            '"RegisteredClinicalTrialID", "RegisteredCrossrefDOI", '
            '"RegisteredCrossrefCitationCount", "NativeModifiedRawJSON"',
        '"RegisterRegisteredClinicalTrialID", "RegisterNativeModifiedRawJSON"':
            '"RegisterRegisteredClinicalTrialID", "RegisterCrossrefDOI", '
            '"RegisterCrossrefCitationCount", "RegisterNativeModifiedRawJSON"',
    }
    for old, new in replacements.items():
        if text.count(old) != 1:
            raise ValueError('Registered projection drift: '+old)
        text = text.replace(old, new, 1)
    marker = '\tpartition Publication = m'
    if text.count(marker) != 1:
        raise ValueError('Publication partition drift')
    columns = (
        '\tcolumn RegisterCrossrefDOI\n\t\tdataType: string\n'
        '\t\tsummarizeBy: none\n\t\tsourceColumn: RegisterCrossrefDOI\n\n'
        '\tcolumn RegisterCrossrefCitationCount\n\t\tdataType: int64\n'
        '\t\tformatString: #,0\n\t\tsummarizeBy: none\n'
        '\t\tsourceColumn: RegisterCrossrefCitationCount\n\n'
    )
    text = text.replace(marker, columns+marker, 1)
    measure = (f"\tmeasure 'Crossref count coverage' = {CROSSREF_COVERAGE_EXPRESSION}\n"
               '\t\tformatString: #,0\n\n')
    first = text.index('\tcolumn ')
    text = text[:first]+measure+text[first:]
    candidate = copy.deepcopy(model)
    for part in candidate['definition']['parts']:
        if part['path'] == PATH:
            part['payload'] = base64.b64encode(text.encode()).decode()
    return {'candidate': candidate, 'recovery': model, 'changed_paths': [PATH],
            'native_ready': False, 'canonical_membership_changed': False,
            'provider_count_aggregation': 'none',
            'timestamp_policy': 'No provider observation date inferred from shared register timestamps'}

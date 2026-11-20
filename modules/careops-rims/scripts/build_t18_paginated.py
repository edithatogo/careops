"""Build the T18 A4 report as a portable template or bind it to the dashboard's model.

For a bound copy, supply the dashboard's Power BI report JSON and the source
model's revision. Keep that copy with the private deployment files.
SPDX-License-Identifier: Apache-2.0
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
from uuid import UUID
import xml.etree.ElementTree as ET

NS = 'http://schemas.microsoft.com/sqlserver/reporting/2016/01/reportdefinition'
RD = 'http://schemas.microsoft.com/SQLServer/reporting/reportdesigner'
ET.register_namespace('', NS)
ET.register_namespace('rd', RD)


def node(parent, name, text=None, **attrs):
    child = ET.SubElement(parent, '{' + NS + '}' + name, attrs)
    if text is not None:
        child.text = text
    return child


def dax_string(value):
    return '"' + value.replace('"', '""') + '"'


def publication_coverage():
    def number(expression):
        return f'FORMAT(COALESCE({expression}, 0), "#,0")'

    def provider_counts(measure):
        return ' & " / " & '.join(
            number(f'CALCULATE([{measure}], PublicationSourceEvidence[Source] = {dax_string(provider)})')
            for provider in ('Europe PMC', 'OpenAlex', 'Semantic Scholar')
        )

    lines = [
        '"Distinct works: " & ' + number('[Publications]')
        + ' & " | PubMed: " & ' + number('[PubMed Publications]')
        + ' & " | DoRA: " & ' + number('[DORA Publications]')
        + ' & " | In both: " & ' + number('[Cross-source Matches]'),
        '"Europe PMC / OpenAlex / Semantic Scholar matched: " & ' + provider_counts('T18 Source matched pairs'),
        '"Outside those source snapshots: " & ' + provider_counts('T18 Source outside snapshot pairs'),
        '"Dated OpenAlex OA: " & ' + number('[K02 OA assessed publications]')
        + ' & " | Crossref counts: " & ' + number('[T18 Crossref observed works]')
        + ' & " | OpenCitations counts: " & ' + number('[T18 OpenCitations observed works]'),
    ]
    return ' & UNICHAR(10) & '.join(lines)


def query(contract):
    rows = []
    for index, m in enumerate(contract['metrics']):
        domain = m['id'][0]
        group = ('Knowledge and reach' if domain == 'K' else
                 'Capacity and partnerships' if domain in 'CP' else
                 'Translation and community benefit' if domain in 'THESQ' else
                 'Stewardship and reliability')
        value = 'BLANK()'
        evidence = m['unavailable_reason']
        period = dax_string('Source snapshot at the accepted model revision; no monthly change inferred')
        if m.get('readiness') == 'existing-measure':
            measure = "'" + m['source_table'].replace("'", "''") + "'[" + m['measure'].replace(']', ']]') + ']'
            if m['source_table'] == 'Publication':
                value = 'CALCULATE(' + measure + ', REMOVEFILTERS(\'Date\'), PeriodDates, KEEPFILTERS(Publication[PublicationDatePrecision] IN {"day", "month"}))'
                if m['id'] == 'K01':
                    value = 'CALCULATE([Selected Month Publications], REMOVEFILTERS(\'Date\'), PeriodDates, TREATAS({@ReportMonth}, \'Date\'[YearMonth]))'
                    period = '@ReportMonth'
                elif m['id'].startswith('K02.'):
                    value = measure
                    period = dax_string('Whole retained publication register; all publication dates')
                evidence = 'Retained publication cohort; ' + m['eligibility']
            elif m['id'] == 'C01.study':
                value = measure
                evidence = 'Source snapshot count; not a monthly active-project or leadership measure. ' + m['eligibility']
            elif m['id'] == 'P01.links':
                value = measure
                evidence = 'Current reviewed-link snapshot; not a monthly partnership rate. ' + m['eligibility']
        fields = {'Order': str(index), 'GroupName': dax_string(group), 'MetricID': dax_string(m['id']),
                  'Label': dax_string(m['label']), 'Value': value, 'Unit': dax_string(m['unit']),
                  'Evidence': dax_string(evidence), 'Period': period,
                  'Numerator': 'BLANK()', 'Denominator': 'BLANK()', 'UnknownCount': 'BLANK()',
                  'PublicationCoverage': publication_coverage() if m['id'] == 'K01' else 'BLANK()'}
        if m['id'].startswith('K02.'):
            for field, measure_name in {
                'Numerator': 'K02 Known open publications' if m['id'] == 'K02.rate' else 'K02 OA assessed publications',
                'Denominator': 'K02 OA assessed publications' if m['id'] == 'K02.rate' else 'Publications',
                'UnknownCount': 'K02 Unknown OA publications',
            }.items():
                fields[field] = '[' + measure_name + ']'
        rows.append('ROW(' + ', '.join(dax_string(k) + ', ' + v for k, v in fields.items()) + ')')
    return '''DEFINE
VAR PeriodStart = DATE(VALUE(LEFT(@ReportMonth, 4)), VALUE(RIGHT(@ReportMonth, 2)), 1)
VAR PeriodEnd = EDATE(PeriodStart, 1)
VAR GuardedStart = IF(FORMAT(PeriodStart, "yyyy-MM") = @ReportMonth
    && PeriodEnd <= MAX(ReportingWindow[ReportMonthEndExclusive]), PeriodStart,
    ERROR("Select a complete yyyy-MM publication month within the accepted reporting window"))
VAR PeriodDates = DATESBETWEEN('Date'[Date], GuardedStart, PeriodEnd - 1)
EVALUATE UNION(
''' + ',\n'.join(rows) + ')\nORDER BY [Order]'


def command_expression(contract):
    # PBIDATASET does not bind this scalar DAX parameter through QueryParameters.
    # Insert only a validated yyyy-MM string literal; arbitrary query text cannot
    # enter the command. The semantic complete-month guard remains authoritative.
    command = ' '.join(query(contract).splitlines()).replace('"', '""')
    return '=Replace("' + command + '", "@ReportMonth", Code.MonthLiteral(Parameters!ReportMonth.Value))'


def textbox(items, name, text, top, *, height='0.7cm', size='10pt', bold=False):
    box = node(items, 'Textbox', Name=name)
    node(box, 'CanGrow', 'true')
    paragraphs = node(box, 'Paragraphs')
    para = node(paragraphs, 'Paragraph')
    runs = node(para, 'TextRuns')
    run = node(runs, 'TextRun')
    node(run, 'Value', text)
    style = node(run, 'Style')
    node(style, 'FontFamily', 'Segoe UI')
    node(style, 'FontSize', size)
    if bold:
        node(style, 'FontWeight', 'Bold')
    node(box, 'Top', top)
    node(box, 'Left', '0cm')
    node(box, 'Height', height)
    node(box, 'Width', '18cm')
    style = node(box, 'Style')
    for side in ['Left', 'Right', 'Top', 'Bottom']:
        node(style, 'Padding' + side, '2pt')
    return box


def build(contract, *, source_report=None, model_revision=None):
    if (source_report is None) != (model_revision is None):
        raise ValueError('Supply the source report and model revision together')
    model_id = '__ACCEPTED_MODEL_ID__'
    revision_value = '__UNACCEPTED_MODEL_REVISION__'
    if source_report is not None:
        if source_report.get('reportType') != 'PowerBIReport':
            raise ValueError('Use the interactive dashboard report as the source')
        model_id = str(UUID(source_report['datasetId']))
        if not re.fullmatch(r'[0-9a-fA-F]{64}', model_revision):
            raise ValueError('Expected the SHA-256 revision of the source model')
        revision_value = model_revision.lower()
    report = ET.Element('{' + NS + '}Report')
    node(report, 'Description', 'T18 A4 research outcomes: complete-month publication output and source-qualified snapshot evidence; unavailable domains retain evidence reasons.')
    sources = node(report, 'DataSources')
    source = node(sources, 'DataSource', Name='AcceptedRIMSModel')
    connection = node(source, 'ConnectionProperties')
    node(connection, 'DataProvider', 'PBIDATASET')
    node(connection, 'ConnectString', f'Data Source=pbiazure://api.powerbi.com/;Identity Provider="https://login.microsoftonline.com/common, https://analysis.windows.net/powerbi/api, f0b72488-7082-488a-a7e8-eada97bd842d";Initial Catalog=sobe_wowvirtualserver-{model_id};Integrated Security=ClaimsToken')
    ET.SubElement(source, '{' + RD + '}SecurityType').text = 'None'
    datasets = node(report, 'DataSets')
    data = node(datasets, 'DataSet', Name='Indicators')
    q = node(data, 'Query')
    node(q, 'DataSourceName', 'AcceptedRIMSModel')
    node(q, 'CommandText', command_expression(contract))
    fields = node(data, 'Fields')
    for name in ['Order', 'GroupName', 'MetricID', 'Label', 'Value', 'Unit', 'Evidence', 'Period', 'Numerator', 'Denominator', 'UnknownCount', 'PublicationCoverage']:
        node(node(fields, 'Field', Name=name), 'DataField', '[' + name + ']')
    parameters = node(report, 'ReportParameters')
    month = node(parameters, 'ReportParameter', Name='ReportMonth')
    node(month, 'DataType', 'String')
    default = node(node(month, 'DefaultValue'), 'Values')
    node(default, 'Value', '=Format(DateAdd("m", -1, DateSerial(Year(DateAdd("h", 10, DateTime.UtcNow)), Month(DateAdd("h", 10, DateTime.UtcNow)), 1)), "yyyy-MM")')
    node(month, 'Prompt', 'Complete publication month (yyyy-MM); other domains retain their source snapshot period')
    revision = node(parameters, 'ReportParameter', Name='AcceptedModelRevision')
    node(revision, 'DataType', 'String')
    node(node(node(revision, 'DefaultValue'), 'Values'), 'Value', revision_value)
    node(revision, 'Hidden', 'true')
    node(report, 'Code', '''Public Function MonthLiteral(ByVal value As String) As String
    If Not System.Text.RegularExpressions.Regex.IsMatch(value, "\\A[0-9]{4}-(0[1-9]|1[0-2])\\z") Then
        Throw New System.ArgumentException("Select a complete publication month in yyyy-MM format")
    End If
    Return Chr(34) & value & Chr(34)
End Function''')
    sections = node(report, 'ReportSections')
    section = node(sections, 'ReportSection')
    body = node(section, 'Body')
    allitems = node(body, 'ReportItems')
    summary = node(allitems, 'Rectangle', Name='SummaryPage')
    items = node(summary, 'ReportItems')
    textbox(items, 'Title', 'CHHHS research outcomes and evidence', '0cm', size='20pt', height='1cm', bold=True)
    textbox(items, 'Period', '= "Publication month: " & Parameters!ReportMonth.Value', '1.1cm')
    textbox(items, 'Limits', 'Retained evidence, not a complete institutional census. Unavailable is not zero impact. Snapshot counts and monthly publication cohorts are identified separately. No targets or owners are inferred.', '1.9cm', height='1.5cm')
    textbox(items, 'PublicationSummary', '= "Publication outputs: " & Format(Lookup("K01", Fields!MetricID.Value, Fields!Value.Value, "Indicators"), "#,0")', '3.8cm', size='16pt', height='1cm', bold=True)
    textbox(items, 'OASummary', '= "Whole retained register - OA among assessed: " & IIF(IsNothing(Lookup("K02.rate", Fields!MetricID.Value, Fields!Value.Value, "Indicators")), "Unavailable", Format(Lookup("K02.rate", Fields!MetricID.Value, Fields!Value.Value, "Indicators"), "0.0%")) & " | Assessment coverage: " & IIF(IsNothing(Lookup("K02.coverage", Fields!MetricID.Value, Fields!Value.Value, "Indicators")), "Unavailable", Format(Lookup("K02.coverage", Fields!MetricID.Value, Fields!Value.Value, "Indicators"), "0.0%"))', '5cm', height='1.2cm')
    textbox(items, 'KnowledgeSummary', 'KNOWLEDGE AND REACH\nPublication output deduplicates PubMed and DoRA for the selected complete month. Open access uses dated OpenAlex observations across the retained register. The appendix gives the counts behind both OA metrics. Citation observations retain their source.', '6.5cm', height='2.1cm')
    textbox(items, 'CapacitySummary', '= "CAPACITY AND PARTNERSHIPS" & vbCrLf & "Source-qualified study snapshot records: " & Format(Lookup("C01.study", Fields!MetricID.Value, Fields!Value.Value, "Indicators"), "#,0") & ". Study records are not active or led projects. Workforce time and partnership rates require qualified identities, roles, dates and eligible denominators."', '9cm', height='2.1cm')
    textbox(items, 'TranslationSummary', 'TRANSLATION AND COMMUNITY BENEFIT\nNo real governed adoption, aggregate health, economic or community-benefit result is inferred from publication activity or technical intake fixtures. Unavailable domains retain their specific evidence dependencies.', '11.5cm', height='2.1cm')
    textbox(items, 'StewardshipSummary', 'STEWARDSHIP AND RELIABILITY\nOpportunities, confirmed closings, held deadlines and historical coverage are separate. Award amounts need currency/cohort meaning. Source observation, acquisition, model processing and scheduled delivery are separate events.', '14cm', height='2.1cm')
    textbox(items, 'ModelRevision', '= "Model revision: " & Parameters!AcceptedModelRevision.Value', '17cm', height='1.2cm', size='9pt')
    textbox(items, 'PublicationCoverageHeading', 'PUBLICATION SOURCE COVERAGE | WHOLE REGISTER', '18.3cm', bold=True)
    textbox(items, 'PublicationCoverage', '=Lookup("K01", Fields!MetricID.Value, Fields!PublicationCoverage.Value, "Indicators")',
            '19cm', height='2.8cm', size='9pt')
    textbox(items, 'AppendixNotice', 'The appendix gives each indicator’s cohort, coverage and evidence.', '22cm')
    node(node(summary, 'PageBreak'), 'BreakLocation', 'End')
    node(summary, 'KeepTogether', 'true')
    node(summary, 'Top', '0cm')
    node(summary, 'Left', '0cm')
    node(summary, 'Height', '24cm')
    node(summary, 'Width', '18cm')
    # A detail list gives every vertical a growing evidence block and a stable
    # per-row pagination boundary. No image or local calculation substitutes for DAX.
    tablix = node(allitems, 'Tablix', Name='IndicatorEvidence')
    tb = node(tablix, 'TablixBody')
    cols = node(tb, 'TablixColumns')
    node(node(cols, 'TablixColumn'), 'Width', '18cm')
    rows = node(tb, 'TablixRows')
    row = node(rows, 'TablixRow')
    node(row, 'Height', '4cm')
    cells = node(row, 'TablixCells')
    content = node(node(cells, 'TablixCell'), 'CellContents')
    rect = node(content, 'Rectangle', Name='EvidenceBlock')
    ri = node(rect, 'ReportItems')
    textbox(ri, 'GroupLabel', '=Fields!GroupName.Value & " | " & Fields!MetricID.Value', '0cm', bold=True)
    textbox(ri, 'MetricLabel', '=Fields!Label.Value', '0.7cm', bold=True)
    textbox(ri, 'MetricValue', '=IIF(IsNothing(Fields!Value.Value), "Unavailable", Format(Fields!Value.Value, IIF(Fields!Unit.Value = "ratio", "0.0%", "#,0"))) & " | " & Fields!Unit.Value', '1.4cm')
    textbox(ri, 'MetricContext', '=IIF(IsNothing(Fields!Denominator.Value), "Source/snapshot eligibility is stated below", "Numerator: " & Fields!Numerator.Value & " | Eligible denominator: " & Fields!Denominator.Value & " | Unknown OA works: " & Fields!UnknownCount.Value) & " | Cohort/period: " & Fields!Period.Value', '2.1cm', size='9pt')
    textbox(ri, 'EvidenceReason', '=Fields!Evidence.Value', '2.8cm', height='1.2cm', size='9pt')
    node(rect, 'KeepTogether', 'true')
    hierarchy = node(tablix, 'TablixColumnHierarchy')
    node(node(hierarchy, 'TablixMembers'), 'TablixMember')
    hierarchy = node(tablix, 'TablixRowHierarchy')
    member = node(node(hierarchy, 'TablixMembers'), 'TablixMember')
    node(member, 'Group', Name='Details')
    node(member, 'KeepTogether', 'true')
    node(tablix, 'DataSetName', 'Indicators')
    node(tablix, 'Top', '24cm')
    node(tablix, 'Left', '0cm')
    node(tablix, 'Height', '4cm')
    node(tablix, 'Width', '18cm')
    node(tablix, 'NoRowsMessage', 'No source-qualified indicators for this selection; no zero-impact inference.')
    node(body, 'Height', '28cm')
    node(section, 'Width', '18cm')
    page = node(section, 'Page')
    header = node(page, 'PageHeader')
    node(header, 'Height', '1.2cm')
    node(header, 'PrintOnFirstPage', 'true')
    node(header, 'PrintOnLastPage', 'true')
    textbox(node(header, 'ReportItems'), 'RepeatingTitle',
            '= "CHHHS research outcomes | " & Parameters!ReportMonth.Value',
            '0cm', bold=True)
    footer = node(page, 'PageFooter')
    node(footer, 'Height', '0.8cm')
    node(footer, 'PrintOnFirstPage', 'true')
    node(footer, 'PrintOnLastPage', 'true')
    textbox(node(footer, 'ReportItems'), 'PageNumber', '= "T18-outcomes-20261103.1 | " & Parameters!ReportMonth.Value & " | Page " & Globals!PageNumber & " of " & Globals!TotalPages', '0cm', size='8pt')
    for name, value in [('PageHeight', '29.7cm'), ('PageWidth', '21cm'), ('LeftMargin', '1.5cm'), ('RightMargin', '1.5cm'), ('TopMargin', '1.5cm'), ('BottomMargin', '1.5cm')]:
        node(page, name, value)
    node(report, 'Language', 'en-AU')
    node(report, 'ConsumeContainerWhitespace', 'true')
    ET.indent(report)
    return ET.tostring(report, encoding='utf-8', xml_declaration=True)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--contract', type=Path, default=Path('contracts/t18-outcome-indicators.json'))
    p.add_argument('--output', type=Path, required=True)
    p.add_argument('--source-report', type=Path, help='Private Power BI Get Report JSON for the dashboard')
    p.add_argument('--model-revision', help='Source model revision (SHA-256)')
    a = p.parse_args()
    try:
        source = json.loads(a.source_report.read_bytes()) if a.source_report else None
        report = build(json.loads(a.contract.read_bytes()), source_report=source, model_revision=a.model_revision)
    except (ValueError, KeyError, TypeError, AttributeError) as exc:
        p.error(str(exc))
    with a.output.open('xb') as f:
        f.write(report)


if __name__ == '__main__':
    main()

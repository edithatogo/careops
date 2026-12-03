"""Extend the existing publication model and reader from their retained sources.

SPDX-License-Identifier: Apache-2.0
"""

import json
import re

from scripts.build_t18_paginated import ET, NS, dax_string, publication_coverage
from scripts.dashboard_reader_source import direct, visual
from scripts.deploy_report_definition import fingerprint, parts
from scripts.prepare_t18_indicator_model import TABLE
from scripts.prepare_t18_source_quality import (
    CITATIONS_PAGE,
    COVERAGE_MEASURES,
    OUTSIDE_SNAPSHOT_WORK_FILTER,
    PAGE,
    replace_parts,
)
from scripts.xml_security import fromstring as secure_xml_fromstring

MODEL_PART = f"definition/tables/{TABLE}.tmdl"
PAIRS = (
    ("OpenAlex", "Europe PMC"),
    ("OpenAlex", "Semantic Scholar"),
    ("Europe PMC", "Semantic Scholar"),
)
CITATION_FIELDS = {
    "OpenAlex": "cited_by_count",
    "Europe PMC": "citedByCount",
    "Semantic Scholar": "citationCount",
}
STATISTICS = {
    "Day": ("IF(NOT ISBLANK(SelectedDay), FORMAT(SelectedDay, \"yyyy-MM-dd\"))", None),
    "Paired works": ("IF(COUNTROWS(VisibleWorks) > 0, COALESCE(COUNTROWS(Cohort), 0))", "#,0"),
    "Coverage": ("DIVIDE(COALESCE(COUNTROWS(Cohort), 0), COUNTROWS(VisibleWorks))", "0.0%"),
    "Left median": ("MEDIANX(Cohort, [LeftCount])", "#,0.0"),
    "Right median": ("MEDIANX(Cohort, [RightCount])", "#,0.0"),
    "Median difference": ("MEDIANX(Cohort, [LeftCount] - [RightCount])", "#,0.0"),
    "Median absolute difference": ("MEDIANX(Cohort, ABS([LeftCount] - [RightCount]))", "#,0.0"),
}
DATACITE_KIND = "datacite_research_output_reference"
DATACITE_COUNT = "DataCite selected publication references"
DATACITE_OUTSIDE = "DataCite targets outside retained publications"
COMPARISON_DAY = (
    "VAR CountsByDay = GROUPBY(PairsByDay, [ComparisonDay], \"PairedWorks\", COUNTX(CURRENTGROUP(), 1))",
    "VAR SelectedDay = MAXX(TOPN(1, CountsByDay, [PairedWorks], DESC, [ComparisonDay], DESC), [ComparisonDay])",
    "VAR Cohort = FILTER(PairsByDay, [ComparisonDay] = SelectedDay)",
)
COMPARISON_NOTE = (
    "Each pair uses the shared UTC day with the most matched works. Ties go to the latest day. "
    "Coverage is the share of selected works with both counts. Differences are left minus right. "
    "Crossref and OpenCitations appear above with their own coverage."
)
APPENDIX_PERIOD = "Most complete shared UTC day"

VISIBLE_WORKS = """VAR FacilityFiltered = ISFILTERED(Facility) || ISFILTERED(PublicationFacility)
VAR FacilityKeys = VALUES(PublicationFacility[CanonicalKey])
VAR VisibleWorks =
    FILTER(VALUES(Publication[CanonicalKey]),
        NOT ISBLANK(Publication[CanonicalKey])
        && (NOT FacilityFiltered || Publication[CanonicalKey] IN FacilityKeys))"""


def comparison_name(left, right, statistic):
    return f"K03 {left} vs {right} {statistic}"


def _observations(index, provider, field):
    return f"""VAR SourceKeys{index} =
    CALCULATETABLE(VALUES(PublicationSourceEvidence[CanonicalKey]),
        REMOVEFILTERS(PublicationSourceEvidence),
        PublicationSourceEvidence[Source] = "{provider}",
        PublicationSourceEvidence[Disposition] = "matched",
        TREATAS(VisibleWorks, PublicationSourceEvidence[CanonicalKey]))
VAR Fields{index} =
    CALCULATETABLE(PublicationSourceFields,
        REMOVEFILTERS(PublicationSourceFields),
        PublicationSourceFields[Source] = "{provider}",
        PublicationSourceFields[FieldPath] = "{field}",
        PublicationSourceFields[ValueType] = "scalar",
        TREATAS(SourceKeys{index}, PublicationSourceFields[CanonicalKey]))
VAR Parsed{index} =
    SELECTCOLUMNS(Fields{index},
        "WorkKey", PublicationSourceFields[CanonicalKey] & "",
        "ComparisonDay",
            VAR Stamp = PublicationSourceFields[ObservedUTC]
            VAR DayText = LEFT(Stamp, 10)
            VAR DayValue = IFERROR(
                DATE(VALUE(LEFT(Stamp, 4)), VALUE(MID(Stamp, 6, 2)), VALUE(MID(Stamp, 9, 2))), BLANK())
            RETURN IF(NOT ISBLANK(DayValue) && MID(Stamp, 11, 1) = "T"
                && FORMAT(DayValue, "yyyy-MM-dd", "en-US") = DayText
                && (RIGHT(Stamp, 1) = "Z" || RIGHT(Stamp, 6) = "+00:00"), DayValue),
        "CountValue",
            VAR Raw = PublicationSourceFields[ValueJSON]
            VAR ParsedCount = IFERROR(VALUE(Raw), BLANK())
            RETURN IF(NOT ISBLANK(ParsedCount) && ParsedCount >= 0
                && FORMAT(ParsedCount, "0", "en-US") = Raw, ParsedCount))
VAR Summary{index} =
    GROUPBY(FILTER(Parsed{index}, NOT ISBLANK([ComparisonDay])),
        [WorkKey], [ComparisonDay], "LowCount", MINX(CURRENTGROUP(), [CountValue]),
        "HighCount", MAXX(CURRENTGROUP(), [CountValue]),
        "InvalidCounts", SUMX(CURRENTGROUP(), IF(ISBLANK([CountValue]), 1, 0)))
VAR Clean{index} =
    SELECTCOLUMNS(FILTER(Summary{index}, [InvalidCounts] = 0 && [LowCount] = [HighCount]),
        "WorkKey", [WorkKey], "ComparisonDay", [ComparisonDay], "{index}Count", [LowCount])"""


def _comparison(left, right):
    return "\n".join((
        VISIBLE_WORKS,
        _observations("Left", left, CITATION_FIELDS[left]),
        _observations("Right", right, CITATION_FIELDS[right]),
        "VAR PairsByDay = NATURALINNERJOIN(CleanLeft, CleanRight)",
        *COMPARISON_DAY,
    ))


def _datacite():
    kind = f'PortfolioConnection[RelationshipKind] = "{DATACITE_KIND}"'
    candidates = f'''{kind}, PortfolioConnection[State] = "candidate",
        PortfolioConnection[FromType] IN {{"dataset", "software"}}'''
    return {
        DATACITE_COUNT: (
            VISIBLE_WORKS + f'''
VAR Candidates = CALCULATE(COUNTROWS(PortfolioConnection),
        KEEPFILTERS({kind}),
        KEEPFILTERS(PortfolioConnection[State] = "candidate"),
        KEEPFILTERS(PortfolioConnection[FromType] IN {{"dataset", "software"}}),
        KEEPFILTERS(TREATAS(VisibleWorks, PortfolioConnection[ToKey])))
RETURN IF(COUNTROWS(VisibleWorks) > 0, COALESCE(Candidates, 0))''', "#,0"),
        DATACITE_OUTSIDE: (
            f'''VAR CandidateTargets = CALCULATETABLE(VALUES(PortfolioConnection[ToKey]),
        REMOVEFILTERS(PortfolioConnection), {candidates})
VAR RegisterKeys = CALCULATETABLE(VALUES(Publication[CanonicalKey]), REMOVEFILTERS(Publication))
RETURN COALESCE(COUNTROWS(EXCEPT(CandidateTargets, RegisterKeys)), 0)''', "#,0"),
    }


def measures():
    result = _datacite()
    for left, right in PAIRS:
        cohort = _comparison(left, right)
        for statistic, (expression, number_format) in STATISTICS.items():
            result[comparison_name(left, right, statistic)] = (
                cohort + "\nRETURN " + expression, number_format)
    return result


def _require_model(files):
    columns = {
        "Publication": ("CanonicalKey",),
        "PublicationFacility": ("CanonicalKey",),
        "Facility": (),
        "PublicationSourceEvidence": ("CanonicalKey", "Source", "Disposition"),
        "PublicationSourceFields": ("CanonicalKey", "Source", "ObservedUTC", "FieldPath", "ValueJSON", "ValueType"),
        "PortfolioConnection": ("RelationshipKind", "FromType", "FromKey", "ToKey", "State"),
    }
    for table, fields in columns.items():
        text = files[f"definition/tables/{table}.tmdl"].decode()
        if f"table {table}\n" not in text or any(
                not re.search(rf"(?m)^\tcolumn {field}(?:\n| =)", text) for field in fields):
            raise ValueError("Publication comparison dependency changed: " + table)


def prepare_model(before, *, expected_sha256):
    if fingerprint(before) != expected_sha256:
        raise ValueError("Complete model preimage drift")
    files = parts(before)
    _require_model(files)
    source = files[MODEL_PART].decode()
    selected = measures()
    if any(f"\tmeasure '{name}'" in source for name in selected):
        raise ValueError("Publication comparison already present")
    anchor = source.index("\n\tcolumn ")
    lines = [""]
    for name, (expression, number_format) in selected.items():
        lines.append(f"\tmeasure '{name}' =")
        lines.extend("\t\t\t" + line for line in expression.splitlines())
        if number_format:
            lines.append("\t\tformatString: " + number_format)
        lines.extend(("\t\tdisplayFolder: Publication evidence", ""))
    return replace_parts(before, {MODEL_PART: (source[:anchor] + "\n".join(lines) + source[anchor:]).encode()})


def reconcile_backfill_comparisons(before, *, expected_sha256):
    """Protect the representative same-day comparison when small batches are appended."""
    if fingerprint(before) != expected_sha256:
        raise ValueError("Complete model preimage drift")
    source = parts(before)[MODEL_PART].decode()
    indent = "\n\t\t\t"
    old_cohort = indent.join((
        "VAR LatestDay = MAXX(PairsByDay, [ComparisonDay])",
        "VAR Cohort = FILTER(PairsByDay, [ComparisonDay] = LatestDay)",
    ))
    if source.count(old_cohort) != len(PAIRS) * len(STATISTICS):
        raise ValueError("Existing citation comparison measures changed")
    old_day = STATISTICS["Day"][0].replace("SelectedDay", "LatestDay")
    if source.count(old_day) != len(PAIRS):
        raise ValueError("Existing comparison dates changed")
    source = source.replace(old_cohort, indent.join(COMPARISON_DAY)).replace(old_day, STATISTICS["Day"][0])
    new_coverage = indent.join(COVERAGE_MEASURES["T18 Source outside snapshot pairs"].splitlines())
    old_coverage = new_coverage.replace(
        OUTSIDE_SNAPSHOT_WORK_FILTER, "NOT FacilityFiltered || Publication[CanonicalKey] IN MatchedKeys",
    )
    if source.count(old_coverage) != 1:
        raise ValueError("Existing source coverage filter changed")
    source = source.replace(old_coverage, new_coverage)
    return replace_parts(before, {MODEL_PART: source.encode()})


def _page_updates(files, prefix, page, visuals):
    items = [
        json.loads(raw)["position"] for path, raw in files.items()
        if path.startswith(prefix + "visuals/") and path.endswith("/visual.json")
    ]
    if any(item["y"] + item["height"] > page["height"] for item in items):
        raise ValueError("Existing publication visual extends below the canvas")
    last_order = max((item.get("tabOrder", 0) for item in items), default=0)
    last_z = max((item.get("z", 0) for item in items), default=0)
    updates = {prefix + "page.json": page}
    for index, item in enumerate(visuals, 1):
        path = prefix + "visuals/" + item["name"] + "/visual.json"
        if path in files:
            raise ValueError("Publication evidence visual already present")
        item["position"].update(z=last_z + 100 * index, tabOrder=last_order + 1000 * index)
        updates[path] = item
    page["height"] = max(i["position"]["y"] + i["position"]["height"] for i in visuals) + 24
    return updates


def prepare_report(before, *, expected_sha256):
    if fingerprint(before) != expected_sha256:
        raise ValueError("Complete report preimage drift")
    files = parts(before)
    citation = json.loads(files[CITATIONS_PAGE + "page.json"])
    sources = json.loads(files[PAGE + "page.json"])
    if (citation["displayName"], sources["displayName"]) != (
            "Citation source observations", "Publication Sources & Quality"):
        raise ValueError("Publication evidence page identity changed")
    y = citation["height"] + 20
    width = citation["width"] - 48
    charts = [visual(
        files, "publication-citation-comparison-note", "textbox", (24, y, width, 86),
        "Same-day citation index comparison",
        text=COMPARISON_NOTE,
    )]
    table_height = 240
    table_spacing = 12
    for index, (left, right) in enumerate(PAIRS):
        bindings = [
            direct(TABLE, comparison_name(left, right, name), measure=True, label=label)
            for name, label in zip(STATISTICS, ("UTC date", "Paired works", "Coverage",
                                                left + " median", right + " median",
                                                "Median difference", "Median absolute difference"), strict=True)
        ]
        charts.append(visual(
            files, f"publication-citation-comparison-{index}", "tableEx",
            (24, y + 88 + (table_height + table_spacing) * index, width, table_height),
            f"{left} and {right}",
            roles={"Values": bindings},
        ))
    docs = _page_updates(files, CITATIONS_PAGE, citation, charts)

    y = sources["height"] + 20
    width = sources["width"] - 48
    info = visual(
        files, "publication-datacite-note", "textbox", (24, y, width, 82),
        "DataCite publication references",
        text="DataCite dataset and software records can reference publications. "
             "The table shows candidate links to selected register works and their source DOI. "
             "External targets are counted separately. Candidate links retain their source evidence.",
    )
    count = visual(
        files, "publication-datacite-count", "card", (24, y + 98, (width - 24) // 2, 100),
        "Candidate references to selected publications", roles={"Values": [direct(TABLE, DATACITE_COUNT, measure=True)]},
    )
    outside = visual(
        files, "publication-datacite-outside", "card", (48 + (width - 24) // 2, y + 98, (width - 24) // 2, 100),
        "External publication targets in retained evidence", roles={"Values": [direct(TABLE, DATACITE_OUTSIDE, measure=True)]},
    )
    exact = visual(
        files, "publication-datacite-references", "tableEx", (24, y + 218, width, 300),
        "Candidate DataCite links to selected publications",
        roles={"Values": [
            direct("PortfolioConnection", "FromType", label="Output type"),
            direct("PortfolioConnection", "FromKey", label="DataCite DOI"),
            direct("PortfolioConnection", "ToKey", label="Publication key"),
            direct("PortfolioConnection", "State", label="Source evidence status"),
        ]},
    )
    # The measure uses the current publication/facility selection and returns
    # zero for all non-DataCite and external rows in the visual's row context.
    exact["filterConfig"] = {
        "filters": [{
            "name": "publicationDataciteCandidateRows",
            "field": direct(TABLE, DATACITE_COUNT, measure=True)["field"],
            "type": "Advanced",
            "filter": {
                "Version": 2,
                "From": [{"Name": "t", "Entity": TABLE, "Type": 0}],
                "Where": [{"Condition": {"Comparison": {
                    "ComparisonKind": 1,
                    "Left": {"Measure": {
                        "Expression": {"SourceRef": {"Source": "t"}}, "Property": DATACITE_COUNT}},
                    "Right": {"Literal": {"Value": "0L"}},
                }}}],
            },
        }],
    }
    docs.update(_page_updates(files, PAGE, sources, [info, count, outside, exact]))
    return replace_parts(before, {
        path: (json.dumps(document, indent=2) + "\n").encode() for path, document in docs.items()
    })


def _paginated_coverage():
    def number(name):
        return f'FORMAT([{name}], "#,0")'

    lines = [
        publication_coverage(),
        '"DataCite candidate references: " & ' + number(DATACITE_COUNT)
        + ' & " | External DOI targets: " & ' + number(DATACITE_OUTSIDE),
    ]
    for left, right in PAIRS:
        day = f"[{comparison_name(left, right, 'Day')}]"
        works = number(comparison_name(left, right, "Paired works"))
        difference = number(comparison_name(left, right, "Median absolute difference"))
        lines.append(
            dax_string(left + " / " + right + ": ") + " & "
            + f'IF(ISBLANK({day}), "No shared date", {works} & " paired on " & {day}'
            + f' & " UTC | Typical absolute gap: " & {difference})'
        )
    return " & UNICHAR(10) & ".join(lines)


def prepare_paginated(before, *, expected_sha256, model_revision):
    """Add the source comparisons and explain their scope in the appendix."""
    if fingerprint(before) != expected_sha256 or not re.fullmatch("[0-9a-f]{64}", model_revision):
        raise ValueError("Complete paginated preimage and model revision required")
    files = parts(before)
    rdl, = [path for path in files if path.endswith(".rdl")]
    root = secure_xml_fromstring(files[rdl], forbid_dtd=True)

    def element(query):
        result = root.find(query, {"r": NS})
        if result is None:
            raise ValueError("Missing paginated publication summary dependency: " + query)
        return result

    command = element(".//r:DataSet[@Name='Indicators']/r:Query/r:CommandText")
    anchor = publication_coverage().replace('"', '""')
    if command.text.count(anchor) != 1 or not command.text.startswith('=Replace("DEFINE '):
        raise ValueError("Publication coverage command changed")
    command.text = command.text.replace(anchor, _paginated_coverage().replace('"', '""'))
    appendix_context = (
        '""Evidence"", ""Each pair covers the same publications on its displayed UTC day. '
        'OpenAlex field-weighted impact uses a separate four-year window."", '
        '""Period"", ""' + APPENDIX_PERIOD + '""'
    )
    command.text, matched = re.subn(
        r'(""MetricID"", ""K03"", ""Label"", ""[^"]+"", ""Value"", BLANK\(\), ""Unit"", ""count"", )'
        r'""Evidence"", ""[^"]*"", ""Period"", ""[^"]*""(?=, ""Numerator"")',
        lambda match: match[1] + appendix_context, command.text,
    )
    value = element(".//r:Textbox[@Name='MetricValue']//r:Value")
    if matched != 1 or not value.text.startswith("=IIF(IsNothing(Fields!Value.Value),"):
        raise ValueError("Citation comparison appendix changed")
    value.text = (
        '=IIF(Fields!MetricID.Value = "K03" AndAlso IsNothing(Fields!Value.Value), '
        '"See paired citation comparisons on page 1", ' + value.text[1:] + ')'
    )
    element(".//r:ReportParameter[@Name='AcceptedModelRevision']/r:DefaultValue/r:Values/r:Value").text = model_revision
    height = element(".//r:Textbox[@Name='PublicationCoverage']/r:Height")
    notice = element(".//r:Textbox[@Name='AppendixNotice']/r:Top")
    end = element(".//r:Rectangle[@Name='SummaryPage']/r:Height")
    if (height.text, notice.text, end.text) != ("2.8cm", "22cm", "24cm"):
        raise ValueError("Publication coverage summary layout changed")
    height.text = "4.2cm"
    notice.text = "23.2cm"
    element(".//r:Textbox[@Name='PublicationCoverage']//r:FontSize").text = "9pt"
    return replace_parts(before, {rdl: ET.tostring(root, encoding="utf-8", xml_declaration=True)})


def reconcile_comparison_note(before, *, expected_sha256):
    if fingerprint(before) != expected_sha256:
        raise ValueError("Complete report preimage drift")
    path = CITATIONS_PAGE + "visuals/publication-citation-comparison-note/visual.json"
    note = json.loads(parts(before)[path])
    paragraph = note["visual"]["objects"]["general"][0]["properties"]["paragraphs"][0]["textRuns"][0]
    if "latest shared UTC day" not in paragraph["value"]:
        raise ValueError("Existing citation comparison note changed")
    paragraph["value"] = COMPARISON_NOTE
    return replace_parts(before, {path: (json.dumps(note, indent=2) + "\n").encode()})


def reconcile_comparison_appendix(before, *, expected_sha256, model_revision):
    if fingerprint(before) != expected_sha256 or not re.fullmatch("[0-9a-f]{64}", model_revision):
        raise ValueError("Complete paginated preimage and model revision required")
    files = parts(before)
    rdl, = [path for path in files if path.endswith(".rdl")]
    root = secure_xml_fromstring(files[rdl], forbid_dtd=True)
    namespaces = {"r": NS}
    command = root.find(".//r:DataSet[@Name='Indicators']/r:Query/r:CommandText", namespaces)
    revision = root.find(".//r:ReportParameter[@Name='AcceptedModelRevision']/r:DefaultValue/r:Values/r:Value", namespaces)
    old_period = '""Period"", ""Latest shared UTC day for each pair""'
    if command is None or revision is None or command.text.count(old_period) != 1:
        raise ValueError("Existing citation appendix definition changed")
    command.text = command.text.replace(old_period, '""Period"", ""' + APPENDIX_PERIOD + '""')
    revision.text = model_revision
    return replace_parts(before, {rdl: ET.tostring(root, encoding="utf-8", xml_declaration=True)})

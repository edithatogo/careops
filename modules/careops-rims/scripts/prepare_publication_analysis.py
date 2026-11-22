"""Prepare the existing model, PBIR, RDL and scorecard bindings for one edition.

SPDX-License-Identifier: Apache-2.0
"""
from __future__ import annotations

import argparse
import base64
from hashlib import sha256
import json
from pathlib import Path
import re

from scripts.build_t18_paginated import ET, NS, dax_string, node, textbox
from scripts.dashboard_reader_source import add_page, direct, literal, visual
from scripts.deploy_report_definition import fingerprint, parts
from scripts.prepare_t18_source_quality import replace_parts
from scripts.xml_security import fromstring as secure_xml_fromstring

ROOT = Path(__file__).resolve().parents[1]
TABLE = "PublicationAnalysis"
TABLE_PART = f"definition/tables/{TABLE}.tmdl"
PAGE = "PublicationNetworksThemes"
LABEL = "Publication Networks & Themes"
PERIOD = "Whole retained RIMS publication cohort, by analysis edition"
SCHEMA = "careops.rims.publication-analysis/1"
SUMMARY = "Edition totals"
COVERAGE = "Reference coverage"
STATUSES = "Reference list status"
NETWORK = "Directed citation network"
PROJECTION = "Citation projections"
THEMES = "Theme assignments"
ANNUAL = "Themes by publication year"
OVERLAP = "Theme overlaps"
REVIEW = "Theme review"
MEASURES = {
    "reference-list-coverage": ("RIMS reference list coverage", "Usable reference lists", "Rate", "0.0%"),
    "observed-citation-links": ("RIMS observed citation links", "Observed citation links", "Count", "#,0"),
    "repeated-co-citation": ("RIMS repeated co-citation pairs", "Repeated co-citation pairs", "Count", "#,0"),
    "title-theme-coverage": ("RIMS title theme coverage", "Works with a title theme", "Rate", "0.0%"),
}
COLUMNS = {
    "Section": ("string", "type text"), "Scope": ("string", "type text"),
    "Metric": ("string", "type text"), "Count": ("int64", "Int64.Type"),
    "Cohort": ("int64", "Int64.Type"), "Rate": ("double", "type number"),
    "Year": ("int64", "Int64.Type"), "Edition": ("string", "type text"),
    "DisplayOrder": ("int64", "Int64.Type"),
}
REFERENCE_NOTE = (
    "Whole register, all publication years. Coverage counts works with an identifiable outgoing reference. "
    "A retained empty list, an unresolved list and a missing list have separate states. "
    "Other retained evidence includes flags, counts and incoming or dataset links."
)
NETWORK_NOTE = (
    "The directed network deduplicates exact links between register works. Co-citation counts two register "
    "works cited in the same retained list, separately by source. The headline counts a pair once if at least "
    "two works co-cite it within either source. Coupling counts works sharing an exact reference."
)
THEME_NOTE = (
    "The title tags overlap. Unclassified titles stay visible. Annual percentages use all register works for "
    "the displayed publication year. The most recent year can be partial."
)


def reporting_rows(summary):
    count = summary["cohort"]
    edition = summary["generation"]
    if summary["schema"] != SCHEMA or not re.fullmatch(r"[0-9a-f]{64}", edition) or type(count) is not int or count <= 0:
        raise ValueError("An identified complete analysis generation is required")
    rows = []

    def add(section, scope, metric, value, cohort=None, year=None):
        if value is None:
            return
        if type(value) is not int or value < 0 or (cohort is not None and (not 0 < cohort <= count or value > cohort)):
            raise ValueError("Invalid reporting numerator or cohort")
        rows.append({
            "Section": section, "Scope": scope, "Metric": metric, "Count": value, "Cohort": cohort,
            "Rate": value / cohort if cohort else None, "Year": year, "Edition": edition,
            "DisplayOrder": len(rows) + 1,
        })

    themes = summary["themes"]
    states = themes["dispositions"]
    if sum(states.values()) != count or not 0 <= summary["with_usable_lists"] <= count:
        raise ValueError("Whole-cohort theme dispositions and reference coverage must reconcile")
    network = {row["source"]: row for row in summary["networks"]}
    add(SUMMARY, "Whole register", "Usable reference lists", summary["with_usable_lists"], count)
    add(SUMMARY, "Whole register", "Observed citation links", network["Combined canonical network"]["internal_edges"])
    add(SUMMARY, "Whole register", "Repeated co-citation pairs", summary["repeated_co_cited_pairs"])
    add(SUMMARY, "Whole register", "Works with a title theme",
        states.get("one_label", 0) + states.get("multi_label", 0), count)

    for row in summary["reference_coverage"]:
        if row["cohort"] != count or sum(row[k] for k in ("usable", "empty", "unresolved", "unavailable")) != row["linked"] or row["linked"] + row["unlinked"] != count:
            raise ValueError("Reference coverage does not reconcile")
        source = row["source"]
        add(COVERAGE, source, "Usable reference lists", row["usable"], count)
        for key, label in (
            ("linked", "Source-linked works"), ("empty", "Explicit empty list"),
            ("unresolved", "List without usable identifiers"), ("unavailable", "List unavailable on linked work"),
            ("unlinked", "No linked source evidence"),
        ):
            add(STATUSES, source, label, row[key], count)
        add(STATUSES, source, row["signal"], row["signal_works"], count)

    for source, row in network.items():
        for key, label in (
            ("internal_edges", "Within-register citation links"), ("weak_components", "Weakly connected groups"),
            ("largest_component", "Largest group"), ("isolates", "Works without a within-register link"),
            ("external_targets", "Exact external targets"), ("external_citing_works", "Exact external citing works"),
        ):
            if (key == "external_targets" and row[key] == 0) or (key == "external_citing_works" and row[key] == 0):
                continue
            add(NETWORK, source, label, row[key])
        for key, label in (("co_cited_pairs", "Co-cited pairs"), ("repeated_co_cited_pairs", "Pairs co-cited by at least two works"),
                           ("coupled_pairs", "Pairs sharing at least one reference")):
            add(PROJECTION, source, label, row[key])

    for name, value in sorted(themes["theme_counts"].items(), key=lambda item: (-item[1], item[0])):
        add(THEMES, name, "Works", value, count)
    for item in themes["years"]:
        add(ANNUAL, item["theme"], "Works", item["works"], item["cohort"], item["year"])
    for item in sorted(themes["overlaps"], key=lambda r: (-r["works"], r["a"], r["b"])):
        add(OVERLAP, item["a"], item["b"], item["works"], count)
    for state, label in (
        ("one_label", "One title tag"), ("multi_label", "Multiple title tags"),
        ("unclassified", "Unclassified"), ("missing_title", "Missing title"),
    ):
        add(REVIEW, "All works", label, states.get(state, 0), count)
    for state in ("retained", "changed"):
        add(REVIEW, "Exact title review", "Labels " + state, themes["review"].get(state, 0), count)
    if len(rows) != len({(r["Section"], r["Scope"], r["Metric"], r["Year"]) for r in rows}):
        raise ValueError("Duplicate reporting metric grain")
    return rows


def checked_parts(before, expected):
    if fingerprint(before) != expected:
        raise ValueError("Complete BI preimage changed")
    return parts(before)


def model_table(rows):
    column_lines = "".join(
        f"\tcolumn {name}\n\t\tdataType: {kind}\n\t\tsummarizeBy: none\n"
        + ("\t\tformatString: 0.0%\n" if name == "Rate" else "")
        + f"\t\tsourceColumn: {name}\n\n" for name, (kind, _) in COLUMNS.items()
    )
    measure_lines = ""
    for name, label, column, formatting in MEASURES.values():
        measure_lines += (
            f"\tmeasure '{name}' =\n\t\t\tCALCULATE(MAX({TABLE}[{column}]), "
            f'REMOVEFILTERS({TABLE}), {TABLE}[Section] = "{SUMMARY}", {TABLE}[Metric] = "{label}")\n'
            f"\t\tformatString: {formatting}\n\t\tdisplayFolder: Publication networks and themes\n\n"
        )
    raw = json.dumps(rows, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode()
    payload = base64.b64encode(raw).decode()
    chunks = ", ".join(json.dumps(payload[i:i + 8000]) for i in range(0, len(payload), 8000))
    types = ", ".join(f'{{"{name}", {datatype}}}' for name, (_, datatype) in COLUMNS.items())
    return (
        f"table {TABLE}\n\n" + measure_lines + column_lines
        + f"\tpartition {TABLE} = m\n\t\tmode: import\n\t\tsource =\n"
        + f'\t\t\tlet Data = Json.Document(Binary.FromText(Text.Combine({{{chunks}}}, ""), BinaryEncoding.Base64)),\n'
        + f"\t\t\t    Typed = Table.TransformColumnTypes(Table.FromRecords(Data), {{{types}}})\n"
        + "\t\t\tin Typed\n"
    ).encode()


def prepare_model(before, rows, expected):
    files = checked_parts(before, expected)
    root = "definition/model.tmdl"
    source = files[root].decode()
    refs = len(re.findall(rf"(?m)^ref table {TABLE}$", source))
    if TABLE_PART in files:
        previous = files[TABLE_PART].decode()
        if refs != 1 or f"partition {TABLE} = m" not in previous or any(
            f"measure '{name}'" not in previous for name, _, _, _ in MEASURES.values()
        ):
            raise ValueError("Existing analysis table differs from the reporting contract")
        return replace_parts(before, {TABLE_PART: model_table(rows)})
    if refs:
        raise ValueError("Unexpected analysis table declaration")
    declarations = list(re.finditer(r"(?m)^ref table .+$", source))
    if not declarations:
        raise ValueError("Native model table declarations missing")
    position = declarations[-1].end()
    source = source[:position] + f"\nref table {TABLE}" + source[position:]
    return replace_parts(before, {root: source.encode(), TABLE_PART: model_table(rows)})


def section_filter(visual_name, section):
    column = direct(TABLE, "Section")["field"]
    return {
        "name": visual_name + "-section", "field": column, "type": "Categorical",
        "filter": {"Version": 2, "From": [{"Name": "a", "Entity": TABLE, "Type": 0}],
                   "Where": [{"Condition": {"In": {"Expressions": [{"Column": {
                       "Expression": {"SourceRef": {"Source": "a"}}, "Property": "Section"}}],
                       "Values": [[{"Literal": {"Value": "'" + section + "'"}}]]}}}]},
    }


def prepare_dashboard(before, expected):
    files = checked_parts(before, expected)
    cards = [
        visual(files, key, "card", (32 + 466 * i, 104, 448, 100), label,
               roles={"Values": [direct(TABLE, name, measure=True)]})
        for i, (key, (name, label, _, _)) in enumerate(MEASURES.items())
    ]
    for card in cards:
        card["visual"]["objects"]["categoryLabels"] = [{"properties": {"show": literal("false")}}]

    def note(name, text, y, height):
        return visual(files, name, "textbox", (32, y, 1856, height), name, text=text)

    def grid(name, title, rect, section, fields):
        item = visual(files, name, "tableEx", rect, title, roles={"Values": [
            direct(TABLE, field, label=label) for field, label in fields
        ]})
        item["filterConfig"] = {"filters": [section_filter(name, section)]}
        return item

    number = ("Count", "Works")
    theme_fields = (("Scope", "Title theme"), number, ("Cohort", "Cohort"), ("Rate", "Share"))
    network_fields = (("Scope", "Source"), ("Metric", "Measure"), ("Count", "Count"))
    visuals = [
        note("analysis-title", LABEL + "  ·  Retained RIMS publication cohort", 24, 62), *cards,
        note("reference-method", REFERENCE_NOTE, 226, 66),
        grid("reference-coverage", "Usable reference lists by source", (32, 300, 910, 354),
             COVERAGE, (("Scope", "Source"), number, ("Cohort", "Cohort"), ("Rate", "Coverage"))),
        grid("reference-evidence", "Reference-list states and other evidence", (958, 300, 930, 354),
             STATUSES, (("Scope", "Source"), ("Metric", "Disposition or evidence"), number)),
        note("network-method", NETWORK_NOTE, 675, 66),
        grid("citation-network", "Directed citation network", (32, 748, 910, 375), NETWORK, network_fields),
        grid("citation-projections", "Co-citation and shared references", (958, 748, 930, 375), PROJECTION, network_fields),
        note("theme-method", THEME_NOTE, 1144, 54),
        grid("theme-counts", "Theme counts across the full cohort", (32, 1206, 910, 565), THEMES, theme_fields),
        grid("theme-annual", "Theme counts by publication year", (958, 1206, 930, 350), ANNUAL,
             (("Year", "Publication year"), *theme_fields)),
        grid("theme-overlaps", "Themes appearing together in titles", (958, 1572, 930, 385), OVERLAP,
             (("Scope", "Theme"), ("Metric", "Also tagged"), number)),
        grid("theme-review", "Theme coverage and exact title review", (32, 1787, 910, 320),
             REVIEW, (("Scope", "Scope"), ("Metric", "Disposition"), number)),
    ]
    prefix = f"definition/pages/{PAGE}/"
    if prefix + "page.json" in files:
        page = json.loads(files[prefix + "page.json"])
        order = json.loads(files["definition/pages/pages.json"])["pageOrder"]
        if page["name"] != PAGE or order.count(PAGE) != 1:
            raise ValueError("Existing analysis page identity changed")
        for item in visuals:
            existing = json.loads(files[prefix + "visuals/" + item["name"] + "/visual.json"])
            if (existing["visual"]["visualType"] != item["visual"]["visualType"]
                    or existing["visual"].get("query") != item["visual"].get("query")
                    or existing.get("filterConfig") != item.get("filterConfig")):
                raise ValueError("Existing analysis page bindings changed")
        return before
    updates = add_page(files, PAGE, LABEL, 2132, visuals)
    page_items = updates[prefix + "page.json"]
    grids = [item["name"] for item in visuals if item["visual"]["visualType"] == "tableEx"]
    page_items["visualInteractions"] = [
        {"source": source, "target": target, "type": "NoFilter"}
        for source in grids for target in grids if source != target
    ]
    return replace_parts(before, {path: (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode()
                                  for path, value in updates.items()})


def appendix_query():
    def lines(section, expression):
        return (
            f"CONCATENATEX(FILTER({TABLE}, {TABLE}[Section] = {dax_string(section)}), "
            f"{expression}, UNICHAR(10), {TABLE}[DisplayOrder], ASC)"
        )

    prefix = f"{TABLE}[Scope]"
    metric = f"{TABLE}[Metric]"
    value = f'FORMAT({TABLE}[Count], "#,0")'
    rate = f'FORMAT({TABLE}[Rate], "0.0%")'
    coverage = f'{prefix} & "  " & {value} & "/" & FORMAT({TABLE}[Cohort], "#,0") & "  (" & {rate} & ")"'
    network = (
        f'CONCATENATEX(FILTER({TABLE}, {TABLE}[Section] = {dax_string(NETWORK)} && '
        f'{metric} = "Within-register citation links"), {prefix} & "  " & {value}, UNICHAR(10), '
        f'{TABLE}[DisplayOrder], ASC)'
    )
    formatted = [f'FORMAT([{measure}], {dax_string(formatting)})' for measure, _, _, formatting in MEASURES.values()]
    headline = [f'{dax_string(label + " ")} & {value}'
                for (_, label, _, _), value in zip(MEASURES.values(), formatted, strict=True)]
    headline_lines = [' & "   |   " & '.join(headline[i:i + 2]) for i in range(0, len(headline), 2)]
    summary_labels = ("Reference lists", "Citation links", "Co-cited pairs", "Title themes")
    return {
        "Edition": f"SELECTEDVALUE({TABLE}[Edition])",
        "Headline": " & UNICHAR(10) & ".join(headline_lines),
        "HeadlineSummary": ' & "   |   " & '.join(
            f'{dax_string(label + " ")} & {value}' for label, value in zip(summary_labels, formatted, strict=True)
        ),
        "ReferenceCoverage": lines(COVERAGE, coverage),
        "DirectedNetwork": network,
        "CitationProjections": lines(PROJECTION, f'{prefix} & "  " & {metric} & "  " & {value}'),
        "TitleThemes": lines(THEMES, f'{prefix} & "  " & {value} & "  (" & {rate} & ")"'),
    }


def prepare_paginated(before, expected, model_revision):
    files = checked_parts(before, expected)
    path, = (name for name in files if name.endswith(".rdl"))
    root = secure_xml_fromstring(files[path], forbid_dtd=True)
    ns = {"r": NS}
    sets = root.find("r:DataSets", ns)
    sections = root.find("r:ReportSections", ns)
    source = sets.findtext("r:DataSet[@Name='Indicators']/r:Query/r:DataSourceName", namespaces=ns)
    if not source or not re.fullmatch(r"[0-9a-f]{64}", model_revision):
        raise ValueError("Existing paginated binding and model revision required")
    revision = root.find("r:ReportParameters/r:ReportParameter[@Name='AcceptedModelRevision']/"
                         "r:DefaultValue/r:Values/r:Value", ns)
    if revision is None:
        raise ValueError("Existing model revision parameter is required")
    revision.text = model_revision
    fields = appendix_query()
    dax = "EVALUATE ROW(" + ",\n".join(f"{dax_string(name)}, {value}" for name, value in fields.items()) + ")"
    previous = sets.find("r:DataSet[@Name='PublicationAnalysis']/r:Query", ns)
    if previous is not None:
        if (previous.findtext("r:DataSourceName", namespaces=ns) != source
                or previous.findtext("r:CommandText", namespaces=ns) != dax
                or sections.find(".//r:Textbox[@Name='PublicationAnalysisSummary']", ns) is None
                or sections.find(".//r:Textbox[@Name='PublicationNetworkAndThemes']", ns) is None):
            raise ValueError("Existing paginated analysis binding changed")
        return replace_parts(before, {path: ET.tostring(root, encoding="utf-8", xml_declaration=True)})
    data = node(sets, "DataSet", Name="PublicationAnalysis")
    query = node(data, "Query")
    node(query, "DataSourceName", source)
    node(query, "CommandText", dax)
    schema = node(data, "Fields")
    for name in fields:
        node(node(schema, "Field", Name=name), "DataField", f"[{name}]")
    summary_items = sections.find(".//r:Rectangle[@Name='SummaryPage']/r:ReportItems", ns)
    summary_count = summary_items.find("r:Textbox[@Name='PublicationSummary']/r:Top", ns)
    if summary_count.text != "3.8cm" or summary_items.findtext(
        "r:Textbox[@Name='OASummary']/r:Top", namespaces=ns
    ) != "5cm":
        raise ValueError("Existing publication summary layout changed")
    box = textbox(summary_items, "PublicationAnalysisSummary",
                  '=First(Fields!HeadlineSummary.Value, "PublicationAnalysis")',
                  "3.42cm", height="0.53cm", size="9pt")
    box.find("r:CanGrow", ns).text = "false"
    summary_count.text = "3.98cm"
    section = node(sections, "ReportSection")
    body = node(section, "Body")
    items = node(body, "ReportItems")

    def content(name, field, top, height):
        return textbox(items, name, f'=First(Fields!{field}.Value, "PublicationAnalysis")',
                       top, height=height, size="9pt")

    textbox(items, "PublicationNetworkAndThemes", "Publication networks and themes", "0cm", height="1.05cm", size="19pt", bold=True)
    content("AnalysisEdition", "Edition", "1.12cm", "0.6cm")
    content("AnalysisHeadline", "Headline", "1.83cm", "1.12cm")
    textbox(items, "AnalysisReferenceNotes", REFERENCE_NOTE, "3.13cm", height="1.35cm", size="9pt")
    textbox(items, "AnalysisReferenceHeading", "Usable reference lists by source", "4.55cm", bold=True)
    content("AnalysisReferenceCoverage", "ReferenceCoverage", "5.3cm", "3.75cm")
    textbox(items, "AnalysisNetworkNotes", NETWORK_NOTE, "9.15cm", height="1.35cm", size="9pt")
    textbox(items, "AnalysisNetworkHeading", "Within-register citation links", "10.55cm", bold=True)
    content("AnalysisDirectedNetwork", "DirectedNetwork", "11.27cm", "1.9cm")
    textbox(items, "AnalysisProjectionHeading", "Co-citation and shared references", "13.28cm", bold=True)
    content("AnalysisProjectionCounts", "CitationProjections", "14cm", "2.75cm")
    textbox(items, "AnalysisThemeHeading", "Works by title theme", "16.85cm", bold=True)
    content("AnalysisTitleThemes", "TitleThemes", "17.58cm", "6.6cm")
    textbox(items, "AnalysisThemeNotes", THEME_NOTE, "24.28cm", height="1.38cm", size="9pt")
    node(body, "Height", "25.75cm")
    node(section, "Width", "18cm")
    page = node(section, "Page")
    for name, value in (("PageHeight", "29.7cm"), ("PageWidth", "21cm"), ("LeftMargin", "1.5cm"),
                        ("RightMargin", "1.5cm"), ("TopMargin", "1.5cm"), ("BottomMargin", "1.5cm")):
        node(page, name, value)
    return replace_parts(before, {path: ET.tostring(root, encoding="utf-8", xml_declaration=True)})


def scorecard_connections(summary, rows, proposed):
    metrics = {r["Metric"]: r for r in rows if r["Section"] == SUMMARY}
    connections = {m["id"]: m for m in proposed["metrics"]}
    if connections.keys() != MEASURES.keys():
        raise ValueError("Scorecard support metrics do not match the report visuals")
    values = []
    for key, (measure, label, field, _) in MEASURES.items():
        binding = connections[key]
        if binding["report_visual"] != {"page_id": PAGE, "visual_id": key, "table": TABLE, "measure": measure}:
            raise ValueError("Scorecard binding differs from the dashboard")
        if any(binding[name] is not None for name in ("target", "owner", "status_rules")):
            raise ValueError("Supporting metrics require explicit authority for targets or ownership")
        values.append({**binding, "expected_current_value": metrics[label][field]})
    return {"generation": summary["generation"], "period": PERIOD, "metrics": values}


def prepare(summary, inputs, preimages, scorecard):
    rows = reporting_rows(summary)
    model = prepare_model(inputs["model"], rows, preimages["model"])
    return {
        "model": model,
        "dashboard": prepare_dashboard(inputs["dashboard"], preimages["dashboard"]),
        "paginated": prepare_paginated(inputs["paginated"], preimages["paginated"], fingerprint(model)),
        "scorecard": scorecard_connections(summary, rows, scorecard),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--summary", type=Path, required=True)
    parser.add_argument("--summary-sha256", required=True)
    parser.add_argument("--preimages", type=Path, required=True,
                        help="Private JSON with complete definition fingerprints by item")
    for name in ("model", "dashboard", "paginated"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True, help="New directory for private candidates")
    args = parser.parse_args()
    raw = args.summary.read_bytes()
    if sha256(raw).hexdigest() != args.summary_sha256:
        raise ValueError("Analysis summary bytes changed")
    summary = json.loads(raw)
    preimages = json.loads(args.preimages.read_bytes())
    inputs = {name: json.loads(getattr(args, name).read_bytes()) for name in ("model", "dashboard", "paginated")}
    scorecard = json.loads((ROOT / "contracts/t18-scorecard-connections.json").read_bytes())["publication_analysis"]
    outputs = prepare(summary, inputs, preimages, scorecard)
    args.output.mkdir(mode=0o700)
    for name, result in outputs.items():
        (args.output / f"{name}.candidate.private.json").write_text(json.dumps(result, ensure_ascii=False) + "\n")
    print(json.dumps({"generation": summary["generation"], "candidate_fingerprints": {
        name: fingerprint(value) for name, value in outputs.items()}}))


if __name__ == "__main__":
    main()

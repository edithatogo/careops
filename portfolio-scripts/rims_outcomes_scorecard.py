"""Compare a saved Power BI Goals model binding with the RIMS source contracts.

The output contains only governed indicator identifiers, headings and measure
references. Keep the native captures with their existing private owners.
SPDX-License-Identifier: Apache-2.0
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from uuid import UUID


MODEL_NAME = "CHHHS Research Outcomes"
UNAVAILABLE_LABEL = " — unavailable: "


def measures(query):
    """Resolve semantic-query measure references through the query's aliases."""
    if isinstance(query, dict):
        if isinstance(query.get("From"), list) and isinstance(query.get("Select"), list):
            sources = {item["Name"]: item["Entity"] for item in query["From"]}
            for selected in query["Select"]:
                measure = selected.get("Measure")
                if measure:
                    alias = measure["Expression"]["SourceRef"]["Source"]
                    yield sources[alias], measure["Property"]
        for value in query.values():
            yield from measures(value)
    elif isinstance(query, list):
        for value in query:
            yield from measures(value)


def reconcile(card, report, dataset, datasources, connections, dictionary):
    """Return the portable scorecard source only after the binding compares."""
    if (card["name"] != MODEL_NAME or report["name"] != MODEL_NAME or dataset["name"] != MODEL_NAME
            or UUID(card["reportId"]) != UUID(report["id"])
            or UUID(card["datasetId"]) != UUID(report["datasetId"])
            or UUID(card["datasetId"]) != UUID(dataset["id"])
            or UUID(card["groupId"]) != UUID(report["datasetWorkspaceId"])):
        raise ValueError("The native report, workspace, scorecard and model bindings differ")
    kinds = [(entry["datasourceType"], entry["connectionDetails"]["kind"]) for entry in datasources["value"]]
    if kinds != [("Extension", "Goals")] or card.get("@odata.nextLink"):
        raise ValueError("Expected a complete Power BI Goals scorecard capture")

    goals = card["goals"]
    for row in goals:
        if UUID(row["scorecardId"]) != UUID(card["id"]):
            raise ValueError("A goal belongs to a different scorecard")
    if len({UUID(row["id"]) for row in goals}) != len(goals):
        raise ValueError("Duplicate native goal identities")
    headings = {row["name"]: row for row in goals if not row.get("parentId")}
    group_names = {group["name"] for group in connections["groups"]}
    if headings.keys() != group_names or len(headings) != sum(not row.get("parentId") for row in goals):
        raise ValueError("Native scorecard domains differ")
    children = {}
    for row in goals:
        if row.get("parentId"):
            label, separator, _ = row["name"].partition(UNAVAILABLE_LABEL)
            key = UUID(row["parentId"]), label
            if key in children:
                raise ValueError("Duplicate native goal labels under one domain")
            children[key] = (row, bool(separator))
    labels = {metric["id"]: metric["label"] for metric in dictionary["metrics"]}
    resolved = set()
    connected_models = set()
    portable_groups = []
    for group in connections["groups"]:
        parent = UUID(headings[group["name"]]["id"])
        indicators = []
        for child in group["children"]:
            indicator = child["indicator_id"]
            name = child["name"]
            if indicator in resolved or labels.get(indicator) != name:
                raise ValueError("Scorecard source and indicator dictionary differ")
            resolved.add(indicator)
            native = children.pop((parent, name), None)
            if native is None:
                raise ValueError("The source indicator has no native goal in its domain")
            row, unavailable = native
            connection = row.get("valueConnection")
            visual = child["report_visual"]
            owner = row.get("owner")
            if (row.get("target") != child["target"] or (None if owner == "" else owner) != child["owner"]
                    or row.get("additionalOwners") or bool(row.get("hasStatusRules")) != bool(child["status_rules"])):
                raise ValueError("Native goal owner, target or rules differ from source")
            entry = {"indicator": indicator, "state": "unavailable" if unavailable else "connected"}
            if visual is not None:
                preferred = (visual["table"], visual["measure"])
                if unavailable or not connection or connection["type"] != "Current":
                    raise ValueError("Expected a connected current value for the indicator")
                if set(measures(json.loads(connection["query"]))) != {preferred}:
                    raise ValueError("Native connected measure differs from source")
                connected_models.add(UUID(connection["datasetId"]))
                entry["sourceMeasure"] = {"table": preferred[0], "measure": preferred[1]}
            elif not unavailable or connection is not None:
                raise ValueError("Expected the indicator's unavailable disposition")
            indicators.append(entry)
        portable_groups.append({"heading": group["name"], "indicators": indicators})
    if children or resolved != labels.keys() or len(connected_models) != 1:
        raise ValueError("Native goals are incomplete or refer to multiple source models")
    if UUID(dataset["id"]) in connected_models:
        raise ValueError("The metric source must not be the scorecard's own generated model")
    return {
        "schema": "careops-rims.research-outcomes-scorecard/1",
        "model": MODEL_NAME,
        "connector": "Goals",
        "headingCount": len(headings),
        "indicatorCount": len(resolved),
        "connectedIndicatorCount": sum(
            item["state"] == "connected" for group in portable_groups for item in group["indicators"]
        ),
        "groups": portable_groups,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("scorecard", "report", "dataset", "datasources", "connections", "dictionary"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    result = reconcile(*(json.loads(path.read_bytes()) for path in vars(args).values()))
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()

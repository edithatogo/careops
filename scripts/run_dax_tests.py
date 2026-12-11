"""Run declarative, model-specific DAX assertions after the publisher confirms refresh completion."""

import argparse
import html
import os
import sys
import time
from decimal import Decimal
from pathlib import Path

from pbi_project import ROOT, discover, guid, object_file
from pbi_service import Service, power_bi, required


def load_suite(path, model_names):
    suite = object_file(path)
    for model in model_names:
        if not isinstance(suite.get(model), list) or not suite[model]:
            raise ValueError(f"Add at least one DAX assertion for model {model!r}")
        seen = set()
        for case in suite[model]:
            name = case["name"]
            query = case["dax_query"]
            if not isinstance(name, str) or not name.strip() or name in seen:
                raise ValueError(f"Blank or duplicate DAX test name in {model}")
            if not isinstance(query, str) or not query.strip():
                raise ValueError(f"Empty DAX query in {model}/{name}")
            seen.add(name)
            cond = case["expected_condition"]
            kind = cond["kind"]
            if kind in {"non_blank", "number"} and (not isinstance(cond.get("column"), str) or not cond["column"].strip()):
                raise ValueError(f"Missing result column in {model}/{name}")
            if kind in {"row_count", "number"}:
                if cond.get("operator") not in {"eq", "gt", "ge", "lt", "le"}:
                    raise ValueError(f"Unsupported comparison in {model}/{name}")
                if type(cond.get("value")) not in {int, float} or not Decimal(str(cond["value"])).is_finite():
                    raise ValueError(f"Invalid numeric expectation in {model}/{name}")
            elif kind != "non_blank":
                raise ValueError(f"Unknown assertion kind in {model}/{name}")
    return suite


def result_rows(payload):
    def clean(node):
        if not isinstance(node, dict) or "error" in node:
            raise ValueError("Power BI returned a query error or partial result")
        return node

    def only(node, field):
        values = clean(node).get(field)
        if not isinstance(values, list) or len(values) != 1:
            raise ValueError(f"Expected exactly one entry in {field}")
        return clean(values[0])

    table = only(only(payload, "results"), "tables")
    rows = table.get("rows")
    if not isinstance(rows, list) or not all(isinstance(row, dict) for row in rows):
        raise ValueError("Malformed DAX row set")
    return rows


def assert_condition(rows, condition):
    kind = condition["kind"]
    if kind == "row_count":
        actual = len(rows)
    else:
        if len(rows) != 1:
            raise ValueError("Scalar assertion requires exactly one row")
        column = condition["column"]
        if column not in rows[0]:
            raise ValueError(f"Missing result column {column}")
        actual = rows[0][column]
        if actual is None or (isinstance(actual, str) and not actual.strip()):
            raise ValueError(f"{column} was blank")
        if isinstance(actual, (list, dict)):
            raise ValueError(f"{column} is not a scalar")
        if kind == "non_blank":
            return
    if type(actual) not in {int, float, Decimal}:
        raise ValueError("Expected a JSON number")
    a, b = Decimal(str(actual)), Decimal(str(condition["value"]))
    compare = {"eq": Decimal.__eq__, "gt": Decimal.__gt__, "ge": Decimal.__ge__,
               "lt": Decimal.__lt__, "le": Decimal.__le__}[condition["operator"]]
    if not a.is_finite() or not compare(a, b):
        raise ValueError(f"{kind} did not satisfy {condition['operator']} {b}")


def query_rows(service, dataset_id, query, *, clock=time.monotonic, pause=time.sleep):
    deadline = clock() + 120
    for attempt in range(3):
        response = service.request("POST", f"datasets/{guid(dataset_id)}/executeQueries", json={
            "queries": [{"query": query}], "serializerSettings": {"includeNulls": True}})
        if response.status_code != 429 or attempt == 2:
            service.expect(response, 200)
            return result_rows(response.json(parse_float=Decimal))
        print("Execute Queries returned HTTP 429. Waiting before retrying the read.", flush=True)
        Service.wait_for_read(response, deadline, clock, pause)
        if clock() >= deadline:
            break
    raise RuntimeError("Timed out waiting for the Execute Queries rate limit")


def run_cases(service, dataset_ids, suite):
    results = []
    for model, dataset_id in dataset_ids.items():
        for case in suite[model]:
            detail = "Passed"
            try:
                rows = query_rows(service, dataset_id, case["dax_query"])
                assert_condition(rows, case["expected_condition"])
            except (ValueError, RuntimeError) as error:
                detail = str(error)
            results.append((model, case["name"], detail))
    return results


def summary(results):
    def cell(value):
        return html.escape(" ".join(value.splitlines())).replace("|", "&#124;").replace("\x60", "&#96;")

    failed = sum(detail != "Passed" for _, _, detail in results)
    lines = ["## DAX regression tests", "", f"{len(results) - failed} passed, {failed} failed.", "",
             "| Model | Test | Result |", "| --- | --- | --- |"]
    for model, name, detail in results:
        lines.append(f"| {cell(model)} | {cell(name)} | {cell(detail)} |")
    report = "\n".join(lines) + "\n"
    print(report)
    if path := os.getenv("GITHUB_STEP_SUMMARY"):
        with open(path, "a", encoding="utf-8") as stream:
            stream.write(report)
    return int(bool(failed) or not results)


def refreshed_ids(manifest, workspace, environment, revision, names):
    if (manifest.get("workspace"), manifest.get("environment"), manifest.get("revision")) != (
            guid(workspace), environment, revision):
        raise ValueError("Refresh receipt belongs to a different workspace, stage or revision")
    entries = manifest["models"]
    if not names or not isinstance(entries, dict) or set(entries) != set(names):
        raise ValueError("Refresh receipt does not cover the source models")
    ids = {}
    for name, entry in entries.items():
        if entry["status"] != "Completed":
            raise ValueError(f"Missing completed refresh for {name}")
        guid(entry["refresh_id"])
        ids[name] = guid(entry["id"])
    if len(set(ids.values())) != len(ids):
        raise ValueError("Duplicate dataset ID in refresh receipt")
    return ids


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--environment", required=True, choices=("dev", "uat"))
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--suite", type=Path, default=ROOT / "tests/dax-tests.json")
    parser.add_argument("--src", type=Path, default=ROOT / "src")
    args = parser.parse_args()
    try:
        names = [item.name for item in discover(args.src).models]
        suite = load_suite(args.suite, names)
        ids = refreshed_ids(object_file(args.manifest), required("FABRIC_WORKSPACE_ID"), args.environment,
                            required("GITHUB_SHA"), names)
        with power_bi() as service:
            results = run_cases(service, ids, suite)
    except (OSError, KeyError, ValueError, TypeError, ImportError, RuntimeError) as error:
        results = [(args.environment, "Test setup", str(error))]
    return summary(results)


if __name__ == "__main__":
    sys.exit(main())

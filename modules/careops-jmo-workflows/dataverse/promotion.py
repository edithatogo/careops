"""Prepare a read-only PAC preflight and a component delta from archived JMO packages."""

import argparse
import json
import os
from pathlib import Path
from defusedxml import ElementTree as SafeET
from xml.etree.ElementTree import Element, ElementTree, SubElement, register_namespace, tostring
from zipfile import ZipFile

from .release import BASELINE, PRIVATE, ROOT, digest, require, write_json
from .schema import CURRENT_RELEASE, RELEASES
from .solution import PUBLISHER, SOLUTION, node, save

TEST_BASELINE = ROOT / ".private/alm/v0.5.0.1/JMORecruitmentBootstrap_0_5_0_1_managed.zip"


def inventory(path, version, managed):
    with ZipFile(path) as archive:
        manifest = SafeET.fromstring(archive.read("solution.xml")).find("SolutionManifest")
        require(
            manifest.findtext("UniqueName") == SOLUTION
            and manifest.findtext("Publisher/UniqueName") == PUBLISHER,
            "Unexpected solution or publisher",
        )
        require(
            manifest.findtext("Version") == version and manifest.findtext("Managed") == str(int(managed)),
            "Unexpected solution version or management mode",
        )
        components = {
            (int(item.get("type")), item.get("id", "").strip("{}").lower(), item.get("schemaName", ""))
            for item in manifest.findall("RootComponents/RootComponent")
        }
        actual = SafeET.fromstring(archive.read("customizations.xml"))
        flows = {
            item.get("WorkflowId", "").strip("{}").lower(): item.findtext("StateCode")
            for item in actual.findall("Workflows/Workflow")
        }
        require(
            {identifier for kind, identifier, _ in components if kind == 29} == set(flows),
            "Archived workflow inventory differs from the solution manifest",
        )
        return components, flows


def entries(components):
    return [
        {"type": kind, "id": identifier or None, "schema_name": schema_name or None}
        for kind, identifier, schema_name in sorted(components)
    ]


def query(name, attributes):
    fetch = Element("fetch", mapping="logical")
    entity = node(fetch, "entity", name=name)
    for attribute in attributes.split():
        node(entity, "attribute", name=attribute)
    return fetch, entity


def in_condition(entity, name, values):
    condition = node(node(entity, "filter"), "condition", attribute=name, operator="in")
    for value in sorted(values):
        node(condition, "value", value)


def prepare(source, output, history=False):
    dev, dev_flows = inventory(BASELINE, "0.6.0.0", False)
    test, test_flows = inventory(TEST_BASELINE, "0.5.0.1", True)
    require(
        dev_flows == test_flows and len(dev_flows) == 11 and set(dev_flows.values()) == {"0"},
        "Legacy snapshots do not agree on the 11 Draft flows",
    )
    releases = []
    previous = set()
    for version in RELEASES if history else (CURRENT_RELEASE,):
        directory = source / version
        receipt = json.loads((directory / "release.json").read_text(encoding="utf-8"))
        modes = {}
        for expected in receipt["packages"]:
            package = directory / expected["file"]
            require(digest(package) == expected["sha256"], "Candidate hash differs from local verification")
            rows, flows = inventory(package, version, expected["managed"])
            require(not flows, "Candidate contains workflows")
            modes[expected["managed"]] = rows
        require(
            modes[True] == modes[False] and previous <= modes[True],
            "Candidate component identity changed between releases",
        )
        current = modes[True]
        releases.append(
            {
                "version": version,
                "packages": receipt["packages"],
                "added_components": entries(current - previous),
            }
        )
        previous = current

    output.mkdir(parents=True, exist_ok=False)
    solutions, entity = query("solution", "solutionid uniquename version ismanaged")
    in_condition(entity, "uniquename", {SOLUTION, SOLUTION + "_Upgrade"})
    save(output / "solutions.xml", solutions)
    membership, entity = query(
        "solutioncomponent", "solutioncomponentid objectid componenttype rootsolutioncomponentid"
    )
    link = node(
        entity,
        "link-entity",
        name="solution",
        **{"from": "solutionid", "to": "solutionid", "alias": "layer"},
    )
    in_condition(link, "uniquename", {SOLUTION, SOLUTION + "_Upgrade"})
    save(output / "solution-membership.xml", membership)
    workflows, entity = query("workflow", "workflowid category type statecode statuscode name")
    in_condition(entity, "workflowid", dev_flows)
    save(output / "legacy-workflows.xml", workflows)
    query_files = ["solutions.xml", "solution-membership.xml", "legacy-workflows.xml"]
    step_ids = {item_id for kind, item_id, _ in previous if kind == 92}
    if step_ids:
        steps, entity = query(
            "sdkmessageprocessingstep",
            "sdkmessageprocessingstepid name statecode statuscode stage mode filteringattributes",
        )
        in_condition(entity, "sdkmessageprocessingstepid", step_ids)
        save(output / "draft-steps.xml", steps)
        query_files.append("draft-steps.xml")
    write_json(
        output / "upgrade.json",
        {
            "solution": SOLUTION,
            "publisher": PUBLISHER,
            "scope": "offline plan from archived packages",
            "active_candidate": CURRENT_RELEASE,
            "developer_baseline": {
                "version": "0.6.0.0",
                "file": BASELINE.name,
                "sha256": digest(BASELINE),
                "membership_to_reconcile": entries(dev - previous),
            },
            "managed_test_baseline": {
                "version": "0.5.0.1",
                "file": TEST_BASELINE.name,
                "sha256": digest(TEST_BASELINE),
                "components_superseded_by_upgrade": entries(test - previous),
            },
            "legacy_workflow_states_in_archived_packages": dict(sorted(dev_flows.items())),
            "candidate_releases": releases,
            "read_only_queries": {name: digest(output / name) for name in query_files},
        },
    )
    print(
        f"11 archived Draft flows and {len(releases)} verified release pairs. Read-only preflight saved in {output}"
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=PRIVATE)
    parser.add_argument("--output", type=Path, default=PRIVATE / CURRENT_RELEASE / "promotion")
    parser.add_argument(
        "--history", action="store_true", help="Also compare archived implementation checkpoints"
    )
    args = parser.parse_args()
    os.umask(0o077)
    prepare(args.source, args.output, args.history)


if __name__ == "__main__":
    main()

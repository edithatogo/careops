"""Discover the PBIP release and check local report-to-model bindings before either CLI runs."""

import argparse
import json
import os
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from uuid import UUID

ROOT = Path(__file__).resolve().parents[1]


def object_file(path):
    value = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(value, dict):
        raise TypeError(f"Expected a JSON object in {path}")
    return value


def guid(value):
    canonical = str(UUID(str(value)))
    if canonical == "00000000-0000-0000-0000-000000000000":
        raise ValueError("A nonzero GUID is required")
    return canonical


@dataclass(frozen=True)
class Item:
    path: Path
    kind: str
    name: str
    logical_id: str


@dataclass
class Project:
    models: list[Item]
    reports: list[Item]
    bindings: dict[Path, Item]


def local_reference(parent, value, allowed):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"Missing local reference in {parent}")
    relative = Path(value.replace("\\", "/"))
    target = (parent / relative).resolve()
    if relative.is_absolute() or target not in allowed:
        raise ValueError(f"Reference in {parent} must select a discovered local item")
    return target


def report_definition(report):
    """The Inspector accepts the item root and discovers page/visual JSON underneath."""
    definition = report / "definition"
    object_file(definition / "version.json")
    content = object_file(definition / "report.json")
    pages = definition / "pages"
    page_dirs = [path for path in pages.iterdir() if path.is_dir()]
    if not page_dirs:
        raise ValueError(f"Missing PBIR page in {report}")
    for page in page_dirs:
        object_file(page / "page.json")
        visuals = page / "visuals"
        if visuals.is_dir():
            for container in visuals.iterdir():
                if container.is_dir():
                    object_file(container / "visual.json")
    theme = content.get("themeCollection", {}).get("customTheme", {})
    for package in content.get("resourcePackages", []):
        if package.get("type") != "RegisteredResources":
            continue
        for entry in package.get("items", []):
            if entry.get("type") == "CustomTheme" and entry.get("name") == theme.get("name"):
                resources = report / "StaticResources" / "RegisteredResources"
                path = (resources / entry["path"]).resolve()
                if not path.is_relative_to(resources):
                    raise ValueError(f"Theme path escapes {resources}")
                object_file(path)


def discover(source):
    source = source.resolve()
    if not source.is_dir():
        raise ValueError(f"Add PBIP projects under {source}")
    paths = sorted(source.rglob("*"))
    if any(path.is_symlink() for path in paths):
        raise ValueError(f"PBIP release inputs must be regular files and directories under {source}")
    items = {}
    names, ids = set(), set()
    for path in paths:
        if path.suffix not in {".Report", ".SemanticModel"}:
            continue
        kind = path.suffix[1:]
        platform = object_file(path / ".platform")
        metadata = platform["metadata"]
        name = metadata["displayName"]
        if metadata["type"] != kind or not isinstance(name, str) or not name.strip():
            raise ValueError(f"Invalid .platform item type or displayName in {path}")
        logical_id = guid(platform["config"]["logicalId"])
        key = (kind, name.casefold())
        if key in names or logical_id in ids:
            raise ValueError(f"Ambiguous display name or logical ID in {path}")
        names.add(key)
        ids.add(logical_id)
        items[path] = Item(path, kind, name, logical_id)

    # fabric-cicd discovers by .platform. A second, unlinted in-scope item must never slip into a publish.
    for platform in (p for p in paths if p.name == ".platform" and p.parent not in items):
        if object_file(platform)["metadata"]["type"] in {"Report", "SemanticModel"}:
            raise ValueError(f"Use the matching item suffix for {platform.parent}")
    reports = [v for v in items.values() if v.kind == "Report"]
    models = [v for v in items.values() if v.kind == "SemanticModel"]
    if not reports or not models:
        raise ValueError(f"Expected at least one PBIR report and TMDL semantic model under {source}")
    model_paths = {v.path for v in models}
    for model in models:
        object_file(model.path / "definition.pbism")
        for filename in ("database.tmdl", "model.tmdl"):
            if not (model.path / "definition" / filename).is_file():
                raise ValueError(f"Missing {filename} in {model.path}")
    bindings = {}
    for report in reports:
        report_definition(report.path)
        binding = object_file(report.path / "definition.pbir")["datasetReference"]
        if "byConnection" in binding or "byPath" not in binding:
            raise ValueError(f"{report.path} must bind byPath to a model in this release")
        target = local_reference(report.path, binding["byPath"]["path"], model_paths)
        bindings[report.path] = items[target]
    report_paths = {v.path for v in reports}
    referenced = set()
    for path in (p for p in paths if p.suffix == ".pbip"):
        for entry in object_file(path)["artifacts"]:
            referenced.add(local_reference(path.parent, entry["report"]["path"], report_paths))
    if missing := report_paths - referenced:
        raise ValueError(f"Missing .pbip reference for {min(missing).name}")
    return Project(models, reports, bindings)


def run_rule_engine(item_path, kind, *, timeout=600, capture=False):
    item_path = item_path.resolve(strict=True)
    if kind == "SemanticModel":
        variable = "PBI_TABULAR_EDITOR"
        arguments = [str(item_path / "definition"), "-AX", str(ROOT / "linting/BPARules.json"), "-G", "-E"]
    elif kind == "Report":
        variable = "PBI_INSPECTOR"
        arguments = ["-fabricitem", str(item_path), "-rules",
                     str(ROOT / "linting/inspector-rules.json"), "-formats", "GitHub"]
    else:
        raise ValueError(f"Unsupported rule engine item type {kind!r}")

    executable = Path(os.environ[variable])
    if not executable.is_absolute():
        raise ValueError(f"{variable} must name an absolute path to a qualified CLI")
    executable = executable.resolve(strict=True)
    if not executable.is_file() or not os.access(executable, os.X_OK):
        raise ValueError(f"{variable} must name an executable file")
    if os.name == "nt" and executable.suffix.casefold() != ".exe":
        raise ValueError(f"{variable} must name a Windows .exe file")

    return subprocess.run(
        [str(executable), *arguments], cwd=executable.parent, shell=False, check=False,
        timeout=timeout, text=True, stdout=subprocess.PIPE if capture else None,
        stderr=subprocess.STDOUT if capture else None,
    )


def lint(project):
    failures = []
    for item in project.models + project.reports:
        print(f"Checking {item.path.name}", flush=True)
        if run_rule_engine(item.path, item.kind).returncode:
            failures.append(item.path.name)
    if failures:
        raise ValueError("Rule violations or tool failure in " + ", ".join(failures))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--src", type=Path, default=ROOT / "src")
    parser.add_argument("--lint", action="store_true")
    options = parser.parse_args()
    try:
        from run_dax_tests import load_suite

        project = discover(options.src)
        load_suite(ROOT / "tests/dax-tests.json", [m.name for m in project.models])
        if options.lint:
            lint(project)
        print(f"Validated {len(project.reports)} report(s) and {len(project.models)} model(s).")
    except (ValueError, TypeError, KeyError, OSError, subprocess.SubprocessError) as error:
        sys.exit(str(error))

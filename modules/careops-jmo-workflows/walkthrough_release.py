"""Prepare a release-labelled draft for the existing JMO workforce walkthrough."""

import hashlib
import json
import re
import tempfile
from datetime import UTC, datetime, timedelta
from pathlib import Path
from defusedxml import ElementTree as SafeET
from xml.etree.ElementTree import Element, ElementTree, SubElement, register_namespace, tostring
from zipfile import ZipFile

from walkthrough_editions import canonical, digest, editions, locked, read, write_json

SOLUTION = "JMORecruitmentBootstrap"
ENVIRONMENTS = {"developer": "Developer", "managed-test": "Managed test"}
MAX_EVIDENCE_AGE = timedelta(days=1)
SHA256 = re.compile(r"[0-9a-f]{64}")
COMMIT = re.compile(r"[0-9a-f]{40}")
ENVIRONMENT_ID = re.compile(r"[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}")


def fingerprint(value):
    return hashlib.sha256(canonical(value)).hexdigest()


def version_key(value):
    if not isinstance(value, str) or not re.fullmatch(r"(?:0|[1-9]\d*)(?:\.(?:0|[1-9]\d*)){3}", value):
        raise ValueError("Expected the four-part solution version from the package")
    return tuple(map(int, value.split(".")))


def as_inventory(rows, key):
    values = {}
    for name, value in rows:
        if not name or name in values:
            raise ValueError(f"Missing or duplicate {key}: {name}")
        values[name] = value
    return values


def package_inventory(path):
    def xml(archive, name):
        return SafeET.fromstring(archive.read(name))

    with ZipFile(path) as archive:
        names = archive.namelist()
        if len(set(names)) != len(names) or archive.testzip() is not None:
            raise ValueError("Invalid or duplicate package member")
        manifest = xml(archive, "solution.xml").find("SolutionManifest")
        if manifest is None or manifest.findtext("UniqueName") != SOLUTION:
            raise ValueError("Package has the wrong solution identity")
        version, managed = manifest.findtext("Version"), manifest.findtext("Managed")
        version_key(version)
        if managed not in {"0", "1"}:
            raise ValueError("Package management mode is missing")
        custom = xml(archive, "customizations.xml")

        def workflow(node):
            name = node.get("WorkflowId", "").strip("{}").lower()
            if not ENVIRONMENT_ID.fullmatch(name):
                raise ValueError("Workflow identity is invalid")
            if (node.findtext("StateCode"), node.findtext("StatusCode")) != ("0", "1"):
                raise ValueError("Package contains a workflow that is not Off")
            definition = read_member(archive, node.findtext("JsonFileName"))
            return name, {"definitionSha256": fingerprint(definition["properties"]["definition"]), "state": "Off"}

        flows = as_inventory(map(workflow, custom.findall("Workflows/Workflow")), "workflow")
        app_rows = (
            (node.findtext("Name"), hashlib.sha256(archive.read(node.findtext("DocumentUri").lstrip("/"))).hexdigest())
            for node in custom.findall("CanvasApps/CanvasApp")
        )
        apps = as_inventory(app_rows, "canvas app")
        reference_rows = (
            (node.get("connectionreferencelogicalname"), node.findtext("connectorid"))
            for node in custom.findall("connectionreferences/connectionreference")
        )
        references = as_inventory(reference_rows, "connection reference")
        definitions = sorted(
            Path(name).parent.name for name in names
            if name.startswith("environmentvariabledefinitions/") and name.endswith("/environmentvariabledefinition.xml")
        )
        if not flows or len(apps) != 2 or len(definitions) != len(set(definitions)):
            raise ValueError("Workforce workflow or Canvas component inventory is incomplete")
        return {
            "uniqueName": SOLUTION, "version": version, "managed": managed == "1",
            "flows": flows, "canvasApps": apps, "connectionReferences": references,
            "environmentDefinitions": definitions,
        }


def read_member(archive, name):
    return json.loads(archive.read(name.lstrip("/")))


def qualified_timestamp(value, now, label):
    stamp = datetime.fromisoformat(value)
    if stamp.tzinfo is None or stamp > now or now - stamp > MAX_EVIDENCE_AGE:
        raise ValueError(f"{label} is stale or has an invalid timestamp")
    return stamp


def evidence_hash(item):
    expected = item["sha256"]
    if not SHA256.fullmatch(expected) or digest(item["path"]) != expected:
        raise ValueError("Evidence file differs from its recorded fingerprint")
    return expected


def qualified_inputs(spec, now):
    package = spec["package"]
    inventory = package_inventory(package)
    package_sha = digest(package)
    package_version = inventory["version"]
    environment = spec["environment"]
    environment_id = spec["environmentId"]
    if environment not in ENVIRONMENTS or not ENVIRONMENT_ID.fullmatch(environment_id):
        raise ValueError("Expected the pinned developer or managed-test environment")
    if inventory["managed"] is not (environment == "managed-test"):
        raise ValueError("Solution package mode disagrees with the selected environment")
    if not COMMIT.fullmatch(spec["sourceCommit"]):
        raise ValueError("A full source commit is required")
    receipt = read(spec["installedReceipt"])
    qualified_timestamp(receipt["checkedAt"], now, "Installed-version receipt")
    if receipt.get("authenticatedVia") != "pac" or receipt.get("identityVerified") is not True:
        raise ValueError("Authenticated PAC version and identity readback is required")
    if (receipt["environment"], receipt["environmentId"]) != (environment, environment_id):
        raise ValueError("Installed-version receipt has a different environment")
    if receipt["packageSha256"] != package_sha or receipt["installedInventory"] != inventory:
        raise ValueError("Installed version or component inventory differs from the selected package")
    proof = receipt["evidence"]
    for name in ("identity", "solution", "componentParity", "flowStates"):
        evidence_hash(proof[name])
    identity = Path(proof["identity"]["path"]).read_text()
    if not re.search(rf"^\s*Environment ID:\s+{environment_id}\s*$", identity, re.IGNORECASE | re.MULTILINE):
        raise ValueError("PAC identity evidence has a different environment")
    solution_rows = Path(proof["solution"]["path"]).read_text().splitlines()
    mode = r"\bManaged\b" if inventory["managed"] else r"\bUnmanaged\b"
    if not any(SOLUTION in row and package_version in row and re.search(mode, row) for row in solution_rows):
        raise ValueError("PAC solution evidence does not corroborate the installed version and mode")
    if read(proof["componentParity"]["path"])["installedInventory"] != inventory:
        raise ValueError("Component parity evidence does not corroborate the installed inventory")
    states = Path(proof["flowStates"]["path"]).read_text().splitlines()
    if not all(any(uid in line.lower() and re.search(r"\bDraft\s+Draft\b", line) for line in states)
               for uid in inventory["flows"]):
        raise ValueError("PAC flow-state evidence does not confirm all packaged flows are Off")

    capture = read(spec["capture"])
    qualified_timestamp(capture["capturedAt"], now, "Walkthrough capture")
    if (
        capture["fictional"] is not True
        or capture["environmentId"] != environment_id
        or capture["packageSha256"] != package_sha
        or capture["componentFingerprint"] != fingerprint(inventory)
    ):
        raise ValueError("Capture does not belong to the verified fictional installation")
    sections = capture["sections"]
    as_inventory(((row["id"], row) for row in sections), "section identity")
    as_inventory(((" ".join(row["heading"].split()).casefold(), row) for row in sections), "section heading")
    if not sections:
        raise ValueError("Current walkthrough evidence is required")
    for row in sections:
        heading = row["heading"]
        if (
            not row["evidence"] or not row["body"].strip() or "\n" in heading
            or not heading.strip() or heading.startswith("#")
            or re.search(r"^\s*#{1,6}\s", row["body"], re.MULTILINE)
        ):
            raise ValueError("A walkthrough section lacks an observed result or valid heading")
        for proof_file in row["evidence"]:
            evidence_hash(proof_file)
        if app := row.get("publishedApp"):
            if (
                app["name"] not in inventory["canvasApps"]
                or not app["version"]
                or receipt["publishedApps"].get(app["name"]) != app["version"]
            ):
                raise ValueError("Walkthrough capture has a stale published app version")

    binding = {
        "solution": SOLUTION, "solutionVersion": package_version,
        "environment": environment, "environmentId": environment_id,
        "sourceCommit": spec["sourceCommit"], "componentFingerprint": fingerprint(inventory),
        "packageSha256": package_sha, "captureSha256": digest(spec["capture"]),
    }
    guide = capture.get("guide")
    if guide is not None:
        guide_navigation(guide, sections)
    return binding, sections, digest(spec["installedReceipt"]), guide


def guide_navigation(guide, sections):
    if not all(isinstance(guide.get(key), str) and guide[key].strip()
               for key in ("title", "duration", "referenceId")):
        raise ValueError("The guide needs a title, duration and reference section")
    intro = guide.get("opening")
    if not isinstance(intro, list) or not intro or any(
        not isinstance(line, str) or not line.strip() or line.lstrip().startswith("#") for line in intro
    ):
        raise ValueError("The guide needs an opening in plain text")
    if sections[-1]["id"] != guide["referenceId"] or len(sections) < 2:
        raise ValueError("Place the reference section at the end of the guide")
    chapters = []
    for row in sections[:-1]:
        label = row["heading"]
        anchor = re.sub(r"[^a-z0-9 -]", "", label.casefold()).replace(" ", "-").strip("-")
        chapters.append((label, anchor))
    as_inventory(((anchor, label) for label, anchor in chapters), "chapter anchor")
    return chapters


def render_storyline(title, release_heading, sections, guide):
    if guide is None:
        lines = [f"# {title}", "", f"## {release_heading}", ""]
        for row in sections:
            lines.extend([f"### {row['heading']}", "", row["body"].strip(), ""])
        return lines
    chapters = guide_navigation(guide, sections)
    lines = [f"# {guide['title']}", "", f"**{guide['duration']}**", ""]
    for paragraph in guide["opening"]:
        lines.extend([paragraph.strip(), ""])
    lines.extend(["## Jump to a chapter", ""])
    lines.extend(f"- [{label}](#{anchor})" for label, anchor in chapters)
    lines.append("")
    for row in sections:
        lines.extend([f"## {row['heading']}", "", row["body"].strip(), ""])
    lines.extend([release_heading, ""])
    return lines


def prepare(history, draft_root, spec, *, now=None):
    """Use the existing edition numbering while keeping the draft out of the published series."""
    now = now or datetime.now(UTC)
    binding, sections, receipt_sha, guide = qualified_inputs(spec, now)
    capture_material = [
        {**row, "evidence": [item["sha256"] for item in row["evidence"]]}
        for row in sections
    ]
    material = [{
        key: value for key, value in binding.items() if key != "captureSha256"
    }, capture_material]
    if guide is not None:
        material.append(guide)
    material_sha = fingerprint(material)
    with locked(draft_root):
        published = [(folder, read(folder / "manifest.json")) for folder in editions(history)]
        drafts = [(folder, read(folder / "manifest.json")) for folder in editions(draft_root)]
        previous = [m["solutionVersion"] for _, m in published + drafts if m.get("solutionVersion")]
        if previous and version_key(binding["solutionVersion"]) < max(map(version_key, previous)):
            raise ValueError("Selected package would regress the walkthrough's solution version")
        (reused,) = [draft for draft, data in drafts if data.get("fingerprint") == material_sha] or [None]
        latest_revision = max((int(folder.name[1:]) for folder, _ in published + drafts), default=0)
        if reused is not None:
            manifest = read(reused / "manifest.json")
            if manifest["walkthroughRevision"] < latest_revision:
                raise ValueError("A newer walkthrough revision already exists")
            if (
                manifest["status"] != "local draft"
                or set(manifest["artifacts"]) != {"Storyline.md", "presentation-headings.json"}
                or any(digest(reused / name) != expected for name, expected in manifest["artifacts"].items())
            ):
                raise ValueError("Saved walkthrough draft changed after qualification")
            return manifest
        revision = latest_revision + 1
        edition = f"v{revision:03d}"
        label = f"{ENVIRONMENTS[binding['environment']]} {binding['solutionVersion']}"
        base_title = guide["title"] if guide is not None else "JMO workforce walkthrough"
        title = f"{base_title} · {label} · Walkthrough rev {revision}"
        heading = f"{label} · Walkthrough rev {revision}"
        headings = [row["heading"] for row in sections]
        if heading.casefold() in {" ".join(name.split()).casefold() for name in headings}:
            raise ValueError("Capture repeats the generated release heading")
        metadata = {
            **binding, "edition": edition, "walkthroughRevision": revision, "title": title,
            "releaseHeading": heading, "sectionHeadings": headings,
        }
        if guide is not None:
            metadata["storyTitle"] = guide["title"]
        lines = render_storyline(title, heading, sections, guide)
        with tempfile.TemporaryDirectory(dir=draft_root) as tmp:
            stage = Path(tmp)
            (stage / "Storyline.md").write_text("\n".join(lines) + "\n")
            write_json(stage / "presentation-headings.json", metadata)
            manifest = {
                **metadata, "status": "local draft",
                "fingerprint": material_sha, "installedReceiptSha256": receipt_sha,
                "artifacts": {p.name: digest(p) for p in stage.iterdir()},
            }
            write_json(stage / "manifest.json", manifest)
            stage.rename(draft_root / edition)
        return manifest

"""Allocate and verify local editions of the JMO workforce walkthrough and its source documents."""

import argparse
import fcntl
import hashlib
import json
import os
import re
import shutil
import tempfile
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path
from urllib.parse import quote, unquote, urlsplit
from zipfile import ZipFile
from zoneinfo import ZoneInfo

DOCUMENTS = ("requirements", "design", "contracts", "plan")
EDITION = re.compile(r"^v(\d{3,})$")
DOC_HEADER = re.compile(r"^Edition (\d+)[^\n]*$", re.MULTILINE)
LINK = re.compile(
    r"(?P<open>\]\()(?P<dest><[^>\n]+>|[^)\s]+)(?=\))|"
    r"(?P<definition>^\[[^\]\n]+\]:\s*)(?P<ref><[^>\n]+>|[^\s]+)",
    re.MULTILINE,
)
QA = (
    "openXml",
    "allSlidesRendered",
    "nativePowerPoint",
    "navigation",
    "documents",
    "diagramParity",
    "traceability",
    "offReadback",
)
CHECK_LABELS = {
    "openXml": "Open XML package and relationships",
    "allSlidesRendered": "Rendered slides and visual inspection",
    "nativePowerPoint": "Opened in Microsoft PowerPoint",
    "navigation": "Section navigation and diagram links",
    "documents": "Four linked document editions",
    "diagramParity": "BPMN, Mermaid and packaged flow definitions",
    "traceability": "Requirements and design coverage",
    "offReadback": "Saved developer flow states",
}


def digest(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()


def read(path):
    return json.loads(Path(path).read_bytes())


def write_json(path, value):
    Path(path).write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n")


def path_for(root, name):
    name = Path(name)
    if name.is_absolute() or ".." in name.parts or not name.parts:
        raise ValueError(f"Invalid edition path {name}")
    return root / name


def material(spec):
    """Use content and relative exhibit names. Local staging paths and build clocks are immaterial."""
    if set(spec["documents"]) != set(DOCUMENTS) or set(spec["notes"]) != set(DOCUMENTS):
        raise ValueError("Expected requirements, design, contracts and plan")
    for name, rows in spec["coverage"].items():
        ids = [r["id"] for r in rows]
        if not ids or len(ids) != len(set(ids)):
            raise ValueError(f"Empty or duplicate coverage identity in {name}")
        if any(type(row.get("accepted")) is not bool or not row.get("evidence") for row in rows):
            raise ValueError(f"Missing evidence disposition in {name}")
    if not spec["coverage"]:
        raise ValueError("Coverage inventory is required")
    assets = {name: digest(path) for name, path in spec["assets"].items()}
    for name in assets:
        path_for(Path("."), name)
    result = {
        "sourceDocuments": {n: digest(p) for n, p in spec["documents"].items()},
        "notes": spec["notes"],
        "assets": assets,
        "coverage": spec["coverage"],
        "template": digest(spec["template"]),
        "templateCurrency": spec["templateCurrency"],
        "baseline": {n: digest(p) for n, p in spec["baseline"].items()},
        "tools": {n: digest(p) for n, p in spec["tools"].items()},
    }
    if spec.get("companions"):
        reserved = {f"documents/{name}.md" for name in DOCUMENTS}
        copies = {}
        for name, source in spec["companions"].items():
            dest = path_for(Path("."), name)
            if (
                dest.as_posix() != name
                or len(dest.parts) < 2
                or dest.parts[0] not in {"documents", "sway", "schedule"}
                or name in reserved
            ):
                raise ValueError(f"Invalid companion file path {name}")
            copies[name] = digest(source)
        result["companions"] = copies
    return result


@contextmanager
def locked(root):
    root.mkdir(mode=0o700, parents=True, exist_ok=True)
    with (root / ".edition.lock").open("a+b") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        yield


def editions(root):
    return (
        sorted(
            (p for p in root.iterdir() if p.is_dir() and EDITION.fullmatch(p.name)),
            key=lambda p: int(p.name[1:]),
        )
        if root.exists()
        else []
    )


def atomic_json(path, value):
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
        name = Path(tmp.name)
    try:
        write_json(name, value)
        os.replace(name, path)
    finally:
        name.unlink(missing_ok=True)


def initialise(root, spec):
    target = root / "v001"
    baseline = spec["baseline"]
    fingerprints = {name: digest(path) for name, path in baseline.items()}
    original = read(baseline["Walkthrough sources and verification.json"])["file"]
    if fingerprints.get(original["name"]) != original["sha256"]:
        raise ValueError("Original PowerPoint differs from its registered source receipt")
    if target.exists():
        if read(target / "manifest.json")["artifacts"] != fingerprints:
            raise ValueError("Registered baseline differs from supplied original")
        verify(target)
    else:
        with tempfile.TemporaryDirectory(dir=root) as tmp:
            stage = Path(tmp) / "v001"
            stage.mkdir()
            for name, source in baseline.items():
                shutil.copyfile(source, path_for(stage, name))
            write_json(
                stage / "manifest.json",
                {
                    "edition": "v001",
                    "status": "baseline",
                    "dateBasis": "Previously delivered walkthrough, catalogued as the baseline",
                    "source": baseline,
                    "artifacts": fingerprints,
                },
            )
            verify(stage)
            stage.rename(target)
    # An interruption can occur after the directory rename but before the pointer write.
    qualified = [
        d for d in editions(root) if read(d / "manifest.json")["status"] in ("verified", "baseline")
    ]
    newest = qualified[-1]
    pointer = {
        "edition": newest.name,
        "status": read(newest / "manifest.json")["status"],
        "manifestSha256": digest(newest / "manifest.json"),
    }
    latest = root / "latest.json"
    if not latest.exists() or read(latest) != pointer:
        verify(newest)
        atomic_json(latest, pointer)


def choose(root, fingerprint):
    dirs = editions(root)
    for d in dirs:
        if read(d / "manifest.json").get("fingerprint") == fingerprint:
            verify(d)
            return d, True
    return root / f"v{int(dirs[-1].name[1:]) + 1:03d}", False


def transfer_links(body, source, destinations, final):
    def substitute(match):
        prefix = match["open"] or match["definition"]
        url = (match["dest"] or match["ref"]).strip("<>")
        parts = urlsplit(url)
        if parts.scheme or parts.netloc or not parts.path:
            return match[0]
        original = (source.parent / unquote(parts.path)).resolve()
        target = destinations.get(original, original)
        rel = quote(os.path.relpath(target, final), safe="/._~-")
        return (
            prefix
            + rel
            + ("?" + parts.query if parts.query else "")
            + ("#" + parts.fragment if parts.fragment else "")
        )

    return LINK.sub(substitute, body)


def put_documents(spec, mat, stage, final, previous):
    here = stage / "documents"
    here.mkdir()
    targets = {Path(p).resolve(): final / "documents" / f"{n}.md" for n, p in spec["documents"].items()}
    result = {}
    for name in DOCUMENTS:
        source = Path(spec["documents"][name]).resolve()
        body = source.read_text()
        header = DOC_HEADER.search(body)
        if not header:
            raise ValueError(f"Missing source edition for {name}")
        note = spec["notes"][name]
        key = hashlib.sha256(canonical([mat["sourceDocuments"][name], note])).hexdigest()
        prior = previous.get(name, {})
        source_edition = int(header[1])
        if key == prior.get("key"):
            revision = prior["revision"]
        else:
            revision = max(source_edition, prior.get("revision", 0)) + 1
        body = transfer_links(body, source, targets, final / "documents")
        body = DOC_HEADER.sub(f"Edition {revision} · Document set {final.name}", body, count=1)
        header = DOC_HEADER.search(body)
        insert = "\n\n" + note + " [Edition evidence and capture register](../evidence.md)"
        body = body[: header.end()] + insert + body[header.end() :]
        (here / f"{name}.md").write_text(body)
        result[name] = {"revision": revision, "sourceRevision": source_edition, "key": key}
    return result


def verify(folder):
    manifest = read(folder / "manifest.json")
    if manifest["edition"] != folder.name:
        raise ValueError("Edition directory and manifest disagree")
    registered = set(manifest["artifacts"])
    office_locks = {
        path.with_name(f"~${path.name}").as_posix()
        for path in map(Path, registered)
        if path.suffix.lower() in {".pptx", ".docx"}
    }
    actual = {
        p.relative_to(folder).as_posix()
        for p in folder.rglob("*")
        if p.is_file() and p.name != ".DS_Store" and p.relative_to(folder).as_posix() not in office_locks
    }
    if actual != registered | {"manifest.json"}:
        raise ValueError("Edition contains unregistered or missing files")
    for name, expected in manifest["artifacts"].items():
        file = path_for(folder, name)
        if not file.is_file() or digest(file) != expected:
            raise ValueError(f"Edition file changed or missing: {name}")
    if manifest["status"] != "baseline":
        with ZipFile(folder / manifest["presentation"]) as deck:
            if deck.testzip() or "ppt/presentation.xml" not in deck.namelist():
                raise ValueError("Presentation package verification failed")
    return manifest


def coverage_text(edition, coverage, status, quality, currency):
    lines = [
        f"# JMO workforce evidence for {edition}",
        "",
        f"Edition status · {status}",
        "",
        f"CHHHS template currency · {currency}",
        "",
        f"[Open the annotated staff walkthrough](JMO%20workforce%20walkthrough%20{edition}.pptx)",
        "",
        " · ".join(f"[{n.title()}](documents/{n}.md)" for n in DOCUMENTS),
        "",
    ]
    for group, rows in coverage.items():
        lines += [f"## {group}", "", "| Asset | Evidence | Follow-up |", "| --- | --- | --- |"]
        for row in rows:
            title = row.get("title", row["id"])
            if row.get("sourceLink"):
                title = f"[{title}]({quote(row['sourceLink'], safe='/._~-')})"
            cells = [title, row["evidence"], row.get("followup", "")]
            lines.append(
                "| " + " | ".join(str(c).replace("|", r"\|").replace("\n", " ") for c in cells) + " |"
            )
        lines.append("")
    lines += ["## Verification", ""]
    for key in QA:
        lines.append(f"- {CHECK_LABELS[key]} · {quality['checks'][key]}")
    return "\n".join(lines) + "\n"


def publish(root, spec, expected, presentation, quality_path):
    mat = material(spec)
    fingerprint = hashlib.sha256(canonical(mat)).hexdigest()
    with locked(root):
        initialise(root, spec)
        folder, reuse = choose(root, fingerprint)
        if folder.name != expected:
            raise ValueError(f"Edition allocation changed. Use {folder.name} for these inputs")
        quality = read(quality_path)
        presentation_hash = digest(presentation)
        if quality["edition"] != expected or quality["presentationSha256"] != presentation_hash:
            raise ValueError("Quality receipt must match the exact presentation and edition")
        if "companions" in mat and quality.get("companionSha256") != mat["companions"]:
            raise ValueError("Quality receipt must match every saved companion file")
        if reuse:
            old = verify(folder)
            if old["artifacts"][old["presentation"]] != presentation_hash:
                raise ValueError(
                    "A changed presentation requires a revised material source for a new edition"
                )
            if (
                old["status"] == "review"
                and quality.get("checks") != read(folder / "quality.json")["checks"]
            ):
                raise ValueError(
                    "Revised quality evidence must be included in the source inputs for a new edition"
                )
            return old
        if set(quality["checks"]) != set(QA) or any(
            v not in ("pass", "pending", "failed") for v in quality["checks"].values()
        ):
            raise ValueError("Incomplete quality receipt")
        complete = all(r["accepted"] is True for rows in spec["coverage"].values() for r in rows)
        status = (
            "verified" if complete and all(v == "pass" for v in quality["checks"].values()) else "review"
        )
        previous = read(editions(root)[-1] / "manifest.json").get("documents", {})
        clock = datetime.now(ZoneInfo("Australia/Brisbane")).isoformat(timespec="seconds")
        with tempfile.TemporaryDirectory(dir=root) as tmp:
            stage = Path(tmp) / expected
            stage.mkdir()
            title = f"JMO workforce walkthrough {expected}.pptx"
            shutil.copyfile(presentation, stage / title)
            shutil.copyfile(quality_path, stage / "quality.json")
            for name, attachment in quality.get("supportingFiles", {}).items():
                target = path_for(stage / "verification", name)
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(attachment["path"], target)
                if digest(target) != attachment["sha256"]:
                    raise ValueError(f"Verification file changed: {name}")
            for dest, source in spec["assets"].items():
                out = path_for(stage / "sources", dest)
                out.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(source, out)
                if digest(out) != mat["assets"][dest]:
                    raise ValueError(f"Source changed during build: {dest}")
            docs = put_documents(spec, mat, stage, folder, previous)
            for name, source in spec.get("companions", {}).items():
                out = path_for(stage, name)
                out.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(source, out)
                if digest(out) != mat["companions"][name]:
                    raise ValueError(f"Companion file changed during build: {name}")
            if quality["checks"]["documents"] == "pass":
                saved = {n: digest(stage / "documents" / f"{n}.md") for n in DOCUMENTS}
                if quality.get("documentSha256") != saved:
                    raise ValueError("Document checks must match all four saved document editions")
            if material(spec) != mat:
                raise ValueError("Source changed during build. Prepare the new edition again")
            (stage / "evidence.md").write_text(
                coverage_text(expected, spec["coverage"], status, quality, spec["templateCurrency"])
            )
            write_json(stage / "inputs.json", mat)
            files = {
                p.relative_to(stage).as_posix(): digest(p) for p in sorted(stage.rglob("*")) if p.is_file()
            }
            result = {
                "edition": expected,
                "status": status,
                "cataloguedBrisbane": clock,
                "dateBasis": "Local document-set build",
                "presentation": title,
                "fingerprint": fingerprint,
                "documents": docs,
                "artifacts": files,
            }
            write_json(stage / "manifest.json", result)
            verify(stage)
            stage.rename(folder)
        if status == "verified":
            atomic_json(
                root / "latest.json",
                {"edition": expected, "status": status, "manifestSha256": digest(folder / "manifest.json")},
            )
        return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    for verb in ("plan", "build"):
        p = sub.add_parser(verb)
        p.add_argument("--root", type=Path, required=True)
        p.add_argument("--inputs", type=Path, required=True)
        if verb == "build":
            p.add_argument("--edition", required=True)
            p.add_argument("--presentation", type=Path, required=True)
            p.add_argument("--quality", type=Path, required=True)
    sub.add_parser("verify").add_argument("folder", type=Path)
    deployment = sub.add_parser("prepare-release", help="Generate release-labelled Storyline and presentation headings")
    deployment.add_argument("--history", type=Path, required=True)
    deployment.add_argument("--drafts", type=Path, required=True)
    deployment.add_argument("--inputs", type=Path, required=True)
    args = parser.parse_args()
    if args.action == "prepare-release":
        from walkthrough_release import prepare

        result = prepare(args.history.resolve(), args.drafts.resolve(), read(args.inputs))
    elif args.action == "verify":
        result = verify(args.folder)
    elif args.action == "build":
        result = publish(
            args.root.resolve(), read(args.inputs), args.edition, args.presentation, args.quality
        )
    else:
        spec = read(args.inputs)
        signature = hashlib.sha256(canonical(material(spec))).hexdigest()
        with locked(args.root):
            initialise(args.root, spec)
            chosen, reused = choose(args.root, signature)
        result = {"edition": chosen.name, "reused": reused, "fingerprint": signature}
    print(
        json.dumps({k: v for k, v in result.items() if k in ("edition", "status", "fingerprint", "reused")})
    )


if __name__ == "__main__":
    main()

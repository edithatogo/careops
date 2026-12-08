# SPDX-License-Identifier: Apache-2.0
"""Trusted event collection, isolated agent execution, and constrained result publication."""
from __future__ import annotations

import argparse
import base64
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

from local_ai_pr_ops import review
from local_llm_runner import LocalAIError, LocalModel, extract_asset, read_manifest
from repair_ci import extract_failure, generate_repair, static_validate
from repo_audit import scan, summarize
from resolve_conflicts import ResolutionError, model_generator, resolve_worktree
from sync_docs import draft_notes, drift
from triage_issue import CATEGORIES, PRIORITIES, triage

ROOT = Path(__file__).resolve().parents[1]
REPO = "edithatogo/careops"
SHA = re.compile(r"[a-f0-9]{40}\Z")
SAFE_PATH = re.compile(r"[A-Za-z0-9_./-]{1,220}\Z")
CI_NAMES = {"Security and fuzzing", "Validate portfolio", "Harness gate", "Delivery policy"}
LABELS = CATEGORIES | PRIORITIES | {"needs-info"}
MARK = "<!-- careops-local-ai-maintenance:v1 -->"
DIGEST_TITLE = "Weekly Maintenance & Hygiene Digest"


def store(path: Path, value: Any) -> None:
    path.write_text(json.dumps(value, ensure_ascii=True), encoding="utf-8")


def load(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def bounded(command: list[str], limit: int = 1_000_000, *,
            env: dict[str, str] | None = None) -> str:
    # Allow only the two expected executables and bound stdout before buffering.
    if command[:1] == ["git"]:
        child = subprocess.Popen(["git", *command[1:]], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, env=env)
    elif command[:1] == ["gh"]:
        child = subprocess.Popen(["gh", *command[1:]], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, env=env)
    else:
        raise LocalAIError("Unsupported metadata command")
    with child as process:
        assert process.stdout is not None
        try:
            result = subprocess.run(["head", "-c", str(limit + 1)], stdin=process.stdout,
                                    capture_output=True, timeout=35, env=env)
            if len(result.stdout) > limit:
                raise LocalAIError("Input exceeds collection budget")
            if process.wait(timeout=5) or result.returncode:
                raise LocalAIError("Metadata collection failed")
            return result.stdout.decode("utf-8")
        finally:
            if process.poll() is None:
                process.kill()


def api(path: str, method: str = "GET", data: object | None = None) -> Any:
    args = ["api", "--method", method, f"repos/{REPO}/{path}"]
    if data is None:
        return json.loads(bounded(["gh", *args]))
    result = subprocess.run(["gh", *args, "--input", "-"], input=json.dumps(data), text=True,
                            capture_output=True, timeout=30)
    if result.returncode:
        raise LocalAIError("GitHub mutation refused")
    return json.loads(result.stdout)


def number(value: object) -> int:
    if type(value) is not int or value <= 0:
        raise LocalAIError("Invalid issue/PR identity")
    return value


def commit(value: object) -> str:
    if not isinstance(value, str) or not SHA.fullmatch(value):
        raise LocalAIError("Invalid commit identity")
    return value


def safe_path(value: object) -> str:
    if (not isinstance(value, str) or not SAFE_PATH.fullmatch(value) or value.startswith("/")
            or ".." in Path(value).parts):
        raise LocalAIError("Unsupported source path")
    return value


def source_at(path: str, revision: str) -> str:
    item = api(f"contents/{safe_path(path)}?ref={commit(revision)}")
    if item.get("type") != "file" or item.get("encoding") != "base64" or item.get("size", 100001) > 100000:
        raise LocalAIError("Unsupported source object")
    return base64.b64decode(item["content"]).decode("utf-8")


def pr_identity(n: int) -> dict[str, Any]:
    pr = api(f"pulls/{n}")
    if pr.get("state") != "open" or pr["base"]["ref"] != "main" or pr["base"]["repo"]["full_name"] != REPO:
        raise LocalAIError("Only open PRs targeting canonical main are supported")
    return {"number": n, "head": commit(pr["head"]["sha"]), "base": commit(pr["base"]["sha"]),
            "head_repo": pr["head"]["repo"]["full_name"], "files": pr.get("changed_files", 0)}


def exact_head(data: dict[str, Any]) -> None:
    if "head" in data:
        current = pr_identity(number(data["number"]))
        if current["head"] != data["head"] or current["base"] != data["base"]:
            raise LocalAIError("PR head/base changed during analysis")


def git(root: Path, *args: str, env: dict[str, str] | None = None) -> str:
    return bounded(["git", "-C", str(root), *args], 300_000, env=env)


def checkout_environment() -> dict[str, str]:
    """Exclude workflow tokens and runner command files from source operations."""
    allowed = ("PATH", "HOME", "TMPDIR", "TMP", "TEMP", "LANG", "LC_ALL", "LC_CTYPE",
               "SYSTEMROOT", "WINDIR")
    return {name: os.environ[name] for name in allowed if name in os.environ}


def prepare_merge(pr: dict[str, Any], work: Path) -> bool:
    if pr.get("head_repo") != REPO:
        raise LocalAIError("Conflict preparation requires a same-repository PR")
    target = work / "merge"
    target.mkdir()
    git(target, "init", "--quiet")
    # Scope the installed gh credential helper to this one fetch; never persist it.
    git(target, "-c", "credential.helper=", "-c",
        "credential.https://github.com.helper=!gh auth git-credential",
        "fetch", "--no-tags", "https://github.com/edithatogo/careops.git",
        pr["base"], f'refs/pull/{pr["number"]}/head:refs/heads/candidate')
    if git(target, "rev-parse", "refs/heads/candidate").strip() != pr["head"]:
        raise LocalAIError("PR ref changed")
    environment = checkout_environment()
    git(target, "checkout", "--quiet", "--detach", pr["head"], env=environment)
    result = subprocess.run(
        ["git", "-C", str(target), "-c", "user.name=CareOps analysis",
         "-c", "user.email=local-ai@invalid.example", "-c", "merge.conflictStyle=diff3",
         "merge", "--no-commit", "--no-ff", pr["base"]],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=45, env=environment)
    unmerged = git(target, "diff", "--name-only", "--diff-filter=U", env=environment)
    if result.returncode and not unmerged:
        raise LocalAIError("Merge failed without supported unmerged files")
    return bool(unmerged)


def failed_run(event: dict[str, Any], pr: dict[str, Any]) -> dict[str, Any]:
    if "workflow_run" in event:
        run = event["workflow_run"]
    else:
        runs = api(f'actions/runs?head_sha={pr["head"]}&event=pull_request&status=failure&per_page=20')
        eligible = [x for x in runs["workflow_runs"] if x.get("name") in CI_NAMES]
        if not eligible:
            raise LocalAIError("No eligible failed CI run")
        run = eligible[0]
    if (run.get("head_sha") != pr["head"] or run.get("event") != "pull_request"
            or run.get("conclusion") != "failure" or run.get("name") not in CI_NAMES):
        raise LocalAIError("Failed CI run is not bound to the selected PR head")
    jobs = api(f'actions/runs/{number(run["id"])}/jobs?filter=latest&per_page=50')
    failed = [x for x in jobs["jobs"] if x.get("conclusion") == "failure"]
    if len(failed) != 1 or jobs.get("total_count", 0) > 50:
        raise LocalAIError("Multiple, missing or incomplete failed-job identities")
    trace = bounded(["gh", "api", f'repos/{REPO}/actions/jobs/{number(failed[0]["id"])}/logs'], 300_000)
    identity = extract_failure(trace)
    if identity is None:
        raise LocalAIError("No single supported static diagnostic; human review")
    identity["source"] = source_at(identity["path"], pr["head"])
    return identity


def collect(mode: str, event: dict[str, Any], event_name: str, work: Path) -> dict[str, Any]:
    if event.get("repository", {}).get("full_name") != REPO:
        raise LocalAIError("Canonical repository required")
    data: dict[str, Any] = {"mode": mode, "event": event_name}
    if mode == "triage":
        n = number(event["issue"]["number"])
        item = api(f"issues/{n}")
        if "pull_request" in item or item["state"] != "open":
            raise LocalAIError("Issue is not open")
        data.update(number=n, title=item["title"], body=item.get("body") or "",
                    recent=api("issues?state=open&sort=updated&per_page=50"))
        return data
    if mode == "audit":
        return data
    if mode == "docs" and event_name == "push":
        tag = str(event["ref"]).removeprefix("refs/tags/")
        if not re.fullmatch(r"v[A-Za-z0-9._-]{1,60}", tag):
            raise LocalAIError("Invalid release tag")
        tag_ref = f"refs/tags/{tag}"
        tag_object = commit(git(ROOT, "rev-parse", tag_ref).strip())
        if tag_object != commit(event["after"]):
            raise LocalAIError("Tag event identity does not match the tag ref")
        tip = commit(git(ROOT, "rev-parse", f"{tag_object}^{{commit}}").strip())
        git(ROOT, "merge-base", "--is-ancestor", tip, "HEAD")
        try:
            previous = git(ROOT, "describe", "--tags", "--abbrev=0", f"{tip}^").strip()
            old = commit(git(ROOT, "rev-parse", f"{previous}^{{commit}}").strip())
            range_ = f"{old}..{tip}"
        except LocalAIError:
            range_ = tip
        data.update(tag=tag, head_tag=tip, items=git(ROOT, "log", "--format=%s", "--max-count=30", range_).splitlines())
        return data
    if event_name == "workflow_dispatch":
        if mode not in {"pr", "repair"} or event.get("ref") not in {"main", "refs/heads/main"}:
            raise LocalAIError("Manual analysis requires canonical main")
        inputs = event.get("inputs")
        if not isinstance(inputs, dict):
            raise LocalAIError("Missing explicit dispatch input")
        raw = inputs.get("pr_number")
        if not isinstance(raw, str) or not re.fullmatch(r"[1-9][0-9]{0,9}", raw):
            raise LocalAIError("Invalid manual PR identity")
        n = number(int(raw))
        selected = inputs.get("command") if mode == "pr" else "fix-ci"
        if selected not in ({"review", "improve", "resolve-conflicts"} if mode == "pr" else {"fix-ci"}):
            raise LocalAIError("Unsupported dispatch command")
        data["command"] = selected
    elif event_name == "issue_comment":
        comment = event["comment"]
        allowed = {"pr": {"/review", "/improve", "/resolve-conflicts"}, "repair": {"/fix-ci"}}
        if comment["author_association"] != "OWNER" or comment["body"].strip() not in allowed.get(mode, set()):
            raise LocalAIError("Unapproved comment command")
        n = number(event["issue"]["number"])
        data["command"] = comment["body"].strip()[1:]
    elif event_name == "workflow_run":
        head_repository = event["workflow_run"].get("head_repository")
        if not isinstance(head_repository, dict) or head_repository.get("full_name") != REPO:
            raise LocalAIError("Only same-repository workflow runs are supported")
        associated = event["workflow_run"].get("pull_requests", [])
        if len(associated) != 1:
            raise LocalAIError("Failed run lacks one unambiguous associated PR")
        n = number(associated[0]["number"])
    elif event_name == "pull_request":
        n = number(event["pull_request"]["number"])
        data["command"] = "describe" if event.get("action") == "opened" else "review"
    else:
        raise LocalAIError("Unsupported event")
    pr = pr_identity(n)
    if pr["head_repo"] != REPO:
        raise LocalAIError("Only same-repository pull requests are supported")
    if event_name == "pull_request" and (pr["head"] != commit(event["pull_request"]["head"]["sha"])
                                        or pr["base"] != commit(event["pull_request"]["base"]["sha"])):
        raise LocalAIError("Stale PR event")
    data.update(pr)
    if mode == "repair":
        data["failure"] = failed_run(event, pr)
    elif mode == "pr" and data.get("command") == "resolve-conflicts":
        data["conflicted"] = prepare_merge(pr, work)
    else:
        if not 1 <= pr["files"] <= 50:
            raise LocalAIError("PR file inventory exceeds candidate scope")
        changes = api(f"pulls/{n}/files?per_page=50")
        if len(changes) != pr["files"]:
            raise LocalAIError("Incomplete PR file inventory")
        if mode == "docs":
            for item in changes:
                path = safe_path(item["filename"])
                if path.endswith(".py") and item.get("status") == "modified":
                    try:
                        item["before"] = source_at(path, pr["base"])
                        item["after"] = source_at(path, pr["head"])
                    except LocalAIError:
                        pass
            data["items"] = drift(changes)
        else:
            parts: list[str] = []
            for item in changes:
                path = safe_path(item["filename"])
                patch = item.get("patch")
                if not isinstance(patch, str) or item.get("status") not in {"modified", "added", "removed"}:
                    raise LocalAIError("Unsupported or missing diff")
                a = "/dev/null" if item["status"] == "added" else f"a/{path}"
                b = "/dev/null" if item["status"] == "removed" else f"b/{path}"
                parts.append(f"diff --git a/{path} b/{path}\n--- {a}\n+++ {b}\n{patch}\n")
            data["diff"] = "".join(parts)
    exact_head(data)
    return data


def deterministic(data: dict[str, Any], work: Path, gitleaks: Path | None) -> dict[str, Any]:
    mode = data["mode"]
    if mode == "triage":
        return {"needs_model": True, "role": "fast",
                "triage": triage(data["title"], data["body"], data["recent"], data["number"])}
    if mode == "docs":
        items = data.get("items", [])
        return {"needs_model": bool(items), "role": "fast", "notes": items}
    if mode == "audit":
        if gitleaks is None:
            raise LocalAIError("Verified Gitleaks executable required")
        findings, statuses = scan(ROOT, gitleaks)
        data.update(findings=findings, statuses=statuses)
        return {"needs_model": bool(findings), "role": "reasoning", "audit": summarize(findings, statuses)}
    if mode == "repair":
        failure = data["failure"]
        original = static_validate(Path(failure["path"]), failure["source"], rule=failure["rule"])
        if original is None or failure["rule"] not in original:
            raise LocalAIError("Original static failure not reproduced")
        return {"needs_model": True, "role": "reasoning"}
    if mode == "pr" and data["command"] == "resolve-conflicts":
        if not data["conflicted"]:
            return {"needs_model": False, "notes": ["No merge conflicts at the selected revisions."]}
        try:
            result = resolve_worktree(work / "merge", None,
                                      lambda p, s: static_validate(p, s, strict=True), False)
            return {"needs_model": False, "resolved": result}
        except ResolutionError:
            return {"needs_model": True, "role": "reasoning"}
    if mode == "pr" and len(data["diff"].encode()) <= 8000:
        return {"needs_model": True, "role": "fast" if data["command"] == "describe" else "reasoning"}
    raise LocalAIError("Unsupported or oversized request")


def inference(data: dict[str, Any], work: Path, model: LocalModel, cli: Path | None) -> dict[str, Any]:
    mode = data.get("mode")
    if mode == "triage":
        return {"triage": triage(data["title"], data["body"], data["recent"], data["number"], model)}
    if mode == "docs":
        return {"notes": draft_notes(data["items"], model)}
    if mode == "audit":
        return {"audit": summarize(data["findings"], data["statuses"], model)}
    if mode == "repair":
        return {"patch": generate_repair(data["failure"], model)}
    command = data.get("command")
    if mode != "pr" or not isinstance(command, str) or command not in {
        "describe", "review", "improve", "resolve-conflicts"
    }:
        raise LocalAIError("Unsupported inference mode or command")
    if command == "resolve-conflicts":
        return {"resolved": resolve_worktree(work / "merge", model_generator(model),
                         lambda p, s: static_validate(p, s, strict=True), False)}
    if cli is None:
        raise LocalAIError("Qualified PR-Agent executable required")
    return {"review": review(data["diff"], command, ROOT, cli, work / "review")}


def upsert_comment(n: int, body: str) -> None:
    comments = api(f"issues/{n}/comments?per_page=100")
    old = [x for x in comments if x.get("user", {}).get("login") == "github-actions[bot]"
           and str(x.get("body", "")).startswith(MARK)]
    if len(old) > 1 or len(comments) == 100:
        raise LocalAIError("Comment identity ambiguous")
    if old:
        api(f'issues/comments/{number(old[0]["id"])}', "PATCH", {"body": body})
    else:
        api(f"issues/{n}/comments", "POST", {"body": body})


def report(data: dict[str, Any], result: dict[str, Any], publish: bool) -> str:
    mode = data["mode"]
    exact_head(data)
    if mode == "triage":
        item = api(f'issues/{number(data["number"])}')
        if item.get("state") != "open":
            raise LocalAIError("Issue closed during analysis")
        t = result["triage"]
        labels = [x for x in t["labels"] if isinstance(x, str) and x in LABELS]
        existing = {x["name"] for x in item.get("labels", [])}
        if existing & CATEGORIES:
            labels = [x for x in labels if x not in CATEGORIES]
        if existing & PRIORITIES:
            labels = [x for x in labels if x not in PRIORITIES]
        valid = {"reproduction steps", "expected behaviour", "actual behaviour", "environment/version"}
        missing = [x for x in t["missing"] if isinstance(x, str) and x in valid]
        duplicates = [number(x) for x in t["duplicates"] if type(x) is int and x != data["number"]][:3]
        body = MARK + "\n### Local issue triage (advisory)\n"
        if missing:
            body += "\nPlease provide:\n" + "\n".join("- [ ] " + x for x in missing)
        else:
            body += "\nNo missing readiness headings detected; human review remains necessary."
        if duplicates:
            body += "\n\nPotential duplicates (not confirmed): " + ", ".join(f"#{x}" for x in duplicates)
        if publish:
            catalog = {x["name"] for x in api("labels?per_page=100")}
            for label in labels:
                if label not in catalog:
                    api("labels", "POST", {"name": label, "color": "ededed",
                                           "description": "CareOps maintenance classification"})
            if labels:
                api(f'issues/{data["number"]}/labels', "POST", {"labels": labels})
            upsert_comment(data["number"], body)
        assert isinstance(body, str)
        return body
    if mode == "audit":
        a = result["audit"]
        body = MARK + "\n### Weekly local scanner digest\n"
        body += "\n".join(f"- {k}: {v}" for k, v in a["statuses"].items())
        body += f'\n\n{a["total"]} recorded findings; {a["distinct_rules"]} distinct rule identities.'
        for finding in a["findings"]:
            body += f'\n- {finding["id"]}: {finding["count"]} — inspect the corresponding scanner locally.'
        body += "\n\nThis metadata-only audit is not a substitute for required security gates or dependency review."
        if publish:
            issues = api("issues?state=open&per_page=100")
            matching = [x for x in issues if x.get("title") == DIGEST_TITLE and "pull_request" not in x]
            if len(issues) == 100 or len(matching) > 1 or (matching and
                    matching[0].get("user", {}).get("login") != "github-actions[bot]"):
                raise LocalAIError("Digest identity ambiguous")
            if matching:
                api(f'issues/{number(matching[0]["number"])}', "PATCH", {"body": body})
            else:
                api("issues", "POST", {"title": DIGEST_TITLE, "body": body})
        return body
    # Public CI is a publication boundary. Do not emit raw candidate content.
    from hashlib import sha256

    kind = next((key for key in ("patch", "resolved", "review", "notes") if key in result), None)
    if kind is None:
        return "### Local advisory candidate unavailable; human review required."
    encoded = json.dumps(result[kind], sort_keys=True, ensure_ascii=True).encode("utf-8")
    return ("### Local advisory candidate (not merged or approved)\n\n"
            f"- Result category: {kind}\n- Candidate digest: {sha256(encoded).hexdigest()}\n"
            "- Content retained only in the disposable runner; no patch publication.")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("phase", choices=["collect", "deterministic", "infer", "report", "tools"])
    parser.add_argument("--mode", choices=["pr", "triage", "repair", "docs", "audit"])
    parser.add_argument("--work", type=Path, required=True)
    parser.add_argument("--server", type=Path)
    parser.add_argument("--weights", type=Path)
    parser.add_argument("--cli", type=Path)
    parser.add_argument("--gitleaks", type=Path)
    parser.add_argument("--publish", action="store_true")
    parser.add_argument("--tool", choices=["ty", "uv", "gitleaks"])
    args = parser.parse_args()
    args.work.mkdir(parents=True, exist_ok=True)
    data_path, result_path = args.work / "input.json", args.work / "result.json"
    try:
        if args.phase == "tools":
            entry = ({"url": "https://github.com/gitleaks/gitleaks/releases/download/v8.30.1/gitleaks_8.30.1_linux_x64.tar.gz",
                      "sha256": "551f6fc83ea457d62a0d98237cbad105af8d557003051f41f3e7ca7b3f2470eb"}
                     if args.tool == "gitleaks" else read_manifest()[args.tool])
            print(extract_asset(entry, args.work / str(args.tool), str(args.tool)))
        elif args.phase == "collect":
            store(data_path, collect(str(args.mode), load(Path(os.environ["GITHUB_EVENT_PATH"])),
                                     os.environ["GITHUB_EVENT_NAME"], args.work))
        elif args.phase == "deterministic":
            data = load(data_path)
            result = deterministic(data, args.work, args.gitleaks)
            store(data_path, data)
            store(result_path, result)
        elif args.phase == "infer":
            if not args.server or not args.weights:
                raise LocalAIError("Missing verified runtime")
            data = load(data_path)
            with LocalModel(args.server, args.weights, deadline_seconds=360) as model:
                result = inference(data, args.work, model, args.cli)
            store(result_path, result)
        else:
            result = report(load(data_path), load(result_path), args.publish)
            with Path(os.environ["GITHUB_STEP_SUMMARY"]).open("a", encoding="utf-8") as stream:
                stream.write(result + "\n")
    except (LocalAIError, OSError, ValueError, KeyError, subprocess.SubprocessError):
        # Do not emit raw event data, trace, model text, or exception messages to logs.
        sys.exit("Local AI candidate unavailable or unvalidated; human review required.")


if __name__ == "__main__":
    main()

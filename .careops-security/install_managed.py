# Copyright (c) 2026 CareOps contributors.
# SPDX-License-Identifier: Apache-2.0
"""Add reviewed guards to the actual installed managed hook; never replace its chain."""

import fcntl
import hashlib
import json
import os
import re
import shlex
import subprocess
import sys
import tempfile
from pathlib import Path

FILES = (
    "pre_push.py",
    "presidio_scan.py",
    "presidio-policy.json",
    "destination-policy.json",
    "presidio-reviewed-findings.json",
    "presidio-reviewed-costing.json",
    "presidio-reviewed-decisions.json",
    "presidio-reviewed-rims.json",
    "presidio-reviewed-observatory.json",
    "presidio-reviewed-registry.json",
    "presidio-rejected-source.json",
    "redact_legacy.py",
    "gitleaks-reviewed.ignore",
    "gitleaks_staged.py",
    "gitleaks-reviewed-staged.json",
)

DISPATCHER_BASELINE_SHA256 = "d0d7a088487fd803bf4b0486d9d43c79a8ad2da7fe8cff47b40131c1fe0660af"
STAGED_SCAN_LINE = b"        failed|=bool(run([*gitleaks,'--pre-commit','--staged'],env=env))\n"


def render_dispatcher(original: bytes, guards: dict) -> bytes:
    """Change only the staged scan; leave prior hooks and history scans intact."""
    if original.count(STAGED_SCAN_LINE) != 1:
        raise ValueError("unrecognised_dispatcher")
    replacement = (
        "        staged_guards = " + repr(dict(sorted(guards.items()))) + "\n"
        "        staged_guard = staged_guards.get(str(root))\n"
        "        if staged_guard is None:\n"
        "    " + STAGED_SCAN_LINE.decode()
        + "        else:\n"
        "            for selected, digest in ((staged_guard[0],staged_guard[2]),(staged_guard[1],staged_guard[3])):\n"
        "                p=Path(selected)\n"
        "                if p.is_symlink() or not p.is_file() or __import__('hashlib').sha256(p.read_bytes()).hexdigest()!=digest:\n"
        "                    raise SystemExit('Staged secret review guard is unavailable or changed.')\n"
        "            failed|=bool(run([sys.executable,'-I',staged_guard[0],'--reviews',staged_guard[1],'--require-staged-control'],env=env))\n"
    ).encode()
    result = original.replace(STAGED_SCAN_LINE, replacement)
    compile(result, "<managed-dispatcher>", "exec")
    return result


def checked_staged_guards(guards, registry, bundle):
    """Retain only registered checkouts and verified installed guard snapshots."""
    if not isinstance(guards, dict):
        raise TypeError("invalid_staged_guard_registry")
    for checkout, values in guards.items():
        if checkout not in registry["checkouts"] or not isinstance(values, list) or len(values) != 4:
            raise ValueError("invalid_staged_guard_checkout")
        helper, reviews, helper_sha, reviews_sha = values
        helper, reviews = Path(helper), Path(reviews)
        if (helper.parent != reviews.parent or helper.name != "gitleaks_staged.py"
                or reviews.name != "gitleaks-reviewed-staged.json"
                or helper.parent.parent != bundle / "presidio-guards" or helper.parent.is_symlink()
                or not re.fullmatch(r"[a-f0-9]{64}", helper.parent.name)):
            raise ValueError("invalid_staged_guard_path")
        for path, expected in ((helper, helper_sha), (reviews, reviews_sha)):
            if (not isinstance(expected, str) or not re.fullmatch(r"[a-f0-9]{64}", expected)
                    or path.is_symlink() or not path.is_file()
                    or hashlib.sha256(path.read_bytes()).hexdigest() != expected):
                raise ValueError("staged_guard_changed")


def validated_gitleaks_reviews(previous: bytes, proposed: bytes, read_blob) -> None:
    """Admit only additive, exact historical fingerprints; preserve prior bytes."""
    if not proposed.startswith(previous) or (previous and not previous.endswith(b"\n") and proposed != previous):
        raise ValueError("legacy_reviews_not_additive")
    seen = set()
    fingerprint = re.compile(r"([a-f0-9]{40}):([^:\r\n]+):([A-Za-z0-9._-]+):([1-9][0-9]*)")
    for line in proposed.decode("utf-8").splitlines():
        if not line or line.startswith("#"):
            continue
        match = fingerprint.fullmatch(line)
        if not match:
            raise ValueError("invalid_legacy_review")
        path = Path(match.group(2))
        if path.is_absolute() or ".." in path.parts or any(x in match.group(2) for x in "*?[]\\"):
            raise ValueError("invalid_legacy_review_path")
        if line in seen:
            raise ValueError("duplicate_legacy_review")
        seen.add(line)
    addition = proposed[len(previous):].decode("utf-8")
    if addition and not re.search(r"(?m)^# .*reviewer:\s*\S+", addition):
        raise ValueError("legacy_reviewer_missing")
    pending = None
    for line in addition.splitlines():
        if not line:
            continue
        if line.startswith("# Exact blob SHA-256 "):
            if pending is not None:
                raise ValueError("legacy_review_without_fingerprint")
            match = re.fullmatch(r"# Exact blob SHA-256 ([a-f0-9]{64});\s*(\S.*)", line)
            if not match:
                raise ValueError("legacy_review_reason_missing")
            pending = match.group(1)
        elif line.startswith("#"):
            if pending is not None:
                raise ValueError("legacy_review_without_fingerprint")
        else:
            match = fingerprint.fullmatch(line)
            if pending is None or match is None:
                raise ValueError("legacy_review_binding_missing")
            if hashlib.sha256(read_blob(match.group(1), match.group(2))).hexdigest() != pending:
                raise ValueError("legacy_review_blob_changed")
            pending = None
    if pending is not None:
        raise ValueError("legacy_review_without_fingerprint")


def temporary_bytes(directory: Path, prefix: str, data: bytes, mode: int) -> Path:
    """Prepare an atomic replacement in the destination directory."""
    fd, name = tempfile.mkstemp(prefix=prefix, dir=directory)
    path = Path(name)
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        path.chmod(mode)
        return path
    except Exception:
        path.unlink(missing_ok=True)
        raise


def restore_bytes(path: Path, previous: bytes, mode: int) -> None:
    temporary = temporary_bytes(path.parent, ".presidio-restore-", previous, mode)
    try:
        os.replace(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)


def still_matches(path: Path, expected: bytes) -> bool:
    try:
        return not path.is_symlink() and path.read_bytes() == expected
    except OSError:
        return False


def destination_visibility(payload: dict[str, bytes]) -> str:
    """Validate captured bytes before writing snapshots or hook state."""
    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError("duplicate_destination_member")
            result[key] = value
        return result

    detector = json.loads(payload["presidio-policy.json"])
    policy = json.loads(payload["destination-policy.json"], object_pairs_hook=unique)
    if (
        not isinstance(policy, dict)
        or set(policy) != {"schemaVersion", "repository", "host", "requiredVisibility"}
        or type(policy["schemaVersion"]) is not int
        or policy["schemaVersion"] != 1
        or policy["repository"] != detector["repository"]
        or policy["host"] != detector["host"]
        or policy["host"] != "github.com"
        or policy["requiredVisibility"] not in ("PRIVATE", "PUBLIC")
    ):
        raise ValueError("invalid_destination_policy")
    return policy["requiredVisibility"]


def main(enable_staged_reviews=False):
    root = Path(
        subprocess.check_output(
            ["git", "rev-parse", "--show-toplevel"], text=True
        ).strip()
    ).resolve()
    common = Path(
        subprocess.check_output(
            ["git", "rev-parse", "--path-format=absolute", "--git-common-dir"],
            text=True,
        ).strip()
    )
    bundle, source = common / "careops-privacy-hooks-v1", root / ".careops-security"
    if any(
        path.is_symlink()
        for path in [
            bundle,
            bundle / "hooks",
            bundle / "presidio-guards",
            bundle / "presidio-hook-installation.json",
            bundle / "presidio-install.lock",
            bundle / "gitleaks-reviewed.ignore",
            bundle / "dispatch.py",
            bundle / "dispatch.before-staged-reviews.py",
        ]
    ):
        raise ValueError("linked_installation")
    if (
        sys.version_info[:3] != (3, 15, 1)
        or Path(sys.prefix).resolve() != root / ".venv-careops-privacy-hooks"
    ):
        raise ValueError("runtime")
    expected = str(bundle / "hooks")
    if (
        subprocess.check_output(
            ["git", "config", "--get", "core.hooksPath"], text=True
        ).strip()
        != expected
    ):
        raise ValueError("ownership")
    # This updates a known installed dispatcher only. Other installers remain untouched.
    registry = json.loads((bundle / "registry.json").read_text())
    if str(root) not in registry["checkouts"] or not (bundle / "dispatch.py").is_file():
        raise ValueError("registration")
    payload = {}
    for name in FILES:
        path = source / name
        if path.is_symlink():
            raise ValueError("linked_source")
        payload[name] = path.read_bytes()
    visibility = destination_visibility(payload)
    if enable_staged_reviews:
        for name in ("gitleaks_staged.py", "gitleaks-reviewed-staged.json"):
            staged = subprocess.check_output(["git", "show", ":.careops-security/" + name])
            if staged != payload[name]:
                raise ValueError("staged_guard_source_changed")
    fingerprint = hashlib.sha256(
        b"".join(name.encode() + b"\0" + payload[name] for name in FILES)
    ).hexdigest()
    target = bundle / "presidio-guards" / fingerprint
    (bundle / "presidio-guards").mkdir(mode=0o700, exist_ok=True)
    if not target.exists():
        target.mkdir(mode=0o700)
        for name, data in payload.items():
            (target / name).write_bytes(data)
    if target.is_symlink() or any(
        (target / name).is_symlink() or (target / name).read_bytes() != data for name, data in payload.items()
    ):
        raise ValueError("snapshot")
    receipt_path = bundle / "presidio-hook-installation.json"
    with (bundle / "presidio-install.lock").open("a+") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        receipt_before = receipt_path.read_bytes() if receipt_path.exists() else None
        prior = json.loads(receipt_before) if receipt_before is not None else None
        old_hashes = prior["installedHookHashes"] if prior else None
        dispatch_path = bundle / "dispatch.py"
        dispatch_before = dispatch_path.read_bytes()
        dispatch_backup = bundle / "dispatch.before-staged-reviews.py"
        guards = dict(prior.get("stagedSecretReviewCheckouts", {})) if prior else {}
        checked_staged_guards(guards, registry, bundle)
        if guards:
            if (not prior.get("installedDispatcherSha256")
                    or hashlib.sha256(dispatch_before).hexdigest() != prior["installedDispatcherSha256"]
                    or not dispatch_backup.is_file()
                    or hashlib.sha256(dispatch_backup.read_bytes()).hexdigest() != DISPATCHER_BASELINE_SHA256
                    or render_dispatcher(dispatch_backup.read_bytes(), guards) != dispatch_before):
                raise ValueError("dispatcher_changed")
        elif enable_staged_reviews and hashlib.sha256(dispatch_before).hexdigest() != DISPATCHER_BASELINE_SHA256:
            raise ValueError("unrecognised_dispatcher")
        dispatch_after = dispatch_before
        if enable_staged_reviews:
            baseline = dispatch_backup.read_bytes() if guards else dispatch_before
            guards[str(root)] = [str(target / "gitleaks_staged.py"), str(target / "gitleaks-reviewed-staged.json"),
                                 hashlib.sha256(payload["gitleaks_staged.py"]).hexdigest(),
                                 hashlib.sha256(payload["gitleaks-reviewed-staged.json"]).hexdigest()]
            checked_staged_guards(guards, registry, bundle)
            dispatch_after = render_dispatcher(baseline, guards)
            if dispatch_backup.exists():
                if dispatch_backup.is_symlink() or dispatch_backup.read_bytes() != baseline:
                    raise ValueError("dispatcher_backup_changed")
            else:
                with dispatch_backup.open("xb") as backup:
                    backup.write(baseline)
                    backup.flush()
                    os.fsync(backup.fileno())
                dispatch_backup.chmod(0o600)
        ignore_path = bundle / "gitleaks-reviewed.ignore"
        ignore_before = ignore_path.read_bytes()
        ignore_after = payload["gitleaks-reviewed.ignore"]
        if prior and prior.get("installedGitleaksReviewSha256") not in (
            None, hashlib.sha256(ignore_before).hexdigest()
        ):
            raise ValueError("legacy_reviews_changed")
        def read_reviewed_blob(commit, path):
            spec = commit + ":" + path
            size = int(subprocess.check_output(["git", "cat-file", "-s", spec]))
            if size > 5 * 1024 * 1024:
                raise ValueError("legacy_review_blob_too_large")
            return subprocess.check_output(["git", "cat-file", "blob", spec])

        validated_gitleaks_reviews(ignore_before, ignore_after, read_reviewed_blob)
        before = {
            event: (bundle / "hooks" / event).read_bytes()
            for event in ["pre-commit", "pre-push"]
        }
        for event, data in before.items():
            if old_hashes:
                if hashlib.sha256(data).hexdigest() != old_hashes[event]:
                    raise ValueError("hook_changed")
            elif (
                str(bundle / "dispatch.py").encode() not in data or b"presidio" in data
            ):
                raise ValueError("unrecognised_hook")
        if not prior:
            for event, data in before.items():
                (bundle / (event + ".before-presidio")).write_bytes(data)
        driver = '"$checkout_root/.venv-careops-privacy-hooks/bin/python" -I '
        header = "#!/bin/sh\nset -eu\ncheckout_root=$(git rev-parse --show-toplevel)\n"
        command = driver + (
            shlex.quote(str(target / "pre_push.py"))
            + " --legacy "
            + shlex.quote(str(bundle / "dispatch.py"))
            + ' "$@"'
        )
        push = (
            header
            + "if CAREOPS_NOTIFICATION_WRAPPED=1 "
            + command
            + " >/dev/null 2>&1; then\n"
        )
        push += "  echo 'CareOps approved destination and offline privacy guards passed.'\n  exit 0\nfi\n"
        push += "echo 'CareOps push blocked; diagnostic content withheld.' >&2\n"
        push += 'if [ -z "${CI:-}" ] && [ "$(uname -s)" = Darwin ]; then\n'
        push += '  osascript -e \'display notification "Push blocked. Review the local privacy gate." with title "CareOps privacy"\' >/dev/null 2>&1 || true\nfi\nexit 1\n'
        command = driver + (
            shlex.quote(str(target / "redact_legacy.py"))
            + " "
            + shlex.quote(str(bundle / "dispatch.py"))
            + ' pre-commit "$@"'
        )
        commit = (
            header
            + "if "
            + command
            + " >/dev/null 2>&1; then\n  echo 'Existing commit guards passed.'\n  exit 0\nfi\n"
        )
        commit += "echo 'Commit blocked; diagnostic content withheld.' >&2\nexit 1\n"
        installed, prepared, replaced = {}, {}, []
        dispatch_temporary = None
        dispatch_replaced = False
        ignore_temporary = None
        ignore_replaced = False
        receipt_temporary = None
        receipt_replaced = False
        receipt_after = None
        try:
            for event, text in [("pre-push", push), ("pre-commit", commit)]:
                path = bundle / "hooks" / event
                if path.is_symlink() or path.read_bytes() != before[event]:
                    raise ValueError("concurrent_hook_change")
                prepared[event] = temporary_bytes(path.parent, ".presidio-hook-", text.encode(), 0o700)
                installed[event] = hashlib.sha256(text.encode()).hexdigest()
            if ignore_after != ignore_before:
                ignore_temporary = temporary_bytes(bundle, ".gitleaks-review-", ignore_after, 0o600)
            if dispatch_after != dispatch_before:
                dispatch_temporary = temporary_bytes(bundle, ".staged-dispatch-", dispatch_after, 0o600)
            receipt = {
                "sourceFingerprint": fingerprint,
                "snapshot": str(target),
                "installedHookHashes": installed,
                "installedGitleaksReviewSha256": hashlib.sha256(ignore_after).hexdigest(),
                "legacyDispatcherPreserved": True,
                "requiredDestinationVisibility": visibility,
                "privateDestinationRequired": visibility == "PRIVATE",
                "missingRuntimeOrModelBlocksPush": True,
            }
            if guards:
                receipt["stagedSecretReviewCheckouts"] = guards
                receipt["installedDispatcherSha256"] = hashlib.sha256(dispatch_after).hexdigest()
                receipt["baselineDispatcherSha256"] = DISPATCHER_BASELINE_SHA256
                receipt["legacyDispatcherOriginalSaved"] = True
                receipt["legacyChecksRetainedWithExactStagedReview"] = True
            receipt_after = (json.dumps(receipt, indent=2) + "\n").encode()
            receipt_temporary = temporary_bytes(bundle, ".presidio-receipt-", receipt_after, 0o600)
            if dispatch_temporary:
                if dispatch_path.is_symlink() or dispatch_path.read_bytes() != dispatch_before:
                    raise ValueError("concurrent_dispatcher_change")
                os.replace(dispatch_temporary, dispatch_path)
                dispatch_replaced = True
                if dispatch_path.read_bytes() != dispatch_after:
                    raise ValueError("dispatcher_readback")
            for event, temporary in prepared.items():
                path = bundle / "hooks" / event
                if path.is_symlink() or path.read_bytes() != before[event]:
                    raise ValueError("concurrent_hook_change")
                os.replace(temporary, path)
                replaced.append(event)
                if hashlib.sha256(path.read_bytes()).hexdigest() != installed[event]:
                    raise ValueError("readback")
            if ignore_temporary:
                if ignore_path.is_symlink() or ignore_path.read_bytes() != ignore_before:
                    raise ValueError("concurrent_legacy_review_change")
                os.replace(ignore_temporary, ignore_path)
                ignore_replaced = True
                if ignore_path.read_bytes() != ignore_after:
                    raise ValueError("legacy_review_readback")
            current_receipt = receipt_path.read_bytes() if receipt_path.exists() else None
            if receipt_path.is_symlink() or current_receipt != receipt_before:
                raise ValueError("concurrent_receipt_change")
            if guards and (dispatch_path.is_symlink() or dispatch_path.read_bytes() != dispatch_after):
                raise ValueError("concurrent_dispatcher_change")
            os.replace(receipt_temporary, receipt_path)
            receipt_replaced = True
            if receipt_path.read_bytes() != receipt_after:
                raise ValueError("receipt_readback")
        except Exception:
            if receipt_replaced and still_matches(receipt_path, receipt_after):
                if receipt_before is None:
                    receipt_path.unlink()
                else:
                    restore_bytes(receipt_path, receipt_before, 0o600)
            if ignore_replaced and still_matches(ignore_path, ignore_after):
                restore_bytes(ignore_path, ignore_before, 0o600)
            for event in reversed(replaced):
                path = bundle / "hooks" / event
                if still_matches(path, push.encode() if event == "pre-push" else commit.encode()):
                    restore_bytes(path, before[event], 0o700)
            if dispatch_replaced and still_matches(dispatch_path, dispatch_after):
                restore_bytes(dispatch_path, dispatch_before, 0o600)
            raise
        finally:
            for temporary in prepared.values():
                temporary.unlink(missing_ok=True)
            if ignore_temporary:
                ignore_temporary.unlink(missing_ok=True)
            if receipt_temporary:
                receipt_temporary.unlink(missing_ok=True)
            if dispatch_temporary:
                dispatch_temporary.unlink(missing_ok=True)
    print(
        "Managed pre-push guard installed and read back; original chain preserved. Missing scanner/model blocks pushes."
    )


if __name__ == "__main__":
    try:
        if sys.argv[1:] not in ([], ["--enable-staged-reviews"]):
            raise ValueError("invalid_arguments")
        main(enable_staged_reviews=bool(sys.argv[1:]))
    except Exception:  # noqa: BLE001 -- installer failures must not disclose local paths/state
        print(
            "Managed hook installation refused; no diagnostic content logged.",
            file=sys.stderr,
        )
        raise SystemExit(1)

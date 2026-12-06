# SPDX-License-Identifier: Apache-2.0
"""Run PR-Agent's plain-diff CLI without GitHub credentials or remote provider access."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
from pathlib import Path

from local_llm_runner import LocalAIError


def review(diff: str, command: str, root: Path, cli: Path, work: Path) -> str:
    if command not in {"review", "improve", "describe"}:
        raise LocalAIError("Unsupported PR command")
    if len(diff.encode()) > 8000:
        raise LocalAIError("PR diff exceeds the bounded candidate limit")
    search_path = os.environ.get("PATH")
    if search_path is None or search_path == "":
        raise LocalAIError("Host executable search path unavailable")
    work.mkdir(parents=True, exist_ok=True)
    input_path, output_path = work / "review.diff", work / "review.md"
    input_path.write_text(diff, encoding="utf-8")
    output_path.unlink(missing_ok=True)
    # Host-controlled settings override any untrusted configuration in a diff.
    env = {
        "PATH": search_path, "HOME": str(work),
        "OPENAI_API_KEY": "local-no-key", "OPENAI_API_BASE": "http://127.0.0.1:8080/v1",
        "OPENAI__KEY": "local-no-key", "OPENAI__API_BASE": "http://127.0.0.1:8080/v1",
        "CONFIG__MODEL": "openai/careops-local", "CONFIG__MODEL_WEAK": "openai/careops-local",
        "CONFIG__FALLBACK_MODELS": "[]", "CONFIG__MAX_MODEL_TOKENS": "4096",
        "CONFIG__CUSTOM_MODEL_MAX_TOKENS": "4096", "CONFIG__MAX_OUTPUT_TOKENS": "384",
        "CONFIG__USE_REPO_SETTINGS_FILE": "false", "CONFIG__USE_GLOBAL_SETTINGS_FILE": "false",
        "CONFIG__EXTRA_CONFIG_URL": str(root / ".pr_agent.toml"),
        "LITELLM__ENABLE_CALLBACKS": "false", "LITELLM__TURN_OFF_MESSAGE_LOGGING": "true",
        "OTEL_SDK_DISABLED": "true", "LITELLM_TELEMETRY": "False",
        "LITELLM_LOCAL_MODEL_COST_MAP": "True", "HF_HUB_OFFLINE": "1",
        "DO_NOT_TRACK": "1", "TIKTOKEN_CACHE_DIR": str(work / "tokenizer"),
    }
    result = subprocess.run([str(cli), f"--diff-file={input_path}", f"--output={output_path}", command],
                            cwd=root, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                            timeout=150)
    if result.returncode or not output_path.is_file():
        raise LocalAIError("PR-Agent failed or produced no local report")
    return output_path.read_text(encoding="utf-8")[:6000]

REVIEWBENCH_BLOB = "c12d9f760bd4d79965e5870eb860cbcf78c07c9a"


def reviewbench_scope(manifest: object, file_limit: int = 50,
                      byte_limit: int = 8000) -> dict[str, int]:
    """Metadata-only optimistic eligibility bound; never access golden findings."""
    if not isinstance(manifest, list) or not manifest:
        raise LocalAIError("Expected a nonempty ReviewBench manifest")
    if file_limit < 1 or byte_limit < 1:
        raise LocalAIError("Invalid review scope")
    seen: set[tuple[str, int]] = set()
    file_excluded = line_excluded = either_excluded = 0
    for row in manifest:
        if not isinstance(row, dict):
            raise LocalAIError("Invalid manifest entry")
        repo, number = row.get("nwo"), row.get("pr_number")
        files, added, removed = (row.get(key) for key in
                                 ("files_changed", "lines_added", "lines_removed"))
        if (not isinstance(repo, str) or not repo or
                not isinstance(number, int) or isinstance(number, bool) or number < 1):
            raise LocalAIError("Invalid PR identity")
        if (not isinstance(files, int) or isinstance(files, bool) or files < 1 or
                not isinstance(added, int) or isinstance(added, bool) or added < 0 or
                not isinstance(removed, int) or isinstance(removed, bool) or removed < 0):
            raise LocalAIError("Invalid change counts")
        identity = (repo, number)
        if identity in seen:
            raise LocalAIError("Duplicate PR identity")
        seen.add(identity)
        too_many_files = files > file_limit
        # A changed diff line has at least a +/- prefix and line terminator.
        # Ignore headers, context and encoding overhead: this is an upper bound,
        # not a claim that a complete diff fits or that review succeeds.
        too_many_lines = 2 * (added + removed) > byte_limit
        file_excluded += int(too_many_files)
        line_excluded += int(too_many_lines)
        either_excluded += int(too_many_files or too_many_lines)
    return {"total": len(seen), "file_excluded": file_excluded,
            "line_excluded": line_excluded, "excluded_either": either_excluded,
            "eligible_upper_bound": len(seen) - either_excluded}


def main() -> None:
    parser = argparse.ArgumentParser(description="Pinned ReviewBench metadata preflight")
    parser.add_argument("manifest", type=Path)
    args = parser.parse_args()
    with args.manifest.open("rb") as stream:
        raw = stream.read(16_000_001)
    if len(raw) > 16_000_000:
        raise LocalAIError("Manifest exceeds input budget")
    # Git blob identity binds the reviewed upstream snapshot, not a security hash.
    blob = hashlib.sha1(f"blob {len(raw)}\0".encode() + raw,
                        usedforsecurity=False).hexdigest()
    if blob != REVIEWBENCH_BLOB:
        raise LocalAIError("Unexpected ReviewBench manifest identity")
    try:
        manifest = json.loads(raw)
    except (UnicodeDecodeError, json.JSONDecodeError):
        raise LocalAIError("Invalid ReviewBench manifest JSON") from None
    print(json.dumps(reviewbench_scope(manifest), sort_keys=True))


if __name__ == "__main__":
    main()

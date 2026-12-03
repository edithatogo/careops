# SPDX-License-Identifier: Apache-2.0
"""Run PR-Agent's plain-diff CLI without GitHub credentials or remote provider access."""
from __future__ import annotations

import os
import subprocess
from pathlib import Path

from local_llm_runner import LocalAIError


def review(diff: str, command: str, root: Path, cli: Path, work: Path) -> str:
    if command not in {"review", "improve", "describe"}:
        raise LocalAIError("Unsupported PR command")
    if len(diff.encode()) > 8000:
        raise LocalAIError("PR diff exceeds the bounded candidate limit")
    work.mkdir(parents=True, exist_ok=True)
    input_path, output_path = work / "review.diff", work / "review.md"
    input_path.write_text(diff, encoding="utf-8")
    output_path.unlink(missing_ok=True)
    # Host-controlled settings override any untrusted configuration in a diff.
    env = {
        "PATH": os.environ["PATH"], "HOME": str(work),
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

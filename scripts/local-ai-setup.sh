#!/usr/bin/env bash
# SPDX-License-Identifier: Apache-2.0
# Called only after checkout of the intended source and selection of pinned Python.
set -euo pipefail
case "${STATIC_TOOLS:-}" in true|false) ;; *) echo 'Invalid static tooling selection.' >&2; exit 1 ;; esac
case "${AUDIT_TOOLS:-}" in true|false) ;; *) echo 'Invalid audit tooling selection.' >&2; exit 1 ;; esac
: "${SELECTED_PYTHON:?Verified Python required}"
: "${EXPECTED_PYTHON:?Exact Python version required}"
test "$EXPECTED_PYTHON" = '3.15.1'
"$SELECTED_PYTHON" -I -c 'import os, platform; assert platform.python_version() == os.environ["EXPECTED_PYTHON"]'
: "${GITHUB_WORKSPACE:?Workspace required}"
: "${GITHUB_PATH:?Runner path file required}"
test ! -e .venv-careops-local-ai
test ! -L .venv-careops-local-ai
"$SELECTED_PYTHON" -I -m venv .venv-careops-local-ai
.venv-careops-local-ai/bin/python -I -c 'import pathlib,sys; assert sys.version_info[:3]==(3,15,1); assert pathlib.Path(sys.prefix).resolve()==pathlib.Path(".venv-careops-local-ai").resolve(); assert sys.prefix != sys.base_prefix'
printf '%s\n' "$GITHUB_WORKSPACE/.venv-careops-local-ai/bin" >> "$GITHUB_PATH"
if [ "$STATIC_TOOLS" = true ]; then
    .venv-careops-local-ai/bin/python -m pip install --no-cache-dir --require-hashes -r requirements-ci.lock
    tool=$(.venv-careops-local-ai/bin/python scripts/local_ai_common.py tools --tool ty --work "$RUNNER_TEMP/local-ai-tools")
    test "$("$tool" --version | cut -d ' ' -f 2)" = "1.0.0"
    dirname "$tool" >> "$GITHUB_PATH"
fi
if [ "$AUDIT_TOOLS" = true ]; then
    tool=$(.venv-careops-local-ai/bin/python scripts/local_ai_common.py tools --tool gitleaks --work "$RUNNER_TEMP/local-ai-tools")
    printf 'LOCAL_AI_GITLEAKS=%s\n' "$tool" >> "$GITHUB_ENV"
fi

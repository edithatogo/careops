#!/usr/bin/env bash
# SPDX-License-Identifier: Apache-2.0
set -euo pipefail
root="$RUNNER_TEMP/local-ai-pr-agent"
mkdir -p "$root"
uv=$(python scripts/local_ai_common.py tools --tool uv --work "$RUNNER_TEMP/local-ai-tools")
git init -q "$root/source"
git -C "$root/source" fetch --no-tags --depth=1 https://github.com/The-PR-Agent/pr-agent.git e34269a5faca6de7c5ef29b0a8eee417ee3019d0
git -C "$root/source" checkout -q --detach FETCH_HEAD
test "$(git -C "$root/source" rev-parse HEAD)" = e34269a5faca6de7c5ef29b0a8eee417ee3019d0
UV_PROJECT_ENVIRONMENT="$root/venv" UV_NO_CACHE=1 \
  "$uv" sync --project "$root/source" --locked --no-default-groups --no-dev \
  --python "$GITHUB_WORKSPACE/.venv-careops-local-ai/bin/python"
"$root/venv/bin/python" -I -c 'import sys; assert sys.version_info[:3]==(3,15,1)'
# Tokenizer assets are downloaded only in the provisioning phase.
mkdir -p "$RUNNER_TEMP/local-ai-work/review/tokenizer"
TIKTOKEN_CACHE_DIR="$RUNNER_TEMP/local-ai-work/review/tokenizer" \
  "$root/venv/bin/python" -I -c 'import tiktoken; tiktoken.get_encoding("cl100k_base"); tiktoken.get_encoding("o200k_base")'
echo "cli=$root/venv/bin/pr-agent" >> "$GITHUB_OUTPUT"

#!/usr/bin/env bash
# SPDX-License-Identifier: Apache-2.0
# No model or untrusted code receives GitHub credentials, environment-command files,
# external network access, or the invoking shell's environment.
set -euo pipefail
root=$(pwd -P)
runner=$(id -un)
venv="$root/.venv-careops-local-ai/bin"
test -x "$venv/python"
sudo unshare --net -- bash -c '
  set -euo pipefail
  ip link set lo up
  test "$(ip -o link show | wc -l)" -eq 1
  user=$1; venv=$2; path=$3; root=$4; shift 4
  cd "$root"
  exec runuser -u "$user" -- env -i HOME="$root/.venv-careops-local-ai" \
    PATH="$venv:$path:/usr/bin:/bin" LANG=C.UTF-8 LOCAL_AI_ISOLATED=1 \
    PYTHONNOUSERSITE=1 HF_HUB_OFFLINE=1 OTEL_SDK_DISABLED=true \
    "$venv/python" scripts/local_ai_common.py "$@"
' _ "$runner" "$venv" "$PATH" "$root" "$@"

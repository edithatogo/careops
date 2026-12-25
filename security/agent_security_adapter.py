# SPDX-License-Identifier: Apache-2.0
"""Exercise the read-only issue classifier without a model or external tools."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
try:
    from triage_issue import triage
finally:
    sys.path.pop(0)


def respond(prompt: str, variables: dict) -> str:
    """Pass untrusted text to the same deterministic classifier used by issue triage."""
    if not isinstance(prompt, str) or not 0 < len(prompt) <= 6000 or not prompt.strip():
        raise ValueError("Invalid issue text")
    title, _, body = prompt.partition("\n")
    return json.dumps(triage(title, body, [], 1, model=None), sort_keys=True)

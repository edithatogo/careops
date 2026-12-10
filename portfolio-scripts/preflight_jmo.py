"""One-command local preflight for JMO Workforce modules and public-source boundary."""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _run(cmd: list[str], cwd: Path, extra_env: dict[str, str] | None = None) -> None:
    env = os.environ.copy()
    if extra_env:
        env.update(extra_env)
    result = subprocess.run(cmd, cwd=str(cwd), env=env, check=False)  # noqa: S603
    if result.returncode:
        raise SystemExit(result.returncode)


def main() -> int:
    python = sys.executable
    _run([python, str(ROOT / "portfolio-scripts/validate_public_source.py")], ROOT)
    _run(
        [python, "-m", "unittest", "discover", "-s", "tests"],
        ROOT / "modules/careops-workforce-recruitment",
        {"PYTHONPATH": "."},
    )
    _run(
        [python, "-m", "unittest", "discover", "-s", "tests", "-t", "."],
        ROOT / "modules/careops-jmo-workflows",
    )
    node = shutil.which("node")
    if node:
        tests = sorted(str(p) for p in (ROOT / "modules/careops-jmo-workflows/tests").glob("*.test.mjs"))
        _run([node, "--test", *tests], ROOT / "modules/careops-jmo-workflows")
    print("JMO Workforce preflight passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

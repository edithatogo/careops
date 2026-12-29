# Copyright (c) 2026 CareOps contributors
# SPDX-License-Identifier: Apache-2.0

"""Check the locked source for the optional mining environment."""

import tomllib
from pathlib import Path


def test_mining_pillow_matches_upstream_fix() -> None:
    """Earlier Pillow development builds share the fixed revision's version string."""
    project = tomllib.loads(Path("pyproject.toml").read_text())
    packages = tomllib.loads(Path("uv.lock").read_text())["package"]
    revision = "f1d7ae17507a9131ee5f7599dd045a6ef4d40e08"
    archive = f"https://github.com/python-pillow/Pillow/archive/{revision}.tar.gz"
    digest = "df52016021bf423b62e56a09d5feb303d3ff429c320df4b2dbe7dff6bff25e05"
    assert project["tool"]["uv"]["sources"]["pillow"] == {"url": archive}
    assert "pillow==13.1.0.dev0" in project["project"]["optional-dependencies"]["mining"]
    (pillow,) = (package for package in packages if package["name"] == "pillow")
    assert pillow["version"] == "13.1.0.dev0"
    assert pillow["source"] == {"url": archive}
    assert pillow["sdist"] == {"hash": f"sha256:{digest}"}

"""Build a fictional catalogue for offline adapter tests only.

These in-memory qualifications and reserved example references are test inputs;
they do not qualify an actual source or authorise a native or network operation.
"""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
TEST_ENABLED = {
    "arc-awards-api", "queensland-grants-finder-catalogue-api",
    "queensland-health-qgip-review-candidates-api",
}


def fictional_rows():
    rows = json.loads((ROOT / "config/grants-sources.json").read_text())
    for row in rows:
        row["enabled"] = row["source_id"] in TEST_ENABLED
        if row["enabled"]:
            row["health_status"] = "verified_sample"
        for value in row["qualification"].values():
            if isinstance(value, dict) and "evidence_refs" in value:
                value["evidence_refs"] = ["https://example.invalid/fictional-test-evidence"]
        if row["enabled"]:
            for field in ("access", "response_schema", "bounded_sample"):
                row["qualification"][field]["status"] = "verified"
            row["qualification"]["access"]["decision"] = "public"
    return rows


def write_fictional_catalogue(directory):
    path = Path(directory) / "fictional-catalogue.json"
    path.write_text(json.dumps(fictional_rows()), encoding="utf-8")
    return path


def use_fictional_default(test, adapter):
    """Route default-only adapter tests through the real validator and fixture."""
    directory = TemporaryDirectory()
    test.addCleanup(directory.cleanup)
    fixture = write_fictional_catalogue(directory.name)
    original = adapter.require_enabled_source

    def validate_selected(path, source_id):
        selected = fixture if Path(path) == adapter.DEFAULT_CATALOGUE else path
        return original(selected, source_id)

    test.enterContext(patch.object(adapter, "require_enabled_source", side_effect=validate_selected))

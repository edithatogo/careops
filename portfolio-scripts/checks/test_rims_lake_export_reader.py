import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from rims_lake_export_reader import (
    list_committed_exports,
    load_committed_manifest,
    read_committed_export,
)


def _write_manifest(
    target_dir: Path,
    *,
    filename: str = "manifest.json",
    run_id: str = "run-alpha",
    status: str = "committed",
    captured_utc: str = "2026-12-20T07:00:00Z",
    artifact_name: str = "publications",
    artifact_rel: str = "data.json",
    payload_bytes: bytes = b'{"rows": [1, 2]}',
    sha_override: str | None = None,
) -> Path:
    target_dir.mkdir(parents=True, exist_ok=True)
    if not artifact_rel.startswith(("/", "..")):
        art_path = target_dir / artifact_rel
        art_path.parent.mkdir(parents=True, exist_ok=True)
        art_path.write_bytes(payload_bytes)
    sha = sha_override or hashlib.sha256(payload_bytes).hexdigest()
    manifest = {
        "status": status,
        "run_id": run_id,
        "captured_utc": captured_utc,
        "artifacts": [
            {"name": artifact_name, "path": artifact_rel, "sha256": sha}
        ],
    }
    mpath = target_dir / filename
    mpath.write_text(json.dumps(manifest), encoding="utf-8")
    return mpath


class LakeExportReaderTests(unittest.TestCase):
    def test_valid_committed_manifest_and_export(self):
        with tempfile.TemporaryDirectory() as tmp:
            mpath = _write_manifest(Path(tmp))
            result = read_committed_export(mpath, "publications")
            self.assertEqual(result["run_id"], "run-alpha")
            self.assertEqual(result["payload"], {"rows": [1, 2]})
            raw_res = read_committed_export(mpath, "publications", parse_json=False)
            self.assertEqual(raw_res["payload"], b'{"rows": [1, 2]}')

    def test_rejects_uncommitted_manifest(self):
        with tempfile.TemporaryDirectory() as tmp:
            for bad_status in ("staged", "failed", "pending"):
                mpath = _write_manifest(
                    Path(tmp) / bad_status, status=bad_status
                )
                with self.assertRaises(ValueError):
                    load_committed_manifest(mpath)

    def test_rejects_tampered_artifact_bytes(self):
        with tempfile.TemporaryDirectory() as tmp:
            mpath = _write_manifest(Path(tmp))
            (Path(tmp) / "data.json").write_bytes(b'{"rows": [999]}')
            with self.assertRaises(ValueError):
                read_committed_export(mpath, "publications")

    def test_rejects_path_traversal_absolute_and_symlink(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            # Path traversal
            m_trav = _write_manifest(
                root / "trav",
                artifact_rel="../escape.json",
                sha_override="a" * 64,
            )
            with self.assertRaises(ValueError):
                load_committed_manifest(m_trav)
            # Absolute path
            m_abs = _write_manifest(
                root / "abs",
                artifact_rel="/etc/passwd",
                sha_override="b" * 64,
            )
            with self.assertRaises(ValueError):
                load_committed_manifest(m_abs)
            # Symlink artifact
            sym_dir = root / "sym"
            sym_dir.mkdir()
            real_file = root / "real.json"
            real_data = b'{"ok": true}'
            real_file.write_bytes(real_data)
            link = sym_dir / "link.json"
            link.symlink_to(real_file)
            m_sym = sym_dir / "manifest.json"
            m_sym.write_text(
                json.dumps(
                    {
                        "status": "committed",
                        "run_id": "sym-run",
                        "captured_utc": "2026-12-20T07:00:00Z",
                        "artifacts": [
                            {
                                "name": "linked",
                                "path": "link.json",
                                "sha256": hashlib.sha256(real_data).hexdigest(),
                            }
                        ],
                    }
                ),
                encoding="utf-8",
            )
            with self.assertRaises(ValueError):
                read_committed_export(m_sym, "linked")

    def test_list_committed_exports_sorted_newest_first(self):
        with tempfile.TemporaryDirectory() as tmp:
            lake = Path(tmp)
            _write_manifest(
                lake / "older",
                run_id="run-old",
                captured_utc="2026-11-01T07:00:00Z",
            )
            _write_manifest(
                lake / "newer",
                run_id="run-new",
                captured_utc="2026-12-15T07:00:00Z",
            )
            _write_manifest(
                lake / "bad",
                run_id="run-bad",
                status="failed",
                captured_utc="2026-12-20T07:00:00Z",
            )
            listed = list_committed_exports(lake)
            self.assertEqual([m["run_id"] for m in listed], ["run-new", "run-old"])


if __name__ == "__main__":
    unittest.main()

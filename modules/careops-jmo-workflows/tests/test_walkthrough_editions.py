"""Fictional local document editions. No service calls or real evidence."""

import concurrent.futures
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import walkthrough_editions as ed


class EditionTests(unittest.TestCase):
    def setUp(self):
        self.tmp = TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name)
        self.root = self.base / "editions"
        self.ppt = self.base / "Original.pptx"
        with ZipFile(self.ppt, "w") as package:
            package.writestr("ppt/presentation.xml", "<presentation/>")
        register = self.base / "Walkthrough sources and verification.json"
        ed.write_json(register, {"file": {"name": self.ppt.name, "sha256": ed.digest(self.ppt)}})
        self.spec = {
            "documents": {},
            "notes": {},
            "assets": {},
            "tools": {},
            "template": str(self.ppt),
            "templateCurrency": "fictional example",
            "baseline": {p.name: str(p) for p in (self.ppt, register)},
            "coverage": {"Screens": [{"id": "screen", "accepted": True, "evidence": "fictional capture"}]},
        }
        for n in ed.DOCUMENTS:
            p = self.base / f"{n}.md"
            p.write_text(f"# {n}\n\nEdition 3 · original\n\nSee [design](design.md#design).\n")
            self.spec["documents"][n] = str(p)
            self.spec["notes"][n] = f"Updated {n}."
        self.quality = self.base / "review.json"

    def build(self, n=2, docs=True, companion_proof=True):
        edition = f"v{n:03d}"
        checks = dict.fromkeys(ed.QA, "pass")
        checks["documents"] = "pass" if docs else "pending"
        proof = {"edition": edition, "presentationSha256": ed.digest(self.ppt), "checks": checks}
        if companion_proof and self.spec.get("companions"):
            proof["companionSha256"] = {n: ed.digest(v) for n, v in self.spec["companions"].items()}
        if docs:
            with TemporaryDirectory() as tmp:
                preview = Path(tmp)
                prior = ed.editions(self.root)
                prev = ed.read(prior[-1] / "manifest.json").get("documents", {}) if prior else {}
                ed.put_documents(self.spec, ed.material(self.spec), preview, self.root / edition, prev)
                proof["documentSha256"] = {
                    n: ed.digest(preview / "documents" / f"{n}.md") for n in ed.DOCUMENTS
                }
        ed.write_json(self.quality, proof)
        return ed.publish(self.root, self.spec, edition, self.ppt, self.quality)

    def test_replay_and_increment(self):
        a = self.build()
        self.assertEqual(a["status"], "verified")
        self.assertEqual(self.build(), a)
        self.spec["notes"]["plan"] = "Revised release evidence."
        b = self.build(3)
        self.assertEqual(b["documents"]["plan"]["revision"], 5)
        self.assertEqual(b["documents"]["design"]["revision"], 4)
        self.assertEqual(ed.read(self.root / "latest.json")["edition"], "v003")
        self.assertIn("(design.md#design)", (self.root / "v003/documents/plan.md").read_text())

    def test_incomplete_capture_keeps_baseline(self):
        self.spec["coverage"]["Screens"][0]["accepted"] = False
        self.assertEqual(self.build()["status"], "review")
        self.assertEqual(ed.read(self.root / "latest.json")["edition"], "v001")

    def test_recovery_after_interruption(self):
        self.build()
        (self.root / "latest.json").unlink()
        ed.initialise(self.root, self.spec)
        self.assertEqual(ed.read(self.root / "latest.json")["edition"], "v002")

    def test_companions_are_hash_bound_and_versioned(self):
        name = "documents/Staff brief.docx"
        brief = self.base / "brief.docx"
        with ZipFile(brief, "w") as package:
            package.writestr("word/document.xml", "<brief/>")
        self.spec["companions"] = {name: str(brief)}
        with self.assertRaisesRegex(ValueError, "companion"):
            self.build(companion_proof=False)
        result = self.build()
        self.assertEqual(result["artifacts"][name], ed.digest(brief))
        office_lock = self.root / "v002/documents/~$Staff brief.docx"
        office_lock.write_bytes(b"Word owner file")
        self.assertEqual(ed.verify(self.root / "v002"), result)
        with ZipFile(brief, "w") as package:
            package.writestr("word/document.xml", "<revised/>")
        self.assertEqual(self.build(3)["edition"], "v003")
        self.assertNotEqual(ed.digest(self.root / "v002" / name), ed.digest(self.root / "v003" / name))

    def test_companion_cannot_replace_a_source_document_or_root_register(self):
        for name in (
            "documents/design.md",
            "manifest.json",
            "sway/../quality.json",
            "documents/./brief.docx",
        ):
            self.spec["companions"] = {name: str(self.ppt)}
            with self.subTest(name=name), self.assertRaises(ValueError):
                ed.material(self.spec)

    def test_replay_checks_the_saved_deck_and_requested_edition(self):
        self.build()
        with self.assertRaisesRegex(ValueError, "allocation"):
            ed.publish(self.root, self.spec, "v003", self.ppt, self.quality)
        alternate = self.base / "edited.pptx"
        with ZipFile(alternate, "w") as package:
            package.writestr("ppt/presentation.xml", "<edited/>")
        with self.assertRaisesRegex(ValueError, "presentation"):
            ed.publish(self.root, self.spec, "v002", alternate, self.quality)

    def test_concurrent_build_and_stale_allocation(self):
        self.build(docs=False)
        self.spec["notes"]["plan"] = "Concurrent edit."
        q = ed.read(self.quality)
        q["edition"] = "v003"
        ed.write_json(self.quality, q)

        def produce():
            return ed.publish(self.root, self.spec, "v003", self.ppt, self.quality)

        with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
            results = [f.result() for f in [pool.submit(produce) for _ in range(3)]]
        self.assertEqual(len({r["fingerprint"] for r in results}), 1)
        self.spec["notes"]["plan"] = "Later edit."
        with self.assertRaisesRegex(ValueError, "allocation changed"):
            produce()

    def test_changed_copy_or_baseline_is_rejected(self):
        self.build()
        (self.root / "v002/documents/plan.md").write_text("edited")
        with self.assertRaisesRegex(ValueError, "changed or missing"):
            ed.verify(self.root / "v002")
        self.ppt.write_bytes(b"new original")
        with self.assertRaisesRegex(ValueError, "Original PowerPoint"):
            ed.initialise(self.root, self.spec)

    def test_require_evidence_and_contained_asset_paths(self):
        self.spec["coverage"] = {}
        with self.assertRaisesRegex(ValueError, "Coverage inventory"):
            ed.material(self.spec)
        with self.assertRaisesRegex(ValueError, "Invalid edition path"):
            ed.path_for(self.root, "../escape")

    def test_verification_while_the_delivered_presentation_is_open(self):
        self.build()
        for name, deck in (("v001", self.ppt.name), ("v002", "JMO workforce walkthrough v002.pptx")):
            folder = self.root / name
            (folder / ("~$" + deck)).write_bytes(b"PowerPoint owner file")
            (folder / ".DS_Store").write_bytes(b"Finder layout")
            self.assertEqual(ed.verify(folder)["edition"], name)
        (folder / "~$different.pptx").write_bytes(b"unexpected")
        with self.assertRaisesRegex(ValueError, "unregistered"):
            ed.verify(folder)


if __name__ == "__main__":
    unittest.main()

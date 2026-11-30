import hashlib
import json
import tempfile
import unittest
from types import SimpleNamespace
from pathlib import Path
from unittest.mock import patch

from scripts import build_people_organisation_links as builder
from scripts.build_people_organisation_links import build_projection, load_bounded_ror, valid_orcid


class PeopleOrganisationLinkTests(unittest.TestCase):
    @staticmethod
    def award_payload(rows):
        workbook_hash = "a" * 64
        records = []
        for row in rows:
            record = dict(row)
            record.setdefault("SourceID", record["SourceKey"].removeprefix("nhmrc:"))
            record.setdefault("Funder", "NHMRC")
            record.setdefault("SourceWorkbookSHA256", workbook_hash)
            record.setdefault("RecordKind", "award_context")
            records.append(record)
        return {"format": "rims-funding-award-context-projection-v2", "source": "nhmrc",
                "records": records, "count": len(records), "complete_selected_sheet": True,
                "source_workbook_sha256": workbook_hash, "record_purpose": "award_context",
                "raw_workbook_all_sheets_retained": True, "canonical_opportunity_admission": False}

    def test_orcid_checksum_required(self):
        self.assertTrue(valid_orcid("0000-0002-4642-105X"))
        self.assertFalse(valid_orcid("0000-0002-4642-1050"))
        self.assertFalse(valid_orcid(" 0000-0002-4642-105X"))

    def test_exact_identifiers_make_typed_links_and_keep_missing_ids_unresolved(self):
        ror_id = "https://ror.org/028g18b61"
        ror = {ror_id: {"id": ror_id, "status": "active", "names": [
            {"value": "Example University", "types": ["ror_display", "label"]}]}}
        projection = build_projection(self.award_payload([
            {"SourceKey": "nhmrc:100", "OrganisationROR": ror_id,
             "LeadORCID": "0000-0002-4642-105X"},
            {"SourceKey": "nhmrc:101", "OrganisationROR": None, "LeadORCID": None},
        ]), ror, input_hashes={})
        self.assertEqual(projection["person_count"], 1)
        self.assertEqual(projection["organisation_count"], 1)
        self.assertEqual(projection["person_award_link_count"], 1)
        self.assertEqual(projection["organisation_award_link_count"], 1)
        self.assertEqual(projection["person_organisation_candidate_count"], 1)
        edge = projection["person_organisation_candidates"][0]
        self.assertEqual(edge["ReviewStatus"], "Unresolved")
        self.assertFalse(edge["AffiliationClaim"])
        self.assertIn("no_retained_CIA_ORCID", {item["Reason"] for item in projection["unresolved"]})
        self.assertIn("no_retained_organisation_ror", {item["Reason"] for item in projection["unresolved"]})

    def test_out_of_scope_ror_and_bad_orcid_stay_unresolved(self):
        in_scope = "https://ror.org/028g18b61"
        outside = "https://ror.org/000000001"
        ror = {in_scope: {"id": in_scope, "status": "active", "names": []}}
        projection = build_projection(self.award_payload([
            {"SourceKey": "nhmrc:200", "OrganisationROR": outside,
             "LeadORCID": "0000-0002-4642-1050"},
        ]), ror, input_hashes={})
        self.assertEqual(projection["person_count"], 0)
        self.assertEqual(projection["organisation_award_link_count"], 0)
        self.assertEqual({r["Reason"] for r in projection["unresolved"]}, {
            "ror_id_outside_bounded_record_set", "invalid_orcid_checksum_or_shape"})

    def test_source_key_and_source_id_must_reconcile(self):
        payload = self.award_payload([{"SourceKey": "nhmrc:200", "SourceID": "201",
                                       "OrganisationROR": None, "LeadORCID": None}])
        with self.assertRaisesRegex(ValueError, "award key/source metadata mismatch"):
            build_projection(payload, {}, input_hashes={})

    def test_award_payload_count_must_be_an_integer_not_boolean(self):
        payload=self.award_payload([{"SourceKey":"nhmrc:200","OrganisationROR":None,"LeadORCID":None}])
        payload['count']=True
        with self.assertRaisesRegex(ValueError,"complete NHMRC award-context projection v2"):
            build_projection(payload,{},input_hashes={})

    def test_ror_record_map_must_preserve_self_identified_ids(self):
        rid = "https://ror.org/028g18b61"
        with self.assertRaisesRegex(ValueError, "self-identified ROR ID"):
            build_projection(self.award_payload([]), {rid: {"id": "https://ror.org/000000001"}},
                             input_hashes={})

    def test_private_output_path_rejects_visible_targets(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            private_ops = root / "private" / "ops"
            with patch.object(builder, "PRIVATE_OPS", private_ops), \
                    patch.object(builder.subprocess, "run", return_value=SimpleNamespace(returncode=0)):
                self.assertEqual(builder.private_output_path(private_ops / "projection.json"),
                                 (private_ops / "projection.json").resolve())
                with self.assertRaisesRegex(ValueError, "ignored private/ops"):
                    builder.private_output_path(root / "visible" / "projection.json")

    def test_private_json_writer_requires_git_ignored_path_and_creates_exclusive_0600_file(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            private_ops = root / "private" / "ops"
            output = private_ops / "projection.json"
            with patch.object(builder, "PRIVATE_OPS", private_ops), \
                    patch.object(builder.subprocess, "run", return_value=SimpleNamespace(returncode=1)):
                with self.assertRaisesRegex(ValueError, "ignored by Git"):
                    builder.write_private_json(output, {"ok": True})
            with patch.object(builder, "PRIVATE_OPS", private_ops), \
                    patch.object(builder.subprocess, "run", return_value=SimpleNamespace(returncode=0)):
                builder.write_private_json(output, {"ok": True})
                self.assertEqual(output.stat().st_mode & 0o777, 0o600)
                self.assertEqual(json.loads(output.read_text()), {"ok": True})
                with self.assertRaises(FileExistsError):
                    builder.write_private_json(output, {"ok": False})

    def test_bounded_ror_loader_checks_complete_bytes_and_id_set(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            rid = "https://ror.org/028g18b61"
            filename = "028g18b61.json"
            raw = json.dumps({"id": rid, "status": "active", "names": []}).encode()
            (root / filename).write_bytes(raw)
            manifest = {"source": "ror", "scope": "exact_retained_source_ror_ids",
                        "complete": True, "count": 1, "requested_ids": [rid],
                        "files": [{"name": filename, "bytes": len(raw),
                                   "sha256": hashlib.sha256(raw).hexdigest()}]}
            path = root / "manifest.json"
            path.write_text(json.dumps(manifest))
            loaded, _ = load_bounded_ror(root, path)
            self.assertEqual(set(loaded), {rid})
            (root / filename).write_text("{}")
            with self.assertRaisesRegex(ValueError, "bytes differ"):
                load_bounded_ror(root, path)

    def test_bounded_ror_loader_rejects_malformed_manifest_and_nonobject_record(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            rid = "https://ror.org/028g18b61"
            filename = "028g18b61.json"
            manifest = {"source": "ror", "scope": "exact_retained_source_ror_ids",
                        "complete": True, "count": 1, "requested_ids": [rid],
                        "files": [{"name": filename, "bytes": 2,
                                   "sha256": hashlib.sha256(b"[]").hexdigest()}]}
            manifest_path = root / "manifest.json"
            manifest_path.write_text(json.dumps(manifest))
            (root / filename).write_bytes(b"[]")
            with self.assertRaisesRegex(ValueError, "ROR record must be a JSON object"):
                load_bounded_ror(root, manifest_path)

            manifest["requested_ids"] = [[rid]]
            manifest_path.write_text(json.dumps(manifest))
            with self.assertRaisesRegex(ValueError, "complete exact-retained-ID"):
                load_bounded_ror(root, manifest_path)

            manifest["requested_ids"] = [rid]
            manifest["count"] = True
            manifest_path.write_text(json.dumps(manifest))
            with self.assertRaisesRegex(ValueError, "complete exact-retained-ID"):
                load_bounded_ror(root, manifest_path)

            manifest["count"] = 1
            manifest["files"][0]["name"] = [filename]
            manifest_path.write_text(json.dumps(manifest))
            with self.assertRaisesRegex(ValueError, "duplicate or invalid file entries"):
                load_bounded_ror(root, manifest_path)

    def test_ror_record_symlink_cannot_escape_bounded_directory(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            bounded = root / "bounded"
            bounded.mkdir()
            outside = root / "outside.json"
            rid = "https://ror.org/028g18b61"
            raw = json.dumps({"id": rid, "status": "active", "names": []}).encode()
            outside.write_bytes(raw)
            (bounded / "028g18b61.json").symlink_to(outside)
            manifest = {"source": "ror", "scope": "exact_retained_source_ror_ids",
                        "complete": True, "count": 1, "requested_ids": [rid],
                        "files": [{"name": "028g18b61.json", "bytes": len(raw),
                                   "sha256": hashlib.sha256(raw).hexdigest()}]}
            manifest_path = bounded / "manifest.json"
            manifest_path.write_text(json.dumps(manifest))
            with self.assertRaisesRegex(ValueError, "escapes its bounded directory"):
                load_bounded_ror(bounded, manifest_path)

    def test_malformed_organisation_identifier_is_retained_unresolved(self):
        projection = build_projection(self.award_payload([
            {"SourceKey": "nhmrc:300", "OrganisationROR": {"label": "Example"},
             "LeadORCID": "0000-0002-4642-105X"},
        ]), {}, input_hashes={})
        self.assertEqual(projection["organisation_award_link_count"], 0)
        self.assertEqual(projection["person_organisation_candidate_count"], 0)
        self.assertEqual(projection["unresolved"][0]["Reason"], "invalid_ror_identifier_shape")

    def test_malformed_orcid_value_is_preserved_without_string_coercion(self):
        raw={"identifier":"0000-0002-4642-105X"}
        projection=build_projection(self.award_payload([
            {"SourceKey":"nhmrc:301","OrganisationROR":None,"LeadORCID":raw},
        ]),{},input_hashes={})
        unresolved=next(row for row in projection['unresolved'] if row['EntityType']=='person')
        self.assertEqual(unresolved['SuppliedIdentifier'],raw)
        self.assertEqual(unresolved['Reason'],'invalid_orcid_checksum_or_shape')

    def test_falsey_malformed_orcid_values_are_not_collapsed_to_missing(self):
        for source_id, raw in [('302', 0), ('303', False), ('304', [])]:
            with self.subTest(source_id=source_id, supplied=raw):
                projection=build_projection(self.award_payload([
                    {"SourceKey":f"nhmrc:{source_id}","OrganisationROR":None,
                     "LeadORCID":raw},
                ]),{},input_hashes={})
                person=next(row for row in projection['unresolved']
                            if row['EntityType']=='person')
                self.assertEqual(person['SuppliedIdentifier'],raw)
                self.assertEqual(person['Reason'],
                                 'invalid_orcid_checksum_or_shape')

    def test_null_and_empty_text_orcid_values_remain_missing(self):
        for source_id, raw in [('305', None), ('306', '')]:
            with self.subTest(source_id=source_id):
                projection=build_projection(self.award_payload([
                    {"SourceKey":f"nhmrc:{source_id}","OrganisationROR":None,
                     "LeadORCID":raw},
                ]),{},input_hashes={})
                person=next(row for row in projection['unresolved']
                            if row['EntityType']=='person')
                self.assertIsNone(person['SuppliedIdentifier'])
                self.assertEqual(person['Reason'],'no_retained_CIA_ORCID')


if __name__ == "__main__":
    unittest.main()

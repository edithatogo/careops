"""Source-map inventories must enumerate all 17 existing providers without activation."""
import json
from pathlib import Path
import unittest

ROOT=Path(__file__).resolve().parents[2]
MANIFEST=ROOT/"portfolio/rims/maps/existing-source-map-manifest.json"
CATALOGUE=ROOT/"portfolio/rims/existing-source-adoption.json"
SCHEMA=ROOT/"portfolio/rims/contracts/field-product-map.schema.json"
KINDS={"string","integer","number","boolean","null","array","object"}
TRANSFORMS={"identity","doi","integer","date"}


class SourceMapTests(unittest.TestCase):
    def test_every_existing_source_is_accounted_for(self):
        manifest=json.loads(MANIFEST.read_text(encoding="utf-8"))
        catalogue=json.loads(CATALOGUE.read_text(encoding="utf-8"))
        listed=[item["source"] for item in manifest["source_maps"]]
        actual=[item["source"] for item in catalogue["sources"]]
        self.assertEqual(len(actual),17)
        self.assertEqual(set(listed),set(actual))
        self.assertEqual(len(listed),len(set(listed)))
        self.assertEqual(manifest["total_sources"],17)

    def test_candidate_maps_explicitly_unverified(self):
        manifest=json.loads(MANIFEST.read_text(encoding="utf-8"))
        mapped=0
        for row in manifest["source_maps"]:
            self.assertFalse(row["native_field_use_verified"])
            self.assertFalse(row["original_complete_provider_schema_verified"])
            self.assertFalse(row["rights_qualified"])
            if not row["recipe_path"]:
                self.assertEqual(row["status"],"await_original_retained_shape")
                continue
            mapped+=1
            mapping=json.loads((ROOT/row["recipe_path"]).read_text(encoding="utf-8"))
            self.assertEqual(mapping["schema"],"careops-rims.field-product-map/1")
            self.assertEqual(mapping["source_id"],row["source"])
            self.assertTrue(mapping["revision"].startswith("candidate-"))
            seen=set()
            for col in mapping["fields"]:
                self.assertTrue(col["source_path"].startswith("/"))
                self.assertNotIn(col["target_field"],seen)
                seen.add(col["target_field"])
                self.assertTrue(set(col["kinds"]).issubset(KINDS))
                self.assertIn(col["transform"],TRANSFORMS)
                self.assertIn(col["cardinality"],("one","many"))
        self.assertEqual(mapped,17)

    def test_all_17_candidate_maps_project_synthetic_record(self):
        import importlib.util
        occ_spec=importlib.util.spec_from_file_location(
            "rims_json_occurrences", ROOT/"portfolio-scripts/rims_json_occurrences.py"
        )
        occ=importlib.util.module_from_spec(occ_spec)
        occ_spec.loader.exec_module(occ)
        prod_spec=importlib.util.spec_from_file_location(
            "rims_source_products", ROOT/"portfolio-scripts/rims_source_products.py"
        )
        prod=importlib.util.module_from_spec(prod_spec)
        prod_spec.loader.exec_module(prod)
        manifest=json.loads(MANIFEST.read_text(encoding="utf-8"))
        for row in manifest["source_maps"]:
            mapping=json.loads((ROOT/row["recipe_path"]).read_text(encoding="utf-8"))
            sample={}
            for col in mapping["fields"]:
                parts=[p for p in col["source_path"].split("/") if p]
                if any(p=="[]" for p in parts):
                    continue
                if col["transform"]=="doi":
                    val="10.1234/syn-example"
                elif col["transform"]=="date":
                    val="2026-12-29"
                elif col["transform"]=="integer":
                    val=2026
                elif "array" in col["kinds"]:
                    val=[]
                elif "object" in col["kinds"]:
                    val={}
                elif "string" in col["kinds"]:
                    val="syn-val"
                elif "boolean" in col["kinds"]:
                    val=True
                else:
                    val=1
                node=sample
                for part in parts[:-1]:
                    node=node.setdefault(part, {})
                node[parts[-1]]=val
            import hashlib
            raw=json.dumps(sample).encode("utf-8")
            projection=occ.expand(
                raw, source_id=row["source"], record_id="rec-syn-001",
                source_sha256=hashlib.sha256(raw).hexdigest(),
                verify_source=lambda *args: True,
            )
            result=prod.project(projection, mapping, verify_map=lambda m: True)
            self.assertEqual(result["source_id"], row["source"])
            self.assertFalse(result["native_publish_authorised"])

    def test_strict_json_schema_references_are_local(self):
        for filename in ("private-json-occurrences.schema.json",
                         "private-field-product.schema.json",
                         "field-product-map.schema.json",
                         "retained-json-batch.schema.json"):
            data=json.loads((ROOT/"portfolio/rims/contracts"/filename).read_text())
            self.assertEqual(data["$schema"],"https://json-schema.org/draft/2020-12/schema")
            self.assertTrue(data["$id"].endswith(filename))
        self.assertEqual(json.loads(SCHEMA.read_text())["additionalProperties"],False)


if __name__=="__main__":
    unittest.main()

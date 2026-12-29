import unittest

from scripts.prepare_collector_resilience import (
    build_ardc_incremental_query,
    build_shared_storage_profile,
    classify_mrff_response,
    plan_dora_incremental_retry,
    validate_arc_page_payload,
)


class CollectorResilienceTests(unittest.TestCase):
    # Finding #4: ARDC incremental cursoring
    def test_ardc_refuses_unbounded_full_catalogue_harvest(self):
        with self.assertRaises(ValueError):
            build_ardc_incremental_query("https://researchdata.example.invalid/api/v2.0/oai")

    def test_ardc_accepts_from_timestamp_or_org_scope(self):
        by_time = build_ardc_incremental_query(
            "https://researchdata.example.invalid/api/v2.0/oai",
            from_timestamp="2026-12-01T00:00:00Z",
            max_pages=10,
            timeout_seconds=45,
        )
        self.assertFalse(by_time["full_catalogue_harvest"])
        self.assertIn("from=2026-12-01T00%3A00%3A00Z", by_time["url"])
        self.assertEqual(by_time["max_pages"], 10)

        by_org = build_ardc_incremental_query(
            "https://researchdata.example.invalid/api/v2.0/oai",
            org_scope="example-org",
        )
        self.assertEqual(by_org["params"]["set"], "example-org")

    def test_ardc_rejects_bad_timestamp_and_non_https(self):
        with self.assertRaises(ValueError):
            build_ardc_incremental_query(
                "http://researchdata.example.invalid/api/v2.0/oai",
                from_timestamp="2026-12-01",
            )
        with self.assertRaises(ValueError):
            build_ardc_incremental_query(
                "https://researchdata.example.invalid/api/v2.0/oai",
                from_timestamp="2026-02-30",
            )
        with self.assertRaises(ValueError):
            build_ardc_incremental_query(
                "https://researchdata.example.invalid/api/v2.0/oai",
                from_timestamp="2026-12-01",
                max_pages=0,
            )

    # Finding #6: MRFF WAF HTML detection and drop-folder fallback
    def test_mrff_classifies_waf_and_empty_responses(self):
        waf = classify_mrff_response(
            200, "<html><body><script>window.location='/_sec/verify?provider=interstitial'</script></body></html>"
        )
        self.assertEqual(waf["classification"], "waf_blocked_fallback_to_drop_folder")
        self.assertTrue(waf["preserve_last_good_archive"])
        self.assertFalse(waf["unattended_scrape_allowed"])

        blocked_403 = classify_mrff_response(403, "Forbidden")
        self.assertEqual(
            blocked_403["classification"], "waf_blocked_fallback_to_drop_folder"
        )

        empty = classify_mrff_response(200, "   ")
        self.assertEqual(empty["classification"], "unexpected_empty")
        self.assertTrue(empty["preserve_last_good_archive"])

    def test_mrff_accepts_normal_inventory_html(self):
        ok = classify_mrff_response(
            200, "<html><body><a href='mrff_grants.xlsx'>MRFF</a></body></html>"
        )
        self.assertEqual(ok["classification"], "ok_inventory")
        self.assertTrue(ok["unattended_scrape_allowed"])

    # Finding #6/#7: DoRA bounded incremental retry
    def test_dora_enforces_crawl_delay_and_bounded_retries(self):
        plan = plan_dora_incremental_retry(
            since_cursor="2026-11-01", max_retries=3, delay_seconds=10
        )
        self.assertTrue(plan["incremental"])
        self.assertEqual(plan["backoff_seconds"], [10, 20, 40])
        self.assertTrue(plan["latch_on_provider_failure"])

        with self.assertRaises(ValueError):
            plan_dora_incremental_retry(since_cursor="2026-11-01", delay_seconds=5)
        with self.assertRaises(ValueError):
            plan_dora_incremental_retry(since_cursor="2026-11-01", max_retries=4)

    # Finding #7: ARC null/empty page rejection
    def test_arc_rejects_null_empty_and_malformed_pages(self):
        for bad in (None, "", "   ", "not-json", [], {}, {"data": None}, {"data": "x"}):
            with self.assertRaises(ValueError):
                validate_arc_page_payload(bad, expected_page=1)

    def test_arc_accepts_valid_page_payload(self):
        res = validate_arc_page_payload('{"data": [{"id": "DP2501"}]}', expected_page=2)
        self.assertEqual(res, {"page": 2, "record_count": 1, "valid": True})

    # Finding #5: Shared storage profile
    def test_shared_storage_rejects_personal_onedrive_and_high_volume_lists(self):
        with self.assertRaises(ValueError):
            build_shared_storage_profile(
                site_url="https://example.invalid/personal/sample"
            )
        with self.assertRaises(ValueError):
            build_shared_storage_profile(
                site_url="https://example.invalid/sites/rims",
                dataset_routes={"GrantConnect Historical Awards": "sharepoint_list"},
            )

    def test_shared_storage_accepts_team_site_with_partitioned_routes(self):
        profile = build_shared_storage_profile(
            site_url="https://example.invalid/sites/rims/",
            backend="sharepoint_library",
        )
        self.assertEqual(profile["site_url"], "https://example.invalid/sites/rims")
        self.assertEqual(
            profile["dataset_routes"]["GrantConnect Historical Awards"],
            "partitioned_parquet_or_json",
        )
        self.assertEqual(
            profile["dataset_routes"]["GrantConnect Confirmed Award Links"],
            "partitioned_parquet_or_json",
        )


if __name__ == "__main__":
    unittest.main()

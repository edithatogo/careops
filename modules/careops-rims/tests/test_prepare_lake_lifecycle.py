import unittest

from scripts.prepare_lake_lifecycle import (
    CANONICAL_CALENDAR_FLOW,
    CANONICAL_CROSSREF_FLOW,
    audit_consume_or_pause,
    build_canonical_flow_register,
    plan_lake_retention,
    plan_notification_cadence,
    validate_portable_pbip_bindings,
)


class LakeLifecycleTests(unittest.TestCase):
    # Finding #8: Consume-or-pause audit
    def test_consume_or_pause_flags_unconsumed_active_collectors(self):
        result = audit_consume_or_pause(
            [
                {
                    "source_id": "src-consumed",
                    "active": True,
                    "silver_bridge_enabled": True,
                    "dynamic_manifest_reader": True,
                },
                {
                    "source_id": "src-bronze-only",
                    "active": True,
                    "silver_bridge_enabled": False,
                    "dynamic_manifest_reader": False,
                },
                {"source_id": "src-paused", "active": False},
            ]
        )
        self.assertEqual(result["keep_active"], ["src-consumed"])
        self.assertEqual(result["already_paused"], ["src-paused"])
        self.assertEqual(
            result["pause_recommended"],
            [
                {
                    "source_id": "src-bronze-only",
                    "missing": ["silver_bridge_enabled", "dynamic_manifest_reader"],
                }
            ],
        )
        self.assertFalse(result["native_changes_applied"])

    # Finding #9: Portable PBIP binding validation
    def test_portable_pbip_bindings_reject_personal_local_and_base64(self):
        bad = validate_portable_pbip_bindings(
            {
                "site": "https://example.invalid/personal/sample",
                "cache": "file:///local-cache/data.json",
                "drive": "C:\\local-cache\\data.json",
                "snapshot": "data:application/json;base64,e30=",
            }
        )
        self.assertFalse(bad["valid"])
        self.assertEqual(len(bad["violations"]), 4)

        good = validate_portable_pbip_bindings(
            {
                "site": "https://example.invalid/sites/rims",
                "manifest": "03 Reporting/latest-manifest.json",
            }
        )
        self.assertTrue(good["valid"])
        self.assertTrue(good["parameterised"])

    # Finding #10: Polling cadence lean-up
    def test_notification_cadence_flags_15min_polling(self):
        high = plan_notification_cadence(
            flow_name="Notifications", frequency="Minute", interval=15
        )
        self.assertEqual(high["action"], "reduce_cadence")

        daily = plan_notification_cadence(
            flow_name="Notifications", frequency="Day", interval=1
        )
        self.assertEqual(daily["action"], "keep")

    # Finding #11: Bounded lake retention and monthly baselines
    def test_lake_retention_keeps_latest_n_and_monthly_baselines(self):
        snaps = [
            {"id": "dec-3", "timestamp": "2026-12-20T00:00:00Z", "status": "committed"},
            {"id": "dec-2", "timestamp": "2026-12-10T00:00:00Z", "status": "committed"},
            {"id": "dec-1", "timestamp": "2026-12-01T00:00:00Z", "status": "committed"},
            {"id": "dec-fail", "timestamp": "2026-12-21T00:00:00Z", "status": "failed"},
            {"id": "nov-2", "timestamp": "2026-11-28T00:00:00Z", "status": "committed"},
            {"id": "nov-1", "timestamp": "2026-11-05T00:00:00Z", "status": "committed"},
        ]
        plan = plan_lake_retention(snaps, keep_latest=2, empty_registry_present=True)
        self.assertEqual(set(plan["retain"]), {"dec-3", "dec-2", "nov-2"})
        self.assertEqual(set(plan["prune"]), {"dec-1", "dec-fail", "nov-1"})
        self.assertTrue(plan["remove_empty_02_registry"])
        self.assertFalse(plan["native_deletions_applied"])

    # Findings #12-#14: Canonical flow register & dedup
    def test_canonical_flow_register_deduplicates_and_enforces_single_writer(self):
        reg = build_canonical_flow_register(
            [
                {"name": "TEST_ONLY_probe", "state": "Stopped"},
                {"name": "Calendar | Signal Classification", "state": "Started"},
                {"name": "Calendar | Signal Deadline", "state": "Started"},
                {"name": "Calendar | Signal Preference", "state": "Started"},
                {"name": CANONICAL_CALENDAR_FLOW, "state": "Started"},
                {"name": "Crossref | Legacy full sync", "state": "Started"},
                {
                    "name": CANONICAL_CROSSREF_FLOW,
                    "state": "Started",
                    "writes_publication_registry": True,
                },
                {
                    "name": "Secondary writer",
                    "state": "Started",
                    "writes_publication_registry": True,
                },
            ]
        )
        self.assertEqual(len(reg["calendar_wrappers_to_merge"]), 3)
        self.assertIn(CANONICAL_CROSSREF_FLOW, reg["surviving"])
        self.assertIn(CANONICAL_CALENDAR_FLOW, reg["surviving"])
        self.assertFalse(reg["single_registry_writer_ok"])
        self.assertFalse(reg["native_changes_applied"])


if __name__ == "__main__":
    unittest.main()

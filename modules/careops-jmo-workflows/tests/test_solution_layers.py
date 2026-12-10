"""Offline tests for Solution Layers audit and careops/chhhs publisher prefix policy."""

import unittest

from intake.solution_layers import audit_solution_layers, validate_publisher_prefix


class SolutionLayersTests(unittest.TestCase):
    def test_public_scope_requires_careops_prefix_and_guards_legacy(self):
        self.assertTrue(validate_publisher_prefix("careops_IntakeProfile", scope="public")["valid"])
        self.assertFalse(validate_publisher_prefix("chhhs_LocalSetting", scope="public")["valid"])
        self.assertFalse(validate_publisher_prefix("jmow_Site", scope="public")["valid"])
        self.assertTrue(validate_publisher_prefix("jmow_Site", scope="public", allow_legacy=True)["valid"])

    def test_private_scope_allows_careops_and_chhhs_prefixes(self):
        self.assertTrue(validate_publisher_prefix("careops_IntakeProfile", scope="private")["valid"])
        self.assertTrue(validate_publisher_prefix("chhhs_LocalSetting", scope="private")["valid"])
        self.assertFalse(validate_publisher_prefix("other_Setting", scope="private")["valid"])

    def test_managed_test_and_prod_pass_with_clean_managed_layer_stack(self):
        components = [
            {
                "componentType": "Workflow",
                "schemaName": "careops_IntakeFlow",
                "componentId": "00000000-0000-0000-0000-000000000001",
                "layers": [
                    {"solutionName": "CareOpsWorkforce", "publisherPrefix": "careops", "managed": True, "isActive": True}
                ],
            }
        ]
        for env in ("managed-test", "prod"):
            res = audit_solution_layers(components, environment=env)
            self.assertEqual(res["status"], "clean")
            self.assertEqual(res["blockingViolations"], [])

    def test_active_unmanaged_layer_in_managed_test_blocks_and_emits_pac_remediation(self):
        comp_id = "00000000-0000-0000-0000-000000000002"
        components = [
            {
                "componentType": "CanvasApp",
                "schemaName": "careops_StaffApp",
                "componentId": comp_id,
                "layers": [
                    {"solutionName": "CareOpsWorkforce", "publisherPrefix": "careops", "managed": True, "isActive": False},
                    {"solutionName": "Active", "publisherPrefix": "chhhs", "managed": False, "isActive": True},
                ],
            }
        ]
        res = audit_solution_layers(components, environment="managed-test")
        self.assertEqual(res["status"], "blocked")
        self.assertEqual(len(res["blockingViolations"]), 1)
        self.assertEqual(
            res["remediationCommands"],
            [f"pac solution delete-active-customization --component-id {comp_id} --component-type CanvasApp"],
        )

    def test_unmanaged_layer_in_dev_is_permitted_and_recorded(self):
        components = [
            {
                "componentType": "EnvironmentVariableDefinition",
                "schemaName": "chhhs_SiteUrl",
                "componentId": "00000000-0000-0000-0000-000000000003",
                "layers": [
                    {"solutionName": "Default", "publisherPrefix": "chhhs", "managed": False, "isActive": True}
                ],
            }
        ]
        res = audit_solution_layers(components, environment="dev")
        self.assertEqual(res["status"], "clean")
        self.assertEqual(len(res["devUnmanaged"]), 1)

    def test_prod_rejects_unapproved_publisher_prefix(self):
        components = [
            {
                "componentType": "Workflow",
                "schemaName": "legacy_Flow",
                "componentId": "00000000-0000-0000-0000-000000000004",
                "layers": [
                    {"solutionName": "LegacySolution", "publisherPrefix": "legacy", "managed": True, "isActive": True}
                ],
            }
        ]
        res = audit_solution_layers(components, environment="prod")
        self.assertEqual(res["status"], "blocked")
        self.assertIn("Unapproved managed publisher prefix", res["blockingViolations"][0]["reason"])


if __name__ == "__main__":
    unittest.main()

from copy import deepcopy
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
import unittest
from uuid import UUID


ROOT = Path(__file__).resolve().parents[2]
spec = spec_from_file_location("rims_outcomes_scorecard",
    ROOT / "portfolio-scripts/rims_outcomes_scorecard.py")
scorecard = module_from_spec(spec)
spec.loader.exec_module(scorecard)


def identifier(key):
    return str(UUID(int=key))


def fixture():
    heading, goal = identifier(1), identifier(2)
    workspace, report, model, card = (identifier(n) for n in (3, 4, 5, 6))
    source_model = identifier(7)
    native_goals = [
        {"id": heading, "scorecardId": card, "name": "Knowledge and reach"},
        {"id": goal, "scorecardId": card, "name": "Publication outputs", "parentId": heading, "owner": "",
         "valueConnection": {"type": "Current", "datasetId": source_model, "query": json.dumps({
             "From": [{"Name": "p", "Entity": "Publication"}],
             "Select": [{"Measure": {"Expression": {"SourceRef": {"Source": "p"}}, "Property": "Qualified count"}}],
         })}},
    ]
    return (
        {"name": scorecard.MODEL_NAME, "reportId": report, "datasetId": model, "groupId": workspace,
         "id": card, "goals": native_goals},
        {"name": scorecard.MODEL_NAME, "datasetId": model, "datasetWorkspaceId": workspace, "id": report},
        {"name": scorecard.MODEL_NAME, "id": model},
        {"value": [{"datasourceType": "Extension", "connectionDetails": {"kind": "Goals"}}]},
        {"groups": [{"name": "Knowledge and reach", "children": [
            {"indicator_id": "K01", "name": "Publication outputs", "report_visual": {
                "table": "Publication", "measure": "Qualified count",
            }, "target": None, "owner": None, "status_rules": None},
        ]}]},
        {"metrics": [{"id": "K01", "label": "Publication outputs"}]},
    )


class ScorecardReconciliationTests(unittest.TestCase):
    def test_normalizes_only_platform_blank_owner_and_omits_native_ids(self):
        captures = fixture()
        outcome = scorecard.reconcile(*captures)
        self.assertEqual(outcome["indicatorCount"], 1)
        self.assertEqual(outcome["groups"][0]["indicators"], [
            {"indicator": "K01", "state": "connected",
             "sourceMeasure": {"table": "Publication", "measure": "Qualified count"}},
        ])
        payload = json.dumps(outcome)
        for key in range(1, 8):
            self.assertNotIn(identifier(key), payload)

    def test_rejects_same_named_but_unrelated_model(self):
        captures = fixture()
        captures[2]["id"] = identifier(99)
        with self.assertRaisesRegex(ValueError, "bindings differ"):
            scorecard.reconcile(*captures)

    def test_refuses_wrong_connected_measure_or_unexpected_owner(self):
        for field in ("binding", "owner"):
            captures = deepcopy(fixture())
            goal = captures[0]["goals"][1]
            if field == "binding":
                goal["valueConnection"]["query"] = goal["valueConnection"]["query"].replace("Qualified count", "Other count")
            else:
                goal["owner"] = identifier(99)
            with self.subTest(field=field), self.assertRaises(ValueError):
                scorecard.reconcile(*captures)

    def test_checked_in_outcomes_manifest_covers_current_source_contract(self):
        contract_dir = ROOT / "modules/careops-rims/contracts"
        snapshot = json.loads((contract_dir / "t18-research-outcomes-model.json").read_bytes())
        dictionary = json.loads((contract_dir / "t18-outcome-indicators.json").read_bytes())
        stewards = json.loads((contract_dir / "t18-scorecard-connections.json").read_bytes())
        indicators = [item for group in snapshot["groups"] for item in group["indicators"]]
        self.assertEqual(snapshot["headingCount"], len(stewards["groups"]))
        self.assertEqual([group["heading"] for group in snapshot["groups"]],
                         [group["name"] for group in stewards["groups"]])
        self.assertEqual(snapshot["indicatorCount"], len(dictionary["metrics"]))
        self.assertEqual({item["indicator"] for item in indicators}, {row["id"] for row in dictionary["metrics"]})
        self.assertEqual(len(indicators), len(dictionary["metrics"]))
        self.assertEqual(snapshot["connectedIndicatorCount"], sum(item["state"] == "connected" for item in indicators))
        children = {item["indicator_id"]: item for group in stewards["groups"] for item in group["children"]}
        for item in indicators:
            with self.subTest(indicator=item["indicator"]):
                visual = children[item["indicator"]]["report_visual"]
                self.assertEqual(item["state"] == "connected", visual is not None)
                if visual is not None:
                    self.assertEqual(item["sourceMeasure"], {
                        "table": visual["table"], "measure": visual["measure"],
                    })

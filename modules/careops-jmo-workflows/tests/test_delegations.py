"""Offline tests for T04 delegation, substitution, and authority resolution."""

from pathlib import Path
import unittest

from intake.delegations import load_rules, resolve_authority

TEMPLATE_PATH = Path(__file__).resolve().parents[1] / "intake" / "delegation_rules.template.json"


def _case(**overrides):
    case = {
        "caseReference": "JMO-T04-001",
        "service": "general-medicine",
        "appointmentScope": "rmo-campaign",
        "fte": 1.0,
    }
    case.update(overrides)
    return case


def _rule(**overrides):
    rule = {
        "ruleId": "RULE-001",
        "role": "delegate",
        "service": "general-medicine",
        "appointmentScope": "rmo-campaign",
        "actions": ["approve", "return"],
        "instrumentRef": "HR-DEL-2026-01",
        "effectiveFrom": "2026-01-01",
        "effectiveTo": "2026-12-31",
        "limits": {"maxFte": 1.0, "monetaryLimit": 250000},
        "primaryHolder": "delegate@example.invalid",
        "substitutes": [
            {
                "holder": "sub-delegate@example.invalid",
                "effectiveFrom": "2026-12-01",
                "effectiveTo": "2026-12-20",
            }
        ],
    }
    rule.update(overrides)
    return rule


class DelegationTests(unittest.TestCase):
    def test_template_register_loads_and_resolves_unassigned_placeholder(self):
        rules = load_rules(TEMPLATE_PATH)
        result = resolve_authority(_case(), action="approve", rules=rules, as_of="2026-12-10")
        self.assertEqual(result["status"], "resolved")
        self.assertEqual(result["assignee"], "UNASSIGNED")
        self.assertEqual(result["instrumentRef"], "INSTRUMENT-TBD")

    def _case_with_amount(**overrides):
        return _case(amount=100000, **overrides)

    def test_resolves_active_rule_with_instrument_and_minimized_packet(self):
        result = resolve_authority(_case(amount=100000), action="approve", rules=[_rule()], as_of="2026-12-10")
        self.assertEqual(result["status"], "resolved")
        self.assertEqual(result["assignee"], "delegate@example.invalid")
        self.assertEqual(set(result["permittedPacket"]), {
            "caseReference",
            "service",
            "appointmentScope",
            "action",
            "instrumentRef",
            "role",
            "ruleId",
            "assignee",
            "isSubstitute",
        })

    def test_returns_on_missing_authority(self):
        result = resolve_authority(_case(service="surgery"), action="approve", rules=[_rule()], as_of="2026-12-10")
        self.assertEqual(result["status"], "returned")
        self.assertEqual(result["reason"], "no-matching-authority")

    def test_returns_on_expired_or_future_authority(self):
        result = resolve_authority(_case(), action="approve", rules=[_rule()], as_of="2027-01-05")
        self.assertEqual(result["status"], "returned")
        self.assertEqual(result["reason"], "authority-expired-or-inactive")

    def test_returns_on_conflicting_active_rules(self):
        r1 = _rule(ruleId="RULE-A")
        r2 = _rule(ruleId="RULE-B")
        result = resolve_authority(_case(), action="approve", rules=[r1, r2], as_of="2026-12-10")
        self.assertEqual(result["status"], "returned")
        self.assertEqual(result["reason"], "conflicting-authority")
        self.assertEqual(result["conflictingRuleIds"], ["RULE-A", "RULE-B"])

    def test_returns_on_fte_or_monetary_limit_exceeded(self):
        result = resolve_authority(_case(amount=300000), action="approve", rules=[_rule()], as_of="2026-12-10")
        self.assertEqual(result["status"], "returned")
        self.assertEqual(result["reason"], "authority-limit-exceeded")

    def test_returns_when_required_limit_input_missing(self):
        result = resolve_authority(_case(), action="approve", rules=[_rule()], as_of="2026-12-10")
        self.assertEqual(result["status"], "returned")
        self.assertEqual(result["reason"], "authority-limit-input-missing")

    def test_resolves_permitted_substitute_within_window_and_rejects_expired_substitute(self):
        ok = resolve_authority(_case(amount=100000), action="approve", rules=[_rule()], as_of="2026-12-10", use_substitute=True)
        self.assertEqual(ok["status"], "resolved")
        self.assertTrue(ok["isSubstitute"])
        self.assertEqual(ok["assignee"], "sub-delegate@example.invalid")

        expired = resolve_authority(_case(amount=100000), action="approve", rules=[_rule()], as_of="2026-12-25", use_substitute=True)
        self.assertEqual(expired["status"], "returned")
        self.assertEqual(expired["reason"], "substitute-unavailable")

    def test_returns_when_overlapping_substitutes_conflict(self):
        rule = _rule(
            substitutes=[
                {"holder": "sub-a@example.invalid", "effectiveFrom": "2026-12-01", "effectiveTo": "2026-12-20"},
                {"holder": "sub-b@example.invalid", "effectiveFrom": "2026-12-05", "effectiveTo": "2026-12-25"},
            ]
        )
        result = resolve_authority(_case(amount=100000), action="approve", rules=[rule], as_of="2026-12-10", use_substitute=True)
        self.assertEqual(result["status"], "returned")
        self.assertEqual(result["reason"], "conflicting-substitute-authority")


if __name__ == "__main__":
    unittest.main()

"""Offline tests for T18/T19 selection and capacity packet evaluation."""

import unittest

from intake.selection_packet import evaluate_selection_packet


def _valid_packet(**overrides):
    packet = {
        "caseReference": "JMO-T18-001",
        "positionId": "POS-MED-01",
        "service": "general-medicine",
        "term": "term-1",
        "supervisionConfirmed": True,
        "capacity": {"confirmed": True, "superseded": False, "availableSlots": 2},
        "panel": {"members": ["chair@example.invalid", "member@example.invalid"], "unresolvedConflicts": []},
        "interview": {"required": True, "scheduledAt": "2026-12-15T09:30:00+10:00"},
        "referees": {
            "requiredCount": 2,
            "received": [
                {"address": "ref-one@example.invalid", "status": "completed"},
                {"address": "ref-two@example.invalid", "status": "completed"},
            ],
        },
        "evidence": {"edition": "2", "current": True},
    }
    packet.update(overrides)
    return packet


class SelectionPacketTests(unittest.TestCase):
    def test_complete_packet_advances_to_recommendation(self):
        result = evaluate_selection_packet(_valid_packet())
        self.assertEqual(result["status"], "ready_for_recommendation")
        self.assertEqual(result["holds"], [])

    def test_superseded_capacity_returns_with_service_manager_owner(self):
        result = evaluate_selection_packet(
            _valid_packet(capacity={"confirmed": True, "superseded": True, "availableSlots": 1})
        )
        self.assertEqual(result["status"], "returned")
        self.assertEqual(result["holds"][0]["owner"], "Service manager")

    def test_unresolved_panel_conflict_returns_with_panel_chair_owner(self):
        result = evaluate_selection_packet(
            _valid_packet(panel={"members": ["chair@example.invalid"], "unresolvedConflicts": ["recusal-pending"]})
        )
        self.assertEqual(result["status"], "returned")
        self.assertEqual(result["holds"][0]["owner"], "Panel chair")

    def test_duplicate_referee_and_stale_evidence_return_with_workforce_lead(self):
        result = evaluate_selection_packet(
            _valid_packet(
                referees={
                    "requiredCount": 2,
                    "received": [
                        {"address": "ref-one@example.invalid", "status": "completed"},
                        {"address": "ref-one@example.invalid", "status": "completed"},
                    ],
                },
                evidence={"edition": "1", "current": False},
            )
        )
        self.assertEqual(result["status"], "returned")
        self.assertEqual({h["owner"] for h in result["holds"]}, {"Workforce lead"})

    def test_interview_requires_brisbane_timezone(self):
        result = evaluate_selection_packet(
            _valid_packet(interview={"required": True, "scheduledAt": "2026-12-15T09:30:00Z"})
        )
        self.assertEqual(result["status"], "returned")
        self.assertEqual(result["holds"][0]["owner"], "Workforce lead")


if __name__ == "__main__":
    unittest.main()

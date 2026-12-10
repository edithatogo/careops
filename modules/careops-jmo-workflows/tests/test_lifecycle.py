"""Offline tests for T31 (assignments/FTE/roster) and T32 (assessments/registration)."""

import unittest

from intake.lifecycle import reconcile_assignments, reconcile_assessment_and_registration


class LifecycleTests(unittest.TestCase):
    def test_split_fte_within_cap_reconciles_with_roster(self):
        assignments = [
            {
                "assignmentRef": "ASG-001",
                "workerRef": "worker-1",
                "service": "general-medicine",
                "term": "term-1",
                "startDate": "2026-02-01",
                "endDate": "2026-04-30",
                "fte": 0.5,
                "revision": 1,
                "state": "active",
            },
            {
                "assignmentRef": "ASG-002",
                "workerRef": "worker-1",
                "service": "emergency",
                "term": "term-1",
                "startDate": "2026-02-01",
                "endDate": "2026-04-30",
                "fte": 0.5,
                "revision": 1,
                "state": "active",
            },
        ]
        roster = [
            {"assignmentRef": "ASG-001", "startDate": "2026-02-01", "endDate": "2026-04-30", "fte": 0.5, "state": "active"},
            {"assignmentRef": "ASG-002", "startDate": "2026-02-01", "endDate": "2026-04-30", "fte": 0.5, "state": "active"},
        ]
        result = reconcile_assignments(assignments, approved_fte_cap=1.0, roster_entries=roster)
        self.assertEqual(result["status"], "reconciled")
        self.assertEqual(result["disagreements"], [])

    def test_dated_term_change_retains_history_and_reconciles(self):
        assignments = [
            {
                "assignmentRef": "ASG-001",
                "workerRef": "worker-1",
                "service": "general-medicine",
                "term": "term-1",
                "startDate": "2026-02-01",
                "endDate": "2026-04-30",
                "fte": 1.0,
                "revision": 1,
                "state": "active",
            },
            {
                "assignmentRef": "ASG-001",
                "workerRef": "worker-1",
                "service": "general-medicine",
                "term": "term-2",
                "startDate": "2026-05-01",
                "endDate": "2026-07-31",
                "fte": 1.0,
                "revision": 2,
                "state": "active",
            },
        ]
        roster = [
            {"assignmentRef": "ASG-001", "startDate": "2026-05-01", "endDate": "2026-07-31", "fte": 1.0, "state": "active"}
        ]
        result = reconcile_assignments(assignments, approved_fte_cap=1.0, roster_entries=roster)
        self.assertEqual(result["status"], "reconciled")
        self.assertEqual(result["current"]["ASG-001"]["term"], "term-2")
        self.assertEqual(len(result["history"]["ASG-001"]), 1)

    def test_competing_capacity_and_overallocated_worker_are_held(self):
        assignments = [
            {
                "assignmentRef": "ASG-001",
                "workerRef": "worker-1",
                "service": "general-medicine",
                "term": "term-1",
                "startDate": "2026-02-01",
                "endDate": "2026-04-30",
                "fte": 0.8,
                "revision": 1,
                "state": "active",
            },
            {
                "assignmentRef": "ASG-002",
                "workerRef": "worker-1",
                "service": "general-medicine",
                "term": "term-1",
                "startDate": "2026-02-01",
                "endDate": "2026-04-30",
                "fte": 0.5,
                "revision": 1,
                "state": "active",
            },
        ]
        roster = [
            {"assignmentRef": "ASG-001", "startDate": "2026-02-01", "endDate": "2026-04-30", "fte": 0.8, "state": "active"},
            {"assignmentRef": "ASG-002", "startDate": "2026-02-01", "endDate": "2026-04-30", "fte": 0.5, "state": "active"},
        ]
        result = reconcile_assignments(assignments, approved_fte_cap=1.0, roster_entries=roster)
        self.assertEqual(result["status"], "held")
        self.assertEqual(len(result["disagreements"]), 2)

    def test_cancellation_mismatch_routes_to_roster_owner(self):
        assignments = [
            {
                "assignmentRef": "ASG-001",
                "workerRef": "worker-1",
                "service": "general-medicine",
                "term": "term-1",
                "startDate": "2026-02-01",
                "endDate": "2026-04-30",
                "fte": 1.0,
                "revision": 1,
                "state": "cancelled",
            }
        ]
        roster = [
            {"assignmentRef": "ASG-001", "startDate": "2026-02-01", "endDate": "2026-04-30", "fte": 1.0, "state": "active"}
        ]
        result = reconcile_assignments(assignments, approved_fte_cap=1.0, roster_entries=roster)
        self.assertEqual(result["status"], "held")
        self.assertEqual(result["disagreements"][0]["owner"], "Roster owner")

    def test_assessment_superseded_and_overdue_tracking(self):
        handoffs = [
            {
                "handoffId": "H-ASSESS-1",
                "kind": "assessment",
                "workerRef": "worker-1",
                "assignmentRef": "ASG-001",
                "authority": "Medical education",
                "sourceEdition": "ed-1",
                "dueAt": "2026-12-01T17:00:00+10:00",
                "revision": 1,
                "supervisorRef": "sup-1",
            },
            {
                "handoffId": "H-ASSESS-2",
                "kind": "assessment",
                "workerRef": "worker-1",
                "assignmentRef": "ASG-001",
                "authority": "Medical education",
                "sourceEdition": "ed-2",
                "dueAt": "2026-12-05T17:00:00+10:00",
                "revision": 2,
                "supervisorRef": "sup-2",
            },
        ]
        result = reconcile_assessment_and_registration(
            handoffs, as_of="2026-12-10T12:00:00+10:00", authoritative_outcomes={}
        )
        self.assertEqual(result["status"], "reconciled")
        self.assertEqual(result["superseded"], ["H-ASSESS-1"])
        self.assertEqual(result["overdue"], ["H-ASSESS-2"])

    def test_registration_reconciles_with_authoritative_outcome_and_acknowledgement(self):
        handoffs = [
            {
                "handoffId": "H-REG-1",
                "kind": "registration",
                "workerRef": "worker-1",
                "assignmentRef": "ASG-001",
                "authority": "Medical administration",
                "sourceEdition": "reg-ed-1",
                "dueAt": "2026-12-20T17:00:00+10:00",
                "revision": 1,
                "acknowledgedAt": "2026-12-09T10:00:00+10:00",
            }
        ]
        outcomes = {"H-REG-1": {"state": "completed", "officialRef": "AHPRA-REF-001"}}
        result = reconcile_assessment_and_registration(
            handoffs, as_of="2026-12-10T12:00:00+10:00", authoritative_outcomes=outcomes
        )
        self.assertEqual(result["status"], "reconciled")
        self.assertEqual(result["items"][0]["status"], "completed")
        self.assertEqual(result["items"][0]["officialRef"], "AHPRA-REF-001")

    def test_uncertain_registration_pathway_held_with_medical_administration(self):
        handoffs = [
            {
                "handoffId": "H-REG-2",
                "kind": "registration",
                "workerRef": "worker-2",
                "assignmentRef": "ASG-002",
                "authority": "Medical administration",
                "sourceEdition": "reg-ed-1",
                "dueAt": "2026-12-20T17:00:00+10:00",
                "revision": 1,
                "pathwayUncertain": True,
            }
        ]
        result = reconcile_assessment_and_registration(
            handoffs, as_of="2026-12-10T12:00:00+10:00", authoritative_outcomes={}
        )
        self.assertEqual(result["status"], "held")
        self.assertEqual(result["held"], ["H-REG-2"])
        self.assertEqual(result["items"][0]["nextOwner"], "Medical administration")


if __name__ == "__main__":
    unittest.main()

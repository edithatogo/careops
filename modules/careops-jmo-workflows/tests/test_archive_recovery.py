"""Offline tests for T17 archive, restore, protected-key guard, and target-switch checks."""

import unittest

from intake.archive_recovery import (
    PROTECTED_KEYS,
    guard_mutation,
    reconcile_target_switch,
    restore_and_replay,
    snapshot_digest,
    transition_state,
)


def _sample_app(**overrides):
    record = {
        "IntakeKey": "forms/00000000-0000-0000-0000-000000000001/101",
        "CaseReference": "JMO-T17-001",
        "SourceFormId": "fictional-form-001",
        "ReferencePrefix": "JMO",
        "CanonicalKey": "canon/jmo-t17-001",
        "RecordState": "Open",
        "SourceSnapshot": '{"service":"general-medicine","term":"term-1"}',
    }
    record.update(overrides)
    record.setdefault("ProvenanceHash", snapshot_digest(record))
    return record


class ArchiveRecoveryTests(unittest.TestCase):
    def test_protected_keys_survive_withdrawal_archive_and_restore(self):
        app = _sample_app()
        withdrawn = transition_state(
            app, "Withdrawn", actor="workforce-records@example.invalid", reason="Applicant withdrew"
        )
        archived = transition_state(
            withdrawn, "Archived", actor="workforce-records@example.invalid", reason="Retention archive"
        )
        restored = transition_state(
            archived, "Open", actor="workforce-records@example.invalid", reason="Authorised reopen"
        )
        for key in PROTECTED_KEYS:
            self.assertEqual(restored[key], app[key])
        self.assertEqual(restored["SourceSnapshot"], app["SourceSnapshot"])
        self.assertEqual(len(restored["StateHistory"]), 3)

    def test_hard_delete_and_protected_key_change_are_denied(self):
        app = _sample_app()
        with self.assertRaises(PermissionError):
            guard_mutation(app, hard_delete=True)
        for key in PROTECTED_KEYS:
            mutated = dict(app, **{key: "tampered-value"})
            with self.assertRaises(PermissionError):
                guard_mutation(app, mutated)
        with self.assertRaises(PermissionError):
            guard_mutation(app, dict(app, SourceSnapshot='{"service":"tampered"}'))
        self.assertTrue(guard_mutation(app, dict(app, RecordState="Archived")))

    def test_restore_and_delayed_replay_preserve_single_application_and_valid_tasks(self):
        app = _sample_app(RecordState="Open")
        task = {"IntakeKey": "task/jmo-t17-001/1", "ApplicationIntakeKey": app["IntakeKey"], "State": "Open"}
        bundle = {"applications": [app, dict(app)], "tasks": [task, dict(task)]}
        replay = [
            {"kind": "intake", "IntakeKey": app["IntakeKey"]},
            {"kind": "task", "IntakeKey": task["IntakeKey"], "ApplicationIntakeKey": app["IntakeKey"]},
        ]
        result = restore_and_replay(bundle, replay)
        self.assertEqual(len(result["applications"]), 1)
        self.assertEqual(len(result["tasks"]), 1)
        self.assertEqual(result["quarantined"], [])
        self.assertEqual([o["disposition"] for o in result["replayOutcomes"]], ["Reused", "Reused"])

    def test_archived_or_withdrawn_case_suppresses_new_tasks_on_replay(self):
        archived = _sample_app(RecordState="Archived")
        withdrawn = _sample_app(
            IntakeKey="forms/00000000-0000-0000-0000-000000000002/102",
            CaseReference="JMO-T17-002",
            CanonicalKey="canon/jmo-t17-002",
            RecordState="Withdrawn",
        )
        withdrawn["ProvenanceHash"] = snapshot_digest(withdrawn)
        bundle = {"applications": [archived, withdrawn], "tasks": []}
        replay = [
            {"kind": "intake", "IntakeKey": archived["IntakeKey"]},
            {"kind": "task", "IntakeKey": "task/new-1", "ApplicationIntakeKey": archived["IntakeKey"]},
            {"kind": "task", "IntakeKey": "task/new-2", "ApplicationIntakeKey": withdrawn["IntakeKey"]},
        ]
        result = restore_and_replay(bundle, replay)
        self.assertEqual(result["tasks"], [])
        self.assertEqual([o["disposition"] for o in result["replayOutcomes"]], ["Closed", "Closed", "Closed"])

    def test_target_switch_held_when_prior_writer_not_closed(self):
        app = _sample_app()
        inv = {"sourceBindings": ["fictional-form-001"], "applications": [app], "tasks": []}
        result = reconcile_target_switch(inv, inv, prior_writer_state="active")
        self.assertEqual(result["status"], "held")
        self.assertTrue(result["keepPriorRoute"])

    def test_target_switch_quarantines_unverifiable_origins_and_keeps_prior_route(self):
        good = _sample_app()
        bad = _sample_app(
            IntakeKey="forms/unknown/999",
            CaseReference="JMO-T17-999",
            SourceFormId="unapproved-form-999",
            CanonicalKey="canon/jmo-t17-999",
        )
        bad["ProvenanceHash"] = snapshot_digest(bad)
        src = {"sourceBindings": ["fictional-form-001"], "applications": [good], "tasks": []}
        dst = {"applications": [good, bad], "tasks": []}
        result = reconcile_target_switch(src, dst, prior_writer_state="closed")
        self.assertEqual(result["status"], "held")
        self.assertTrue(result["keepPriorRoute"])
        self.assertEqual(len(result["quarantined"]), 1)

    def test_target_switch_reconciles_clean_closed_writer_inventories(self):
        app = _sample_app()
        task = {"IntakeKey": "task/jmo-t17-001/1", "ApplicationIntakeKey": app["IntakeKey"]}
        src = {"sourceBindings": ["fictional-form-001"], "applications": [app], "tasks": [task]}
        dst = {"applications": [dict(app)], "tasks": [dict(task)]}
        result = reconcile_target_switch(src, dst, prior_writer_state="closed")
        self.assertEqual(result["status"], "reconciled")
        self.assertFalse(result["keepPriorRoute"])
        self.assertEqual(result["matched"], [app["IntakeKey"]])

    def test_target_switch_detects_missing_and_conflicting_records(self):
        app1 = _sample_app()
        app2 = _sample_app(
            IntakeKey="forms/00000000-0000-0000-0000-000000000002/102",
            CaseReference="JMO-T17-002",
            CanonicalKey="canon/jmo-t17-002",
        )
        app2["ProvenanceHash"] = snapshot_digest(app2)
        tampered_app1 = dict(app1, CaseReference="JMO-T17-DIFF")
        tampered_app1["ProvenanceHash"] = snapshot_digest(tampered_app1)
        src = {"sourceBindings": ["fictional-form-001"], "applications": [app1, app2], "tasks": []}
        dst = {"applications": [tampered_app1], "tasks": []}
        result = reconcile_target_switch(src, dst, prior_writer_state="closed")
        self.assertEqual(result["status"], "held")
        self.assertTrue(result["keepPriorRoute"])
        self.assertEqual(result["missingInDestination"], [app2["IntakeKey"]])
        self.assertEqual(len(result["keyConflicts"]), 1)


if __name__ == "__main__":
    unittest.main()

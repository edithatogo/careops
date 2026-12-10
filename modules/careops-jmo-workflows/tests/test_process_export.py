"""Verify the minimum-necessary, replay-safe case-event projection."""

import json
import unittest
from datetime import datetime

from intake.process_export import project

SECRET = bytes(range(32))
CASE = "JMO-FICT-1001"


def saved(revision, state, created):
    stream = "decision/12"
    return {
        "IntakeKey": f"{stream}/{revision}",
        "Stream": stream,
        "Sequence": revision,
        "CaseReference": CASE,
        "State": state,
        "Created": created,
        "Actor": "officer@example.invalid",
        "Reason": "restricted fixture note",
        "EvidenceRef": "restricted/path",
        "Service": "restricted-service",
    }


FIRST = saved(1, "recommended", "2026-12-01T09:00:00+10:00")
RETURN = saved(2, "returned", "2026-12-01T09:30:00+10:00")
APPROVAL = saved(4, "approved", "2026-12-01T10:00:00+10:00")
CORRECTION = saved(5, "declined", "2026-12-01T10:15:00+10:00")


class ProcessExportTests(unittest.TestCase):
    def test_late_events_and_identical_replay_reconcile_to_the_same_log(self):
        log = project([FIRST, RETURN, APPROVAL], "fictional", SECRET)
        self.assertEqual(log, project([APPROVAL, FIRST, RETURN, FIRST], "fictional", SECRET))
        self.assertEqual(len(log["objects"]), 1)
        self.assertEqual(
            [row["event_type"] for row in log["events"]],
            ["jmo.decision.submitted", "jmo.decision.returned", "jmo.decision.decided"],
        )
        start, returned, _ = (datetime.fromisoformat(row["timestamp_utc"]) for row in log["events"])
        self.assertEqual((returned - start).total_seconds(), 1800)

    def test_later_correction_keeps_the_superseded_event_and_replays_stably(self):
        log = project([FIRST, RETURN, APPROVAL, CORRECTION], "fictional", SECRET)
        replay = project([CORRECTION, APPROVAL, FIRST, RETURN, CORRECTION], "fictional", SECRET)
        self.assertEqual(log, replay)
        self.assertEqual(
            [event["qualifiers"]["revision"] for event in log["events"]],
            [1, 2, 4, 5],
        )
        self.assertEqual(
            [event["qualifiers"]["outcome"] for event in log["events"]],
            ["recommended", "returned", "approved", "declined"],
        )
        self.assertEqual(len({event["event_id"] for event in log["events"]}), 4)
        self.assertEqual(len({tuple(event["object_ids"]) for event in log["events"]}), 1)

    def test_projection_excludes_staff_and_case_details(self):
        log = project(
            [FIRST, {"State": "evidence-registered", "Actor": "other@example.invalid"}],
            "fictional",
            SECRET,
        )
        encoded = json.dumps(log)
        for value in (CASE, "example.invalid", "restricted", FIRST["IntakeKey"]):
            self.assertNotIn(value, encoded)
        self.assertEqual(len(log["events"]), 1)
        self.assertNotEqual(log["log_id"], project([FIRST], "other-source", SECRET)["log_id"])

    def test_case_and_event_keys_are_stable_pseudonyms_for_distinct_cases(self):
        other = saved(1, "recommended", "2026-12-01T09:05:00+10:00") | {
            "CaseReference": "JMO-FICT-2002",
            "Stream": "decision/13",
            "IntakeKey": "decision/13/1",
        }
        log = project([FIRST, other], "fictional", SECRET)
        replay = project([other, FIRST], "fictional", SECRET)
        self.assertEqual(log, replay)
        self.assertEqual(len(log["objects"]), 2)
        self.assertEqual(len({event["event_id"] for event in log["events"]}), 2)
        self.assertEqual(len({tuple(event["object_ids"]) for event in log["events"]}), 2)
        encoded = json.dumps(log)
        for value in (
            CASE,
            "JMO-FICT-2002",
            FIRST["IntakeKey"],
            other["IntakeKey"],
        ):
            self.assertNotIn(value, encoded)

    def test_same_saved_slot_with_conflicting_outcome_or_missing_time_is_held(self):
        with self.assertRaisesRegex(ValueError, "conflicting"):
            project([FIRST, FIRST | {"State": "declined"}], "fictional", SECRET)
        with self.assertRaisesRegex(ValueError, "explicit time zone"):
            project([FIRST | {"Created": "2026-12-01T09:00:00"}], "fictional", SECRET)
        with self.assertRaisesRegex(ValueError, "revision key"):
            project([FIRST | {"Sequence": 9}], "fictional", SECRET)

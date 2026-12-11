"""Fictional-only acceptance checks for the optional agreement projection."""
import unittest
from datetime import datetime, timedelta, timezone
from itertools import permutations
from typing import cast
from unittest.mock import patch

from reference.docusign_reconciliation import (
    _canonical_time,
    _csv_cell,
    project,
    restore_projection,
    snapshot_projection,
    validate_capture_receipt,
)


def key(letter: str) -> str:
    return letter * 64


def observation(letter: str, *, source: str = "platform", subject: str = "envelope",
                status: str = "completed", day: int = 2, account: str | None = "a",
                identity: str = "verified-origin") -> dict[str, object]:
    return {
        "schemaVersion": 1, "source": source, "sourceScope": key("b"),
        "observationKey": key(letter),
        "accountKey": key(account) if account is not None and account != "" else None,
        "envelopeKey": key("e"), "identityBasis": identity, "subjectKind": subject,
        "status": status, "eventAt": f"2026-01-{day:02d}T00:00:00Z",
        "observedAt": "2026-01-05T00:00:00Z",
    }


def receipt() -> dict[str, object]:
    return {
        "schemaVersion": 1, "status": "closed-candidate", "scopeHash": key("a"),
        "sourceSnapshotHash": key("b"), "runKey": key("c"),
        "includedPartitions": [key("d")], "excludedPartitions": [{"partitionKey": key("e"), "reason": "out-of-scope"}],
        "partitions": [{"partitionKey": key("d"), "pages": 2, "candidates": 5,
                        "accepted": 3, "duplicates": 1, "excluded": 1,
                        "deadLetters": 0, "exhausted": True, "readErrors": 0}],
        "replay": {"runKey": key("f"), "scopeHash": key("a"),
                   "sourceSnapshotHash": key("b"), "newIdentities": 0,
                   "exhausted": True, "readErrors": 0, "deadLetters": 0,
                   "accountedCandidates": 5,
                   "partitions": [{"partitionKey": key("d"), "pages": 1,
                                   "candidates": 5, "accepted": 0, "duplicates": 4,
                                   "excluded": 1, "deadLetters": 0,
                                   "exhausted": True, "readErrors": 0}]},
    }


class ReconciliationTests(unittest.TestCase):
    def test_canonical_timestamp_refuses_naive_and_non_utc_values(self) -> None:
        for value in (datetime(2026, 1, 2),
                      datetime(2026, 1, 2, tzinfo=timezone(timedelta(hours=1)))):
            with self.subTest(value=value), self.assertRaises(ValueError):
                _canonical_time(value)

    def test_nonterminal_and_equal_time_conflicting_states(self) -> None:
        sent = observation("1", status="sent")
        self.assertEqual(project([sent])[0]["platformStatus"], "sent")
        self.assertFalse(project([sent])[0]["completionVerified"])
        rows = [sent, observation("2", status="delivered")]
        self.assertEqual(project(rows)[0]["platformStatus"], "conflict")
        self.assertTrue(project(rows)[0]["reviewRequired"])

    def test_earliest_trusted_observation_is_order_independent_not_a_store_write(self) -> None:
        first = observation("1")
        later = {**first, "observedAt": "2026-01-06T00:00:00Z"}
        expected = snapshot_projection([first])
        self.assertEqual(snapshot_projection([later, first]), expected)
        self.assertEqual(snapshot_projection([first, later]), expected)

    def test_order_and_duplicate_invariance(self) -> None:
        sent = observation("1", status="sent", day=1)
        complete = observation("2")
        email = observation("3", source="email")
        expected = project([sent, complete, email])
        self.assertEqual(len(expected), 1)
        self.assertTrue(expected[0]["completionVerified"])
        self.assertEqual(expected[0]["observationCount"], 3)
        self.assertEqual(expected[0]["governanceStatus"], "unassessed")
        self.assertEqual(expected[0]["recordsStatus"], "unassessed")
        for ordering in permutations([sent, complete, email, complete]):
            self.assertEqual(project(ordering), expected)

    def test_recipient_completion_and_email_claim_do_not_complete_envelope(self) -> None:
        rows = project([observation("1", subject="recipient"),
                        observation("2", source="email")])
        self.assertFalse(rows[0]["completionVerified"])
        self.assertEqual(rows[0]["platformStatus"], "unknown")

    def test_unresolved_email_and_cross_account_never_merge(self) -> None:
        rows = project([observation("1"), observation("2", account="c"),
                        observation("3", source="email", account=None,
                                    identity="unresolved")])
        self.assertEqual(len(rows), 3)
        self.assertEqual(sum(bool(row["completionVerified"]) for row in rows), 2)

    def test_conflicting_terminal_states_hold_completion(self) -> None:
        rows = project([observation("1"), observation("2", status="voided", day=3)])
        self.assertFalse(rows[0]["completionVerified"])
        self.assertTrue(rows[0]["reviewRequired"])

    def test_newer_nonterminal_after_terminal_is_exception_not_regression(self) -> None:
        row = project([observation("1"), observation("2", status="sent", day=3)])[0]
        self.assertTrue(row["reviewRequired"])
        self.assertFalse(row["completionVerified"])
        self.assertEqual(row["platformStatus"], "conflict")

    def test_later_completion_does_not_hide_intermediate_reopening(self) -> None:
        rows = [observation("1"), observation("2", status="sent", day=3),
                observation("3", day=4)]
        for ordering in permutations(rows):
            projected = project(ordering)[0]
            self.assertEqual(projected["platformStatus"], "conflict")
            self.assertFalse(projected["completionVerified"])

    def test_contradictory_email_terminal_claim_is_exception(self) -> None:
        row = project([observation("1"),
                       observation("2", source="email", status="declined")])[0]
        self.assertTrue(row["reviewRequired"])
        self.assertFalse(row["completionVerified"])

    def test_replayed_event_observation_time_can_change_without_new_identity(self) -> None:
        first = observation("1")
        later = {**first, "observedAt": "2026-01-06T00:00:00Z"}
        self.assertEqual(project([first, later]), project([first]))

    def test_equivalent_utc_timestamp_spellings_have_identical_snapshot(self) -> None:
        first = observation("1")
        same_instant = dict(first, eventAt="2026-01-02T00:00:00.000Z",
                            observedAt="2026-01-05T00:00:00.0Z")
        self.assertEqual(snapshot_projection([first, same_instant]),
                         snapshot_projection([same_instant, first]))
        self.assertEqual(snapshot_projection([first]), snapshot_projection([same_instant]))

    def test_conflicting_reuse_of_observation_key_refused(self) -> None:
        with self.assertRaises(ValueError):
            project([observation("1"), observation("1", status="voided")])

    def test_unknown_raw_fields_and_unqualified_origin_refused(self) -> None:
        for row in [dict(observation("1"), raw="not allowed"),
                    observation("1", account=None, identity="unresolved"),
                    dict(observation("1"), observedAt="2026-01-01T00:00:00Z"),
                    dict(observation("1"), eventAt="2026-02-30T00:00:00Z")]:
            with self.subTest(row=row), self.assertRaises(ValueError):
                project([row])


class CaptureReceiptTests(unittest.TestCase):
    def test_duplicate_exclusions_with_distinct_reasons_refused(self) -> None:
        value = receipt()
        value["excludedPartitions"] = [
            {"partitionKey": key("e"), "reason": "out-of-scope"},
            {"partitionKey": key("e"), "reason": "approved-exclusion"},
        ]
        with self.assertRaises(ValueError):
            validate_capture_receipt(value)

    def test_replay_duplicate_count_alone_must_match(self) -> None:
        value = receipt()
        replay = cast(dict[str, object], value["replay"])
        partitions = cast(list[dict[str, object]], replay["partitions"])
        partitions[0]["duplicates"] = 3
        with self.assertRaises(ValueError):
            validate_capture_receipt(value)

    def test_closed_scoped_candidate_accounted_for(self) -> None:
        result = validate_capture_receipt(receipt())
        self.assertEqual(result["candidateCount"], 5)
        self.assertEqual(result["acceptedCount"], 3)
        self.assertFalse(result["nativeCoverageVerified"])

    def test_partial_scope_and_bad_replay_refused(self) -> None:
        good = receipt()
        partition = {"partitionKey": key("d"), "pages": 2, "candidates": 5,
                     "accepted": 3, "duplicates": 1, "excluded": 1,
                     "deadLetters": 0, "exhausted": True, "readErrors": 0}
        replay = {"runKey": key("f"), "scopeHash": key("a"),
                  "sourceSnapshotHash": key("b"), "newIdentities": 0,
                  "exhausted": True, "readErrors": 0, "deadLetters": 0,
                  "accountedCandidates": 5,
                  "partitions": [dict(partition, pages=1, accepted=0, duplicates=4)]}
        bad = [dict(good, partitions=[]), dict(good, includedPartitions=[key("d"), key("f")]),
               dict(good, partitions=[partition, partition]),
               dict(good, excludedPartitions=[{"partitionKey": key("d"), "reason": "out-of-scope"}]),
               dict(good, partitions=[dict(partition, exhausted=False)]),
               dict(good, partitions=[dict(partition, accepted=2)]), dict(good, partitions=[dict(partition, pages=True)]),
               dict(good, partitions=[dict(partition, readErrors=1)]),
               dict(good, partitions=[dict(partition, deadLetters=1, excluded=0)]),
               dict(good, replay=dict(replay, newIdentities=1)),
               dict(good, replay=dict(replay, scopeHash=key("f"))),
               dict(good, replay=dict(replay, runKey=key("c"))),
               dict(good, replay=dict(replay, accountedCandidates=4)),
               dict(good, replay=dict(replay, sourceSnapshotHash=key("d"))),
               dict(good, replay=dict(replay, partitions=[])),
               dict(good, replay=dict(replay, partitions=[dict(partition, accepted=1,
                                                               duplicates=3)])),
               dict(good, replay=dict(replay, partitions=[dict(partition, accepted=0,
                                                               duplicates=5, excluded=0)])),
               dict(good, rawPayload="not allowed")]
        for item in bad:
            with self.subTest(item=item), self.assertRaises(ValueError):
                validate_capture_receipt(item)

    def test_replay_requires_each_partition_not_just_matching_aggregate(self) -> None:
        good = receipt()
        original = {"partitionKey": key("d"), "pages": 2, "candidates": 5,
                    "accepted": 3, "duplicates": 1, "excluded": 1,
                    "deadLetters": 0, "exhausted": True, "readErrors": 0}
        good["includedPartitions"] = [key("d"), key("9")]
        good["partitions"] = [original, dict(original, partitionKey=key("9"))]
        replay_partition = dict(original, accepted=0, duplicates=4)
        replay = {"runKey": key("f"), "scopeHash": key("a"),
                  "sourceSnapshotHash": key("b"), "newIdentities": 0,
                  "exhausted": True, "readErrors": 0, "deadLetters": 0,
                  "accountedCandidates": 10}
        good["replay"] = dict(replay, partitions=[replay_partition,
                                                   dict(replay_partition, partitionKey=key("9"))])
        self.assertEqual(validate_capture_receipt(good)["partitionCount"], 2)
        for parts in ([replay_partition, replay_partition],
                      [dict(replay_partition, candidates=10, duplicates=9)],
                      [dict(replay_partition, candidates=6, duplicates=5),
                       dict(replay_partition, partitionKey=key("9"), candidates=4, duplicates=3)]):
            with self.subTest(parts=parts), self.assertRaises(ValueError):
                validate_capture_receipt(dict(good, replay=dict(replay, partitions=parts)))


class ProjectionSnapshotTests(unittest.TestCase):
    def test_csv_formula_escaping_and_nonstring_values(self) -> None:
        for value in ("=1+1", "  +1", "-2", "@example"):
            with self.subTest(value=value):
                self.assertEqual(_csv_cell(value), "'" + value)
        self.assertEqual(_csv_cell("ordinary"), "ordinary")
        self.assertEqual(_csv_cell(["completed"]), '["completed"]')
        self.assertEqual(_csv_cell(4), 4)

    def test_restore_rejects_bad_types_nonobject_rows_and_oversized_package(self) -> None:
        snapshot = snapshot_projection([observation("1")])
        wrong_type = {**snapshot, "manifest.json": "not bytes"}
        with self.assertRaises(ValueError):
            restore_projection(wrong_type)
        for raw in (b"{}", b"[1]"):
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                restore_projection({**snapshot, "observations.json": raw})
        with (patch("reference.docusign_reconciliation.MAX_SNAPSHOT_BYTES", 1),
              self.assertRaises(ValueError)):
            restore_projection(snapshot)

    def test_creation_and_restore_share_manifest_inclusive_size_bound(self) -> None:
        snapshot = snapshot_projection([])
        total = sum(map(len, snapshot.values()))
        with patch("reference.docusign_reconciliation.MAX_SNAPSHOT_BYTES", total):
            self.assertEqual(snapshot_projection([]), snapshot)
            self.assertEqual(restore_projection(snapshot), [])
        with patch("reference.docusign_reconciliation.MAX_SNAPSHOT_BYTES", total - 1):
            with self.assertRaisesRegex(ValueError, "Projection snapshot exceeds reference size bound"):
                snapshot_projection([])
            with self.assertRaisesRegex(ValueError, "Projection snapshot exceeds reference size bound"):
                restore_projection(snapshot)

    def test_snapshot_is_deterministic_and_restore_recomputes_projection(self) -> None:
        rows = [observation("1", status="sent", day=1), observation("2")]
        snapshot = snapshot_projection(rows)
        self.assertEqual(snapshot, snapshot_projection([rows[1], rows[0], rows[1]]))
        self.assertIn(b"agreementKey", snapshot["agreements.csv"])
        self.assertEqual(restore_projection(snapshot), project(rows))

    def test_corrupt_or_missing_member_refused(self) -> None:
        snapshot = snapshot_projection([observation("1")])
        for name in snapshot:
            changed = dict(snapshot)
            changed[name] += b"\n"
            with self.subTest(name=name), self.assertRaises(ValueError):
                restore_projection(changed)
        del snapshot["agreements.csv"]
        with self.assertRaises(ValueError):
            restore_projection(snapshot)

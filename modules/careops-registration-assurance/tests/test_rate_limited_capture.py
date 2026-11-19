"""Exercise one rate-limited capture path against fictional replies."""

from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta
from email.utils import format_datetime
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from threading import Event
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from registration_assurance.rate_limited_capture import (  # noqa: E402
    CaptureLimits,
    FictionalCapture,
    FictionalReply,
)


class RateLimitedCaptureTests(unittest.TestCase):
    def setUp(self) -> None:
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.store = Path(directory.name) / "capture.sqlite"
        self.start = self.now = datetime(2030, 1, 1, tzinfo=UTC)
        self.calls: list[datetime] = []

    def initialise(self, requests: int = 2, attempts: int = 3) -> FictionalCapture:
        self.limits = CaptureLimits(
            requests_per_window=requests, window_seconds=30, spacing_seconds=2,
            retry_delay_seconds=7, max_attempts=attempts,
        )
        return FictionalCapture.create(self.store, limits=self.limits, clock=self.clock)

    def reopen(self) -> FictionalCapture:
        return FictionalCapture(self.store, limits=self.limits, clock=self.clock)

    def clock(self) -> datetime:
        return self.now

    def advance(self, seconds: int) -> None:
        self.now += timedelta(seconds=seconds)

    def success(self) -> FictionalReply:
        self.calls.append(self.now)
        return FictionalReply(200, observation_ref="test:observation")

    def test_work_shares_window_spacing_and_page_budget(self) -> None:
        capture = self.initialise()
        self.assertEqual(capture.run("test:scheduled", respond=self.success).state, "captured")
        second = self.reopen().run("test:on-demand", respond=self.success)
        self.assertEqual(second.state, "deferred")
        self.assertEqual(second.next_eligible_at, self.start + timedelta(seconds=2))

        self.advance(2)
        self.assertEqual(capture.run("test:on-demand", respond=self.success).state, "captured")
        self.advance(2)
        page = self.reopen().run("test:scheduled", page=2, respond=self.success)
        self.assertEqual(page.state, "deferred")
        self.assertEqual(page.next_eligible_at, self.start + timedelta(seconds=30))
        self.assertEqual(len(self.calls), 2)

        self.advance(26)
        self.assertEqual(capture.run("test:scheduled", page=2, respond=self.success).state, "captured")
        self.assertEqual(len(self.calls), 3)

    def test_completed_capture_replays_original_receipt_without_dispatch(self) -> None:
        capture = self.initialise()
        first = capture.run("test:check", respond=self.success)
        self.advance(300)
        replay = self.reopen().run("test:check", respond=self.success)
        self.assertEqual(replay.state, "captured")
        self.assertEqual(replay.observation_ref, first.observation_ref)
        self.assertEqual(replay.captured_at, self.start)
        self.assertFalse(replay.attempted)
        self.assertEqual(self.calls, [self.start])

    def test_timed_retry_waits_for_cooldown_and_local_window_across_restart(self) -> None:
        capture = self.initialise(requests=1)
        first = capture.run("test:queued", respond=lambda: FictionalReply(429, retry_after="10"))
        self.assertTrue(first.attempted)
        self.assertEqual(first.state, "throttled")
        self.assertEqual(first.next_eligible_at, self.start + timedelta(seconds=30))
        self.advance(10)
        for check in ("test:queued", "test:different-check"):
            held = self.reopen().run(check, respond=self.success)
            self.assertEqual(held.state, "deferred")
            self.assertEqual(held.next_eligible_at, first.next_eligible_at)
        self.assertEqual(self.calls, [])
        self.advance(20)
        self.assertEqual(self.reopen().run("test:queued", respond=self.success).state, "captured")

    def test_http_date_holds_other_work_after_local_capacity_returns(self) -> None:
        capture = self.initialise()
        retry_at = self.start + timedelta(seconds=40)
        response = FictionalReply(429, retry_after=format_datetime(retry_at, usegmt=True))
        self.assertEqual(
            capture.run("test:first", respond=lambda: response).next_eligible_at, retry_at,
        )
        self.advance(30)
        held = self.reopen().run("test:other", respond=self.success)
        self.assertEqual(held.state, "deferred")
        self.assertEqual(held.next_eligible_at, retry_at)
        self.advance(10)
        self.assertEqual(capture.run("test:other", respond=self.success).state, "captured")

    def test_retry_after_outside_clock_range_keeps_scope_held(self) -> None:
        capture = self.initialise()
        response = FictionalReply(429, retry_after="9" * 40)
        result = capture.run("test:long-cooldown", respond=lambda: response)
        self.assertEqual(result.state, "throttled")
        self.assertIsNone(result.next_eligible_at)
        self.now = datetime.max.replace(tzinfo=UTC)
        held = self.reopen().run("test:other", respond=self.success)
        self.assertEqual(held.state, "deferred")
        self.assertEqual(self.calls, [])

    def test_missing_or_invalid_header_uses_bounded_fallback_and_attempt_budget(self) -> None:
        capture = self.initialise(requests=5, attempts=2)
        for header in (None, "not a delay"):
            response = capture.run(
                "test:limited", respond=lambda header=header: FictionalReply(429, retry_after=header),
            )
            self.assertEqual(response.state, "throttled")
            self.assertEqual(response.next_eligible_at, self.now + timedelta(seconds=7))
            self.assertEqual(
                self.reopen().run("test:different", respond=self.success).state, "deferred",
            )
            self.advance(7)
        self.assertEqual(
            capture.run("test:limited", respond=self.success).state, "retry_exhausted",
        )
        self.assertEqual(self.calls, [])
        self.assertEqual(capture.run("test:different", respond=self.success).state, "captured")

    def test_overlap_is_serial_and_completion_keeps_spacing_conservative(self) -> None:
        capture = self.initialise()
        entered, release = Event(), Event()

        def slow_fixture() -> FictionalReply:
            entered.set()
            if not release.wait(5):
                raise RuntimeError("test fixture did not release")
            return self.success()

        with ThreadPoolExecutor(max_workers=1) as pool:
            first = pool.submit(capture.run, "test:first", respond=slow_fixture)
            try:
                self.assertTrue(entered.wait(5))
                self.advance(35)
                for check in ("test:first", "test:recovery"):
                    self.assertEqual(
                        self.reopen().run(check, respond=self.success).state, "in_flight",
                    )
                self.assertEqual(self.calls, [])
            finally:
                release.set()
            self.assertEqual(first.result(timeout=5).state, "captured")

        deferred = self.reopen().run("test:recovery", respond=self.success)
        self.assertEqual(deferred.state, "deferred")
        self.assertEqual(deferred.next_eligible_at, self.now + timedelta(seconds=2))

    def test_uncertain_attempt_is_charged_and_never_replayed_as_success(self) -> None:
        capture = self.initialise(requests=1)

        def timeout() -> FictionalReply:
            self.calls.append(self.now)
            raise TimeoutError

        first = capture.run("test:timed-out", respond=timeout)
        replay = self.reopen().run("test:timed-out", respond=self.success)
        self.assertEqual(first.state, "needs_reconciliation")
        self.assertTrue(first.attempted)
        self.assertEqual(replay.state, first.state)
        self.assertIsNone(replay.captured_at)
        self.assertFalse(replay.attempted)
        self.assertEqual(
            capture.run("test:other", respond=self.success).state, "deferred",
        )
        self.assertEqual(self.calls, [self.start])

    def test_interrupted_dispatch_remains_held_after_restart(self) -> None:
        capture = self.initialise()

        def interrupt() -> FictionalReply:
            raise KeyboardInterrupt

        with self.assertRaises(KeyboardInterrupt):
            capture.run("test:interrupted", respond=interrupt)
        self.advance(300)
        paused = self.reopen().run("test:other", respond=self.success)
        self.assertEqual(paused.state, "in_flight")
        self.assertEqual(self.calls, [])

    def test_access_denial_holds_scope_across_restart(self) -> None:
        capture = self.initialise()
        self.assertEqual(
            capture.run("test:denied", respond=lambda: FictionalReply(403)).state, "access_denied",
        )
        self.advance(300)
        self.assertEqual(self.reopen().run("test:other", respond=self.success).state, "access_denied")
        self.assertEqual(self.calls, [])

    def test_missing_or_conflicting_policy_and_missing_store_prevent_dispatch(self) -> None:
        self.initialise()
        conflicting = CaptureLimits(10, 30, 2, 7, 3)
        for limits in (None, conflicting):
            disabled = FictionalCapture(self.store, limits=limits, clock=self.clock)
            self.assertEqual(disabled.run("test:disabled", respond=self.success).state, "disabled")
        with self.assertRaises(FileExistsError):
            FictionalCapture.create(self.store, limits=self.limits, clock=self.clock)
        self.store.unlink()
        self.assertEqual(
            self.reopen().run("test:lost-store", respond=self.success).state, "store_unavailable",
        )
        self.assertFalse(self.store.exists())
        self.assertEqual(self.calls, [])

    def test_clock_rollback_defers_capture(self) -> None:
        capture = self.initialise()
        capture.run("test:first", respond=self.success)
        self.advance(-1)
        self.assertEqual(self.reopen().run("test:second", respond=self.success).state, "deferred")
        self.assertEqual(self.calls, [self.start])

    def test_spacing_keeps_subsecond_precision(self) -> None:
        capture = self.initialise()
        self.now = self.start + timedelta(microseconds=999_999)
        capture.run("test:first", respond=self.success)
        self.now = self.start + timedelta(seconds=2)
        second = capture.run("test:second", respond=self.success)
        self.assertEqual(second.state, "deferred")
        self.assertEqual(second.next_eligible_at, self.start + timedelta(seconds=2, microseconds=999_999))
        self.now = second.next_eligible_at
        self.assertEqual(capture.run("test:second", respond=self.success).state, "captured")

    def test_backlog_does_not_exceed_rolling_limit(self) -> None:
        capture = self.initialise()
        for second in range(65):
            capture.run(f"test:queued-{second}", respond=self.success)
            self.advance(1)
        self.assertEqual(
            [(call - self.start).total_seconds() for call in self.calls],
            [0, 2, 30, 32, 60, 62],
        )

    def test_nonfictional_refs_and_invalid_limits_are_refused(self) -> None:
        capture = self.initialise()
        with self.assertRaises(ValueError):
            CaptureLimits(0, 30, 2, 7, 3)
        with self.assertRaises(ValueError):
            capture.run("operational-ref", respond=self.success)
        with self.assertRaises(ValueError):
            FictionalReply(200, observation_ref="operational-ref")
        self.assertEqual(self.calls, [])


if __name__ == "__main__":
    unittest.main()

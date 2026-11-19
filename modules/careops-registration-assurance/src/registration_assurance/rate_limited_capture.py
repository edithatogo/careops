"""Rate-limited capture of fictional replies with a local SQLite receipt store."""

from __future__ import annotations

from collections.abc import Callable, Iterator
from contextlib import closing, contextmanager
from dataclasses import asdict, dataclass
from datetime import UTC, datetime, timedelta
from email.utils import parsedate_to_datetime
import json
from pathlib import Path
import re
import sqlite3

_EPOCH = datetime(1970, 1, 1, tzinfo=UTC)
_TICK = timedelta(microseconds=1)
_SECOND = timedelta(seconds=1) // _TICK
_MAX_TICK = (datetime.max.replace(tzinfo=UTC) - _EPOCH) // _TICK
_AFTER_CLOCK_RANGE = _MAX_TICK + 1


def _tick(instant: datetime) -> int:
    if not isinstance(instant, datetime) or instant.utcoffset() is None:
        raise ValueError("capture requires a timezone-aware clock")
    return (instant - _EPOCH) // _TICK


def _instant(tick: int) -> datetime:
    return _EPOCH + timedelta(microseconds=tick)


def _eligible_instant(tick: int) -> datetime | None:
    return _instant(tick) if tick <= _MAX_TICK else None


def _fixture_ref(value: object) -> None:
    if not isinstance(value, str) or not re.fullmatch(r"test:[a-zA-Z0-9._-]{1,80}", value):
        raise ValueError("capture requires a fictional test: reference")


def _retry_until(value: str | None, now: int, fallback_seconds: int) -> int:
    fallback = now + fallback_seconds * _SECOND
    if value is None:
        return fallback
    header = value.strip()
    if header.isascii() and header.isdecimal():
        digits = header.lstrip("0")
        if len(digits) > 12:
            return _AFTER_CLOCK_RANGE
        return min(_AFTER_CLOCK_RANGE, now + int(digits or "0") * _SECOND)
    try:
        date = parsedate_to_datetime(header)
        if date.tzinfo is None:
            date = date.replace(tzinfo=UTC)
        return max(now, _tick(date))
    except (ValueError, OverflowError):
        return fallback


@dataclass(frozen=True)
class CaptureLimits:
    """The fixed request policy for one fictional source scope."""

    requests_per_window: int
    window_seconds: int
    spacing_seconds: int
    retry_delay_seconds: int
    max_attempts: int

    def __post_init__(self) -> None:
        for name, value in asdict(self).items():
            minimum = 0 if name == "spacing_seconds" else 1
            if type(value) is not int or not minimum <= value <= 2**31 - 1:
                raise ValueError(f"invalid capture limit {name}")


@dataclass(frozen=True)
class FictionalReply:
    status: int
    observation_ref: str | None = None
    retry_after: str | None = None

    def __post_init__(self) -> None:
        if type(self.status) is not int or not 100 <= self.status <= 599:
            raise ValueError("invalid fictional response status")
        if self.status == 200:
            _fixture_ref(self.observation_ref)
        elif self.observation_ref is not None:
            raise ValueError("an unsuccessful reply cannot contain an observation")
        if self.retry_after is not None and not isinstance(self.retry_after, str):
            raise ValueError("Retry-After must be text")


@dataclass(frozen=True)
class CaptureResult:
    state: str
    attempted: bool = False
    next_eligible_at: datetime | None = None
    observation_ref: str | None = None
    captured_at: datetime | None = None


class FictionalCapture:
    """One shared store and one in-flight attempt per fictional source scope.

    Callers submit the same check and page on replay. They retain due work and
    resubmit when eligible. The only transport is a caller-supplied test fixture.
    """

    def __init__(
        self, path: Path, *, limits: CaptureLimits | None, clock: Callable[[], datetime],
    ) -> None:
        if limits is not None and not isinstance(limits, CaptureLimits):
            raise ValueError("capture limits must be a CaptureLimits policy")
        self._path = path.absolute()
        self._limits = limits
        self._policy = None if limits is None else json.dumps(asdict(limits), sort_keys=True)
        self._clock = clock

    @classmethod
    def create(cls, path: Path, *, limits: CaptureLimits, clock: Callable[[], datetime]) -> FictionalCapture:
        """Provision a new fictional scope once. Reopening always uses the existing store."""
        capture = cls(path, limits=limits, clock=clock)
        if limits is None:
            raise ValueError("capture limits are required to provision the store")
        capture._path.touch(mode=0o600, exist_ok=False)
        with capture._transaction() as db:
            db.execute("""
                CREATE TABLE capture_scope (
                    scope INTEGER PRIMARY KEY CHECK (scope = 1),
                    policy TEXT NOT NULL,
                    cooldown_until INTEGER,
                    access_denied INTEGER NOT NULL DEFAULT 0 CHECK (access_denied IN (0, 1))
                )
            """)
            db.execute("""
                CREATE TABLE capture_attempt (
                    id INTEGER PRIMARY KEY,
                    check_ref TEXT NOT NULL,
                    page INTEGER NOT NULL,
                    attempt INTEGER NOT NULL,
                    charged_at INTEGER NOT NULL,
                    outcome TEXT NOT NULL,
                    observation_ref TEXT,
                    UNIQUE (check_ref, page, attempt)
                )
            """)
            db.execute("CREATE INDEX capture_attempt_charge ON capture_attempt(charged_at)")
            db.execute("""
                CREATE UNIQUE INDEX capture_attempt_in_flight
                ON capture_attempt(outcome) WHERE outcome = 'in_flight'
            """)
            db.execute("INSERT INTO capture_scope (scope, policy) VALUES (1, ?)", (capture._policy,))
        return capture

    @contextmanager
    def _transaction(self) -> Iterator[sqlite3.Connection]:
        uri = self._path.as_uri() + "?mode=rw"
        with closing(sqlite3.connect(uri, uri=True)) as db, db:
            db.row_factory = sqlite3.Row
            db.execute("BEGIN IMMEDIATE")
            yield db

    def run(
        self, check_ref: str, *, respond: Callable[[], FictionalReply], page: int = 1,
    ) -> CaptureResult:
        """Make at most one fictional request and return a receipt or a deferral."""
        _fixture_ref(check_ref)
        if type(page) is not int or not 1 <= page <= 2**31 - 1:
            raise ValueError("invalid capture page")
        limits = self._limits
        if limits is None:
            return CaptureResult("disabled")
        try:
            reservation = self._reserve(check_ref, page, limits)
        except sqlite3.Error:
            return CaptureResult("store_unavailable")
        if isinstance(reservation, CaptureResult):
            return reservation
        try:
            response = respond()
        except Exception:
            response = None
        try:
            return self._finish(reservation, response, limits)
        except (sqlite3.Error, ValueError, OverflowError):
            return CaptureResult("needs_reconciliation", attempted=True)

    def _reserve(self, check_ref: str, page: int, limits: CaptureLimits) -> int | CaptureResult:
        with self._transaction() as db:
            scope = db.execute("SELECT * FROM capture_scope WHERE scope = 1").fetchone()
            if scope is None or scope["policy"] != self._policy:
                return CaptureResult("disabled")
            previous = db.execute("""
                SELECT * FROM capture_attempt WHERE check_ref = ? AND page = ?
                ORDER BY attempt DESC LIMIT 1
            """, (check_ref, page)).fetchone()
            if previous is not None and previous["outcome"] != "throttled":
                return self._receipt(previous)
            if scope["access_denied"]:
                return CaptureResult("access_denied")
            if db.execute("SELECT 1 FROM capture_attempt WHERE outcome = 'in_flight'").fetchone():
                return CaptureResult("in_flight")

            attempt = 1 if previous is None else previous["attempt"] + 1
            if attempt > limits.max_attempts:
                return CaptureResult("retry_exhausted")
            now = _tick(self._clock())
            eligible_at = self._eligible_at(db, limits, now, scope["cooldown_until"])
            if now < eligible_at:
                return CaptureResult("deferred", next_eligible_at=_eligible_instant(eligible_at))
            cursor = db.execute("""
                INSERT INTO capture_attempt (check_ref, page, attempt, charged_at, outcome)
                VALUES (?, ?, ?, ?, 'in_flight')
            """, (check_ref, page, attempt, now))
            if cursor.lastrowid is None:
                raise sqlite3.OperationalError("capture reservation missing")
            return cursor.lastrowid

    @staticmethod
    def _receipt(row: sqlite3.Row) -> CaptureResult:
        return CaptureResult(
            state=row["outcome"],
            observation_ref=row["observation_ref"],
            captured_at=_instant(row["charged_at"]) if row["outcome"] == "captured" else None,
        )

    @staticmethod
    def _eligible_at(
        db: sqlite3.Connection, limits: CaptureLimits, now: int, cooldown: int | None,
    ) -> int:
        latest = db.execute("SELECT max(charged_at) FROM capture_attempt").fetchone()[0]
        budget_edge = db.execute("""
            SELECT charged_at FROM capture_attempt ORDER BY charged_at DESC LIMIT 1 OFFSET ?
        """, (limits.requests_per_window - 1,)).fetchone()
        bounds = [now]
        if latest is not None:
            bounds.append(latest + limits.spacing_seconds * _SECOND)
        if budget_edge is not None:
            bounds.append(budget_edge[0] + limits.window_seconds * _SECOND)
        if cooldown is not None:
            bounds.append(cooldown)
        return max(bounds)

    def _finish(
        self, attempt_id: int, response: FictionalReply | None, limits: CaptureLimits,
    ) -> CaptureResult:
        with self._transaction() as db:
            now = _tick(self._clock())
            attempt = db.execute("""
                SELECT charged_at FROM capture_attempt WHERE id = ? AND outcome = 'in_flight'
            """, (attempt_id,)).fetchone()
            if attempt is None or now < attempt["charged_at"]:
                return CaptureResult("needs_reconciliation", attempted=True)

            observation_ref = None
            cooldown = None
            if not isinstance(response, FictionalReply):
                outcome = "needs_reconciliation"
            elif response.status == 200:
                outcome = "captured"
                observation_ref = response.observation_ref
            elif response.status == 429:
                outcome = "throttled"
                cooldown = _retry_until(response.retry_after, now, limits.retry_delay_seconds)
                db.execute("UPDATE capture_scope SET cooldown_until = ? WHERE scope = 1", (cooldown,))
            elif response.status in (401, 403):
                outcome = "access_denied"
                db.execute("UPDATE capture_scope SET access_denied = 1 WHERE scope = 1")
            else:
                outcome = "blocked"

            # Charge at completion to pace the next invocation even if the worker
            # was delayed after reserving the slot but before invoking the fixture.
            db.execute("""
                UPDATE capture_attempt SET charged_at = ?, outcome = ?, observation_ref = ?
                WHERE id = ?
            """, (now, outcome, observation_ref, attempt_id))
            return CaptureResult(
                state=outcome,
                attempted=True,
                observation_ref=observation_ref,
                captured_at=_instant(now) if outcome == "captured" else None,
                next_eligible_at=(
                    _eligible_instant(self._eligible_at(db, limits, now, cooldown))
                    if cooldown is not None else None
                ),
            )

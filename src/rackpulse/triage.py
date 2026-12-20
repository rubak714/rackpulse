# Code written by Claude (AI). Idea and direction: Rubaiya. Each function has a plain-English line.
"""Turn findings into incidents and decide what to work on first.

The queue order is simple on purpose, because simple works at 3am:

1. Severity first. A SEV1 that is on track still goes before a SEV3 that is
   late. A dead rack hurts more customers than a tired disk.
2. Then SLA state: breached, then at risk, then on track.
3. Then time left. Whoever is closest to the deadline goes next.
"""

# Rubaiya's note: Triage is just honest priorities: worst first, then the one about to breach. I
# want to see a real queue and compare it with mine.

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from datetime import datetime, timedelta

from rackpulse.diagnostics import Finding
from rackpulse.sla import DEFAULT_POLICY, SlaClock, SlaState

STATE_ORDER = {SlaState.BREACHED: 0, SlaState.AT_RISK: 1, SlaState.ON_TRACK: 2, SlaState.MET: 3}


@dataclass
class Incident:
    """A ticket opened for one finding, with its SLA timestamps."""

    id: str
    finding: Finding
    opened_at: datetime
    acknowledged_at: datetime | None = None
    resolved_at: datetime | None = None
    owner: str | None = None

    def clock(self, now: datetime) -> SlaClock:
        """The SLA clock for this incident at a given time."""
        return SlaClock(
            severity=self.finding.severity,
            opened_at=self.opened_at,
            now=now,
            acknowledged_at=self.acknowledged_at,
            resolved_at=self.resolved_at,
        )

    @property
    def title(self) -> str:
        """A short human title for the incident."""
        return self.finding.fault.title

    def to_dict(self, now: datetime) -> dict:
        """The incident as plain data, for --json output."""
        clock = self.clock(now)
        return {
            "id": self.id,
            "opened_at": self.opened_at.isoformat(),
            "acknowledged_at": self.acknowledged_at.isoformat() if self.acknowledged_at else None,
            "sla_state": clock.state.value,
            "seconds_left": int(clock.time_left.total_seconds()),
            "finding": self.finding.to_dict(),
        }


def open_incidents(
    findings: list[Finding],
    now: datetime,
    site: str = "DC01",
    auto_acknowledge: bool = True,
) -> list[Incident]:
    """Open one incident per finding.

    With ``auto_acknowledge`` we assume the previous shift picked up anything
    that has been open longer than half its response window: a fair picture of
    a hand-over, and it keeps the queue from being a wall of red.
    """
    incidents = []
    for n, finding in enumerate(sorted(findings, key=lambda f: f.detected_at or now), start=1):
        opened = finding.detected_at or now
        ack = None
        if auto_acknowledge:
            candidate = opened + DEFAULT_POLICY[finding.severity].respond_within / 2
            ack = candidate if candidate <= now else None
        incidents.append(Incident(f"INC-{site}-{n:04d}", finding, opened, ack))
    return incidents


def priority_key(incident: Incident, now: datetime) -> tuple:
    """The sort order: worst severity, then closest to breach, then least time left."""
    clock = incident.clock(now)
    return (
        incident.finding.severity.rank,
        STATE_ORDER[clock.state],
        clock.time_left,
        incident.id,
    )


def triage(incidents: list[Incident], now: datetime) -> list[Incident]:
    """Return the open incidents in the order you should work them."""
    open_ones = [i for i in incidents if i.resolved_at is None]
    return sorted(open_ones, key=lambda i: priority_key(i, now))


@dataclass(frozen=True)
class ShiftSummary:
    """Counts for the top of the screen: how many, how bad, and which job is first."""

    total: int
    by_severity: dict[str, int]
    by_state: dict[str, int]
    first_up: Incident | None

    def headline(self) -> str:
        """One sentence that tells the shift how the night looks."""
        if not self.total:
            return "All quiet on the data hall floor. Go grab a coffee."
        breached = self.by_state.get(SlaState.BREACHED.value, 0)
        risk = self.by_state.get(SlaState.AT_RISK.value, 0)
        sev1 = self.by_severity.get("SEV1", 0)
        parts = [f"{self.total} open incident{'s' if self.total != 1 else ''}"]
        if sev1:
            parts.append(f"{sev1} SEV1")
        if breached:
            parts.append(f"{breached} breached")
        if risk:
            parts.append(f"{risk} at risk")
        return ", ".join(parts) + "."


def summarize(incidents: list[Incident], now: datetime) -> ShiftSummary:
    """Count incidents by severity and SLA state, and pick the first job."""
    queue = triage(incidents, now)
    return ShiftSummary(
        total=len(queue),
        by_severity=dict(Counter(i.finding.severity.value for i in queue)),
        by_state=dict(Counter(i.clock(now).state.value for i in queue)),
        first_up=queue[0] if queue else None,
    )


def forecast(incidents: list[Incident], now: datetime, hours: float) -> list[Incident]:
    """Incidents that will breach within ``hours`` if nobody resolves them.

    Good for the start of a shift: what turns red before my break if I do nothing?
    Already breached incidents are left out, they are in the queue anyway.
    """
    horizon = timedelta(hours=hours)
    soon = []
    for inc in triage(incidents, now):
        clock = inc.clock(now)
        if clock.state is SlaState.BREACHED:
            continue
        if clock.time_left <= horizon:
            soon.append(inc)
    return sorted(soon, key=lambda i: i.clock(now).time_left)


@dataclass(frozen=True)
class Snapshot:
    """What the queue looks like at one moment during a replay."""

    at: datetime
    by_state: dict[str, int]
    newly_breached: tuple[str, ...]


def replay(
    incidents: list[Incident], start: datetime, hours: float, step_minutes: int = 60
) -> list[Snapshot]:
    """Move the clock forward and watch what happens if nobody fixes anything.

    It is a "what if we do nothing" view of a shift: every step shows how many
    incidents are on track, at risk or breached, and which ones just went red.
    """
    if step_minutes <= 0:
        raise ValueError("step_minutes must be positive")
    snapshots = []
    breached_before: set[str] = set()
    steps = int(hours * 60 // step_minutes)
    for n in range(steps + 1):
        at = start + timedelta(minutes=n * step_minutes)
        states = {i.id: i.clock(at).state for i in incidents if i.resolved_at is None}
        breached_now = {k for k, v in states.items() if v is SlaState.BREACHED}
        snapshots.append(
            Snapshot(
                at=at,
                by_state=dict(Counter(v.value for v in states.values())),
                newly_breached=tuple(sorted(breached_now - breached_before)) if n else (),
            )
        )
        breached_before = breached_now
    return snapshots

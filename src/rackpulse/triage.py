"""Turn findings into incidents and decide what to work on first.

The queue order is simple on purpose, because simple works at 3am:

1. Severity first. A SEV1 that is on track still goes before a SEV3 that is
   late. A dead rack hurts more customers than a tired disk.
2. Then SLA state: breached, then at risk, then on track.
3. Then time left. Whoever is closest to the deadline goes next.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from datetime import datetime, timedelta

from rackpulse.diagnostics import Finding
from rackpulse.sla import DEFAULT_POLICY, SlaClock, SlaState

STATE_ORDER = {SlaState.BREACHED: 0, SlaState.AT_RISK: 1, SlaState.ON_TRACK: 2, SlaState.MET: 3}


@dataclass
class Incident:
    id: str
    finding: Finding
    opened_at: datetime
    acknowledged_at: datetime | None = None
    resolved_at: datetime | None = None
    owner: str | None = None

    def clock(self, now: datetime) -> SlaClock:
        return SlaClock(
            severity=self.finding.severity,
            opened_at=self.opened_at,
            now=now,
            acknowledged_at=self.acknowledged_at,
            resolved_at=self.resolved_at,
        )

    @property
    def title(self) -> str:
        return self.finding.fault.title

    def to_dict(self, now: datetime) -> dict:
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
    site: str = "FRA60",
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
    total: int
    by_severity: dict[str, int]
    by_state: dict[str, int]
    first_up: Incident | None

    def headline(self) -> str:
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

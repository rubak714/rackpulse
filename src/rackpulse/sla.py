# Code written by Claude (AI). Idea and direction: Rubaiya. Each function has a plain-English line.
"""Severity levels and the SLA clock.

Every incident starts two timers when it is detected: one to respond (someone
owns it and is on the way) and one to resolve (the customer impact is gone).
The numbers are example targets for a simulated site, not any real company's
SLAs. The idea is the same everywhere though: bigger impact, shorter deadline.
"""

# Rubaiya's note: First time I saw how fast a SEV1 window closes: five minutes to respond. That is
# less time than my tea takes to cool.

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta
from enum import Enum


class Severity(str, Enum):
    """How bad a fault is. SEV1 is the worst."""

    SEV1 = "SEV1"  # Many hosts or a whole rack down, customers feel it now
    SEV2 = "SEV2"  # One host down or redundancy lost, one more failure hurts
    SEV3 = "SEV3"  # Degraded but serving; a part is telling us it is tired
    SEV4 = "SEV4"  # Cosmetic or capacity-only; fix on the next planned visit

    @property
    def rank(self) -> int:
        """Lower rank means more urgent."""
        return int(self.value[-1])


@dataclass(frozen=True)
class SlaPolicy:
    """How long we have to respond and to resolve."""

    respond_within: timedelta
    resolve_within: timedelta


DEFAULT_POLICY: dict[Severity, SlaPolicy] = {
    Severity.SEV1: SlaPolicy(timedelta(minutes=5), timedelta(hours=1)),
    Severity.SEV2: SlaPolicy(timedelta(minutes=15), timedelta(hours=4)),
    Severity.SEV3: SlaPolicy(timedelta(hours=1), timedelta(hours=24)),
    Severity.SEV4: SlaPolicy(timedelta(hours=4), timedelta(hours=72)),
}

# When less than this share of the resolve window is left, we shout early.
AT_RISK_FRACTION = 0.25


class SlaState(str, Enum):
    """Where an incident stands against its deadline."""

    ON_TRACK = "on-track"
    AT_RISK = "at-risk"
    BREACHED = "breached"
    MET = "met"


@dataclass(frozen=True)
class SlaClock:
    """A snapshot of one incident's timers at a given moment."""

    severity: Severity
    opened_at: datetime
    now: datetime
    acknowledged_at: datetime | None = None
    resolved_at: datetime | None = None
    policy: SlaPolicy | None = None

    @property
    def _policy(self) -> SlaPolicy:
        """The deadlines that apply to this incident."""
        return self.policy or DEFAULT_POLICY[self.severity]

    @property
    def respond_deadline(self) -> datetime:
        """When someone must have picked the incident up."""
        return self.opened_at + self._policy.respond_within

    @property
    def resolve_deadline(self) -> datetime:
        """When the problem must be fixed."""
        return self.opened_at + self._policy.resolve_within

    @property
    def time_left(self) -> timedelta:
        """Time left on the resolve timer (negative once breached)."""
        end = self.resolved_at or self.now
        return self.resolve_deadline - end

    @property
    def response_breached(self) -> bool:
        """True if nobody picked it up in time."""
        responded = self.acknowledged_at or self.now
        return responded > self.respond_deadline

    @property
    def fraction_left(self) -> float:
        """How much of the fix window is left, from 1.0 (all) to 0.0 (none)."""
        window = self._policy.resolve_within.total_seconds()
        return max(0.0, self.time_left.total_seconds() / window)

    @property
    def state(self) -> SlaState:
        """On track, at risk, breached or met."""
        if self.resolved_at is not None:
            return SlaState.MET if self.resolved_at <= self.resolve_deadline else SlaState.BREACHED
        if self.time_left.total_seconds() < 0 or self.response_breached:
            return SlaState.BREACHED
        if self.fraction_left < AT_RISK_FRACTION:
            return SlaState.AT_RISK
        return SlaState.ON_TRACK


def humanize(delta: timedelta) -> str:
    """Render a duration the way you would say it out loud: '2h 05m', '-14m'."""
    seconds = int(delta.total_seconds())
    sign = "-" if seconds < 0 else ""
    seconds = abs(seconds)
    hours, rem = divmod(seconds, 3600)
    minutes = rem // 60
    if hours:
        return f"{sign}{hours}h {minutes:02d}m"
    return f"{sign}{minutes}m"

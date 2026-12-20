# Code written by Claude (AI). Idea and direction: Rubaiya. Each function has a plain-English line.
"""Shift hand-over report.

The data hall runs 24/7, so work always passes from one shift to the next. A good
hand-over answers four questions fast: what is on fire, what will be on fire soon,
what is waiting, and what should the next person be careful about. This module
writes that as Markdown, so it can go into a ticket, a chat or an email.
"""

# Rubaiya's note: A good hand-over means the next shift does not have to guess. I learned this
# from reading, and I want to learn it properly on a real night shift.

from __future__ import annotations

from datetime import datetime

from rackpulse import faults
from rackpulse.safety import HAZARDS
from rackpulse.sla import SlaState, humanize
from rackpulse.spares import PartStatus, plan_parts
from rackpulse.triage import Incident, forecast, summarize, triage


def _row(inc: Incident, now: datetime) -> str:
    """One table row: incident, severity, where, what, time left and who owns it."""
    clock = inc.clock(now)
    owner = "acknowledged" if inc.acknowledged_at else "**not yet owned**"
    return (
        f"| {inc.id} | {inc.finding.severity.value} | {inc.finding.target} | "
        f"{inc.title} | {humanize(clock.time_left)} | {owner} |"
    )


def _table(incidents: list[Incident], now: datetime) -> list[str]:
    """A whole table of incidents, or 'None.' when there are none."""
    if not incidents:
        return ["_None._", ""]
    head = ["| Incident | Sev | Where | What | Time left | Status |", "|---|---|---|---|---|---|"]
    return head + [_row(i, now) for i in incidents] + [""]


def build_handover(
    incidents: list[Incident],
    now: datetime,
    site: str = "DC01",
    outgoing: str = "Outgoing shift",
    horizon_hours: float = 4,
    stock: dict[str, int] | None = None,
) -> str:
    """Write the hand-over report for the next shift, in Markdown."""
    queue = triage(incidents, now)
    summary = summarize(incidents, now)
    breached = [i for i in queue if i.clock(now).state is SlaState.BREACHED]
    soon = forecast(incidents, now, horizon_hours)
    soon_ids = {i.id for i in soon}
    waiting = [i for i in queue if i not in breached and i.id not in soon_ids]
    rack_events = [i for i in queue if i.finding.is_rack_level]

    hazards: dict[str, None] = {}
    for inc in queue[:5]:
        for key in faults.get(inc.finding.code).hazards:
            hazards.setdefault(key)

    out = [
        f"# Shift hand-over · {site} · {now:%Y-%m-%d %H:%M}",
        "",
        f"From: {outgoing}",
        "",
        f"**In one line:** {summary.headline()}",
        "",
    ]
    if summary.first_up:
        first = summary.first_up
        out += [
            f"**Go first:** {first.id} at {first.finding.target}. {first.finding.fault.repair[0]}.",
            "",
        ]
    if rack_events:
        out += ["## Rack-level events", ""]
        out += [
            f"- **{i.finding.target}**: {i.title} ({len(i.finding.related)} alarms folded in)"
            for i in rack_events
        ]
        out.append("")
    out += ["## Already breached", "", *_table(breached, now)]
    out += [f"## Will breach in the next {horizon_hours:g}h", "", *_table(soon, now)]
    out += ["## Waiting (on track)", "", *_table(waiting, now)]
    missing = [p for p in plan_parts(incidents, now, stock) if p.status is PartStatus.OUT_OF_STOCK]
    out += ["## Parts", ""]
    if missing:
        out += [f"- {p.incident.id}: {p.note}" for p in missing]
    else:
        out.append("- Every job that needs a part has one on the shelf.")
    out.append("")
    out += ["## Be careful with", ""]
    out += [f"- **{HAZARDS[k].title}.** {HAZARDS[k].controls[0]}." for k in hazards] or [
        "- Nothing special."
    ]
    out += [
        "",
        "## Notes for the next shift",
        "",
        "- _Spares used, parts on order, anything odd you noticed, near misses._",
        "",
    ]
    return "\n".join(out)

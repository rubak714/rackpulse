# Code written by Claude (AI). Idea and direction: Rubaiya. Each function has a plain-English line.
"""Root cause analysis reports. Fix the box tonight, fix the reason this week.

Every report has the same parts:

* What happened, and who felt it.
* The evidence the diagnostics engine saw.
* Five whys, from the symptom down to the gap in the process.
* A fishbone (Ishikawa) diagram, so the team sees every possible cause, not
  only the first one we found.
* Actions: the repair, and the prevention work so it does not happen again.

Reports are Markdown with a Mermaid fishbone, so they render on GitHub and are
still easy to read in a terminal.
"""

# Rubaiya's note: Five whys, no blame. I like that the last why is about the process, never about
# a person.

from __future__ import annotations

import re
from datetime import datetime

from rackpulse import faults
from rackpulse.safety import HAZARDS
from rackpulse.sla import humanize
from rackpulse.triage import Incident

BLAMELESS_NOTE = (
    "This is a blameless review. People acted on the information and tools they had; "
    "the actions below fix systems and processes, not individuals."
)


def _node_id(text: str) -> str:
    """Make a safe id for a box in the Mermaid diagram."""
    return re.sub(r"[^A-Za-z0-9]", "", text.title())[:24] or "Node"


def _escape(text: str) -> str:
    """Swap double quotes for single ones so the diagram does not break."""
    return text.replace('"', "'")


def fishbone_mermaid(fault: faults.FaultMode) -> str:
    """Draw the fishbone as a Mermaid flowchart: causes on the left, the problem as the head."""
    lines = ["```mermaid", "flowchart LR"]
    head = "HEAD"
    lines.append(f'    {head}(["{_escape(fault.title)}"])')
    for cat in faults.FISHBONE_CATEGORIES:
        causes = fault.fishbone.get(cat)
        if not causes:
            continue
        bone = f"B{_node_id(cat)}"
        lines.append(f'    {bone}["{cat}"]:::bone --> {head}')
        for n, cause in enumerate(causes):
            leaf = f"{bone}_{n}"
            lines.append(f'    {leaf}["{_escape(cause)}"]:::cause --> {bone}')
    lines += [
        "    classDef bone fill:#232F3E,color:#FFFFFF,stroke:#FF9900,stroke-width:2px",
        "    classDef cause fill:#FFF7E6,color:#232F3E,stroke:#FF9900",
        "    style HEAD fill:#D13212,color:#FFFFFF,stroke:#7A1D0B,stroke-width:3px",
        "```",
    ]
    return "\n".join(lines)


def five_whys_table(fault: faults.FaultMode) -> str:
    """Turn the five whys into a question and answer table."""
    rows = ["| # | Question | Answer |", "|---|---|---|"]
    for n, line in enumerate(fault.five_whys, start=1):
        question, _, answer = line.partition("? ")
        rows.append(f"| {n} | {question}? | {answer} |")
    return "\n".join(rows)


def build_report(incident: Incident, now: datetime, author: str = "On-shift DCO technician") -> str:
    """Write the full blameless root cause analysis for one incident."""
    f = incident.finding
    fault = f.fault
    clock = incident.clock(now)
    root_cause = fault.five_whys[-1].partition("? ")[2]
    where = f.target if f.is_rack_level else f"{f.target} (rack {f.rack_id})"

    timeline = [f"| {incident.opened_at:%Y-%m-%d %H:%M} | Alarm raised, incident opened |"]
    if incident.acknowledged_at:
        timeline.append(
            f"| {incident.acknowledged_at:%Y-%m-%d %H:%M} | Acknowledged and owned on shift |"
        )
    if incident.resolved_at:
        timeline.append(f"| {incident.resolved_at:%Y-%m-%d %H:%M} | Resolved |")
    timeline.append(f"| {now:%Y-%m-%d %H:%M} | This report generated |")

    out = [
        f"# RCA {incident.id}: {fault.title}",
        "",
        f"> {BLAMELESS_NOTE}",
        "",
        "| | |",
        "|---|---|",
        f"| **Severity** | {fault.severity.value} |",
        f"| **Where** | {where} |",
        f"| **Detected** | {incident.opened_at:%Y-%m-%d %H:%M} |",
        f"| **SLA** | {clock.state.value}, {humanize(clock.time_left)} left on the resolve timer |",
        f"| **Diagnosis confidence** | {f.confidence:.0%} |",
        f"| **Author** | {author} |",
        "",
        "## What happened",
        "",
        f"{fault.title}. Diagnostics flagged **{f.target}** with fault code `{fault.code}`.",
    ]
    if f.related:
        out += [
            "",
            f"This is a shared-cause event: **{len(f.related)} component alarms** in the rack "
            "were folded into one incident, because they failed the same way at the same time.",
            "",
            "<details><summary>Affected components</summary>",
            "",
            *[f"- `{t}`" for t in f.related],
            "",
            "</details>",
        ]
    out += [
        "",
        "## Evidence",
        "",
        *[f"- {e}" for e in f.evidence],
        "",
        "## Timeline",
        "",
        "| Time | Event |",
        "|---|---|",
        *timeline,
        "",
        "## Five whys",
        "",
        five_whys_table(fault),
        "",
        f"**Root cause:** {root_cause}",
        "",
        "## Fishbone",
        "",
        fishbone_mermaid(fault),
        "",
        "## Actions",
        "",
        "### Repair (tonight)",
        "",
        *[f"{n}. {step}" for n, step in enumerate(fault.repair, start=1)],
        "",
        "### Prevention (this week)",
        "",
        "| Action | Owner | Due |",
        "|---|---|---|",
        *[f"| {p} | _tbd_ | _tbd_ |" for p in fault.prevention],
        "",
        "## Safety notes",
        "",
        *[f"- **{HAZARDS[h].title}.** {HAZARDS[h].controls[0]}." for h in fault.hazards],
        "",
    ]
    return "\n".join(out)

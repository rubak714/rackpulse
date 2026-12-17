"""Root cause analysis reports: fix the box tonight, fix the *reason* this week.

Every report follows the same honest structure:

* **What happened** and who felt it.
* **The evidence** the diagnostics engine actually saw.
* **Five whys**, walking from the symptom down to the process gap.
* **A fishbone (Ishikawa) diagram** so the team can see every contributing
  cause at once, not just the one we happened to find first.
* **Actions**: the repair, and the prevention work that stops a repeat.

Reports are Markdown with a Mermaid fishbone, so they render beautifully on
GitHub and still read fine in a terminal.
"""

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
    return re.sub(r"[^A-Za-z0-9]", "", text.title())[:24] or "Node"


def _escape(text: str) -> str:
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
    rows = ["| # | Question | Answer |", "|---|---|---|"]
    for n, line in enumerate(fault.five_whys, start=1):
        question, _, answer = line.partition("? ")
        rows.append(f"| {n} | {question}? | {answer} |")
    return "\n".join(rows)

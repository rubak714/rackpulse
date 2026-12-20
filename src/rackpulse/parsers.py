# Code written by Claude (AI). Idea and direction: Rubaiya. Each function has a plain-English line.
"""Read real tool output and turn it into RackPulse telemetry.

The simulator is great for practice, but the same rules should work on a real
machine. These parsers read the text that ``smartctl`` and ``ethtool`` print, so
you can run the diagnostics on your own laptop or a lab PC:

    sudo smartctl -a /dev/sda > sda.txt
    rackpulse check smart sda.txt

Only the fields the rules need are read. Anything missing keeps its healthy
baseline value, and the result says which fields were found.
"""

# Rubaiya's note: The first file that reads real tool output instead of the simulation. Next step:
# run it on smartctl from my own laptop.

from __future__ import annotations

import re
from dataclasses import dataclass, field

from rackpulse.models import Component, ComponentKind

# smartctl attribute IDs that the disk rule cares about.
SMART_IDS = {
    5: "reallocated_sectors",
    197: "pending_sectors",
    198: "media_errors",
    194: "temp_c",
    190: "temp_c",  # some drives report airflow temperature instead
}

_ATTR_LINE = re.compile(r"^\s*(\d+)\s+\S+\s+0x[0-9a-fA-F]+(?:\s+\S+){6}\s+(\d+)")


@dataclass
class Parsed:
    """A part built from real tool output, plus a list of what was read from it."""

    component: Component
    found: list[str] = field(default_factory=list)


def parse_smartctl(text: str, slot: str = "disk") -> Parsed:
    """Parse ``smartctl -a`` (or ``-H -A``) output into a DISK component."""
    telemetry: dict[str, float] = {}
    found: list[str] = []
    health = re.search(r"overall-health self-assessment test result:\s*(\w+)", text)
    if health:
        telemetry["smart_ok"] = 1 if health.group(1).upper() == "PASSED" else 0
        found.append("smart_ok")
    for line in text.splitlines():
        match = _ATTR_LINE.match(line)
        if not match:
            continue
        attr_id, raw = int(match.group(1)), float(match.group(2))
        key = SMART_IDS.get(attr_id)
        if key and key not in telemetry:
            telemetry[key] = raw
            found.append(key)
    serial = re.search(r"Serial Number:\s*(\S+)", text)
    comp = Component(
        ComponentKind.DISK, slot, serial.group(1) if serial else "unknown", telemetry=telemetry
    )
    return Parsed(comp, found)


def parse_ethtool(stats_text: str = "", link_text: str = "", slot: str = "nic") -> Parsed:
    """Parse ``ethtool -S`` statistics and/or plain ``ethtool`` link output into a NIC."""
    telemetry: dict[str, float] = {}
    found: list[str] = []
    crc = re.search(r"^\s*(?:rx_)?crc_errors(?:_phy)?:\s*(\d+)", stats_text, re.M)
    if crc:
        telemetry["crc_errors_1h"] = float(crc.group(1))
        found.append("crc_errors_1h")
    speed = re.search(r"Speed:\s*(\d+)\s*Mb/s", link_text)
    if speed:
        telemetry["speed_gbps"] = int(speed.group(1)) / 1000
        found.append("speed_gbps")
    link = re.search(r"Link detected:\s*(yes|no)", link_text)
    if link:
        telemetry["link_up"] = 1 if link.group(1) == "yes" else 0
        found.append("link_up")
    comp = Component(ComponentKind.NIC, slot, "local", telemetry=telemetry)
    return Parsed(comp, found)

# Code written by Claude (AI). Idea and direction: Rubaiya. Each function has a plain-English line.
"""Spare parts: can we actually fix it tonight?

Knowing what broke is only half the job. If the shelf has no spare PSU, the PSU
swap waits, no matter how urgent it is. This module walks the triage queue in
order and reserves a part from the stock for each job, so the most urgent jobs
get the parts first and everything else gets an honest "order it" note.
"""

# Rubaiya's note: The best fix in the world does not help if the shelf is empty. Learning to check
# stock before walking felt very grown up.

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from enum import Enum

from rackpulse.triage import Incident, triage

# Which part each fault usually needs. None means no part: a cord, a clean, a
# reset, or a job for facilities.
PART_FOR_FAULT: dict[str, str | None] = {
    "DISK_PREDICTIVE_FAIL": "disk",
    "DISK_FAILED": "disk",
    "PSU_FAILED": "psu",
    "PSU_INPUT_LOST": None,
    "NIC_LINK_DOWN": "optic",
    "NIC_CRC_ERRORS": "optic",
    "NIC_LINK_FLAP": "cable",
    "NIC_SPEED_MISMATCH": "optic",
    "OPTIC_DOM_DRIFT": "optic",
    "DIMM_CORRECTABLE_ECC": "dimm",
    "DIMM_UNCORRECTABLE_ECC": "dimm",
    "FAN_FAILED": "fan",
    "CPU_THERMAL_THROTTLE": "thermal paste",
    "BMC_UNRESPONSIVE": None,
    "RACK_HOT_AISLE": None,
    "RACK_PDU_FEED_LOST": None,
    "RACK_TOR_DOWN": None,
}

# A modest shelf for one night shift in the simulated hall.
DEFAULT_STOCK: dict[str, int] = {
    "disk": 2,
    "psu": 1,
    "optic": 2,
    "cable": 4,
    "dimm": 1,
    "fan": 2,
    "thermal paste": 3,
}


class PartStatus(str, Enum):
    """Whether a job got its spare part."""

    RESERVED = "reserved"
    NOT_NEEDED = "not needed"
    OUT_OF_STOCK = "out of stock"


@dataclass(frozen=True)
class PartPlan:
    """The parts decision for one incident."""

    incident: Incident
    part: str | None
    status: PartStatus

    @property
    def note(self) -> str:
        """A short sentence about the part, for the screen and the hand-over."""
        if self.status is PartStatus.RESERVED:
            return f"1 × {self.part} reserved"
        if self.status is PartStatus.NOT_NEEDED:
            return "no part needed"
        return f"no {self.part} on the shelf: order one and tell the next shift"


def plan_parts(
    incidents: list[Incident], now: datetime, stock: dict[str, int] | None = None
) -> list[PartPlan]:
    """Reserve parts in triage order. The stock passed in is not changed."""
    shelf = dict(DEFAULT_STOCK if stock is None else stock)
    plans = []
    for inc in triage(incidents, now):
        part = PART_FOR_FAULT.get(inc.finding.code)
        if part is None:
            plans.append(PartPlan(inc, None, PartStatus.NOT_NEEDED))
        elif shelf.get(part, 0) > 0:
            shelf[part] -= 1
            plans.append(PartPlan(inc, part, PartStatus.RESERVED))
        else:
            plans.append(PartPlan(inc, part, PartStatus.OUT_OF_STOCK))
    return plans


def parse_stock(text: str) -> dict[str, int]:
    """Read a stock override like 'disk=0,psu=3' on top of the default shelf."""
    stock = dict(DEFAULT_STOCK)
    for item in filter(None, (p.strip() for p in text.split(","))):
        name, sep, count = item.partition("=")
        if not sep or not name.strip() or not count.strip().isdigit():
            raise ValueError(f"Could not read {item!r}. Use the form part=count, e.g. disk=2")
        stock[name.strip().lower()] = int(count)
    return stock

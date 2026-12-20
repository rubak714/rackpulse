# Code written by Claude (AI). Idea and direction: Rubaiya. Each function has a plain-English line.
"""Safety comes first in RackPulse, and the code enforces it.

A repair cannot start until its safety checklist is fully ticked. The
checklist comes from the hazards of the fault (a PSU swap adds electrical
controls, an optic swap adds laser safety) plus a few checks that apply to
every job.

Anyone, at any level, can stop work if something does not feel right. That
rule is written into every checklist so nobody forgets it.
"""

# Rubaiya's note: The rule I took most seriously in this project: no checklist, no hands in the
# rack. I want that habit before I ever touch real hardware.

from __future__ import annotations

from dataclasses import dataclass, field

from rackpulse import faults


@dataclass(frozen=True)
class Hazard:
    """One kind of danger, the steps that control it and the protective gear needed."""

    key: str
    title: str
    controls: tuple[str, ...]
    ppe: tuple[str, ...] = ()


HAZARDS: dict[str, Hazard] = {
    h.key: h
    for h in (
        Hazard(
            "esd",
            "Electrostatic discharge can silently damage components",
            (
                "Wrist strap clipped to a bare-metal ground point and tested",
                "New parts stay in their ESD bags until the moment of install",
            ),
            ("ESD wrist strap",),
        ),
        Hazard(
            "electrical",
            "Live power inside the rack",
            (
                "Identify which PDU feed powers what before touching any cord",
                "Never open a PSU or PDU: swap the whole unit or call facilities",
                "Check cords and connectors for damage before re-seating",
            ),
            ("Insulated gloves if handling damaged cords",),
        ),
        Hazard(
            "arc_flash",
            "Arc flash risk at PDUs, busways and breakers",
            (
                "Electrical work is done only by qualified facilities staff",
                "Keep the approach boundary marked and clear",
                "Lockout/tagout (LOTO) confirmed by the electrical lead before any work",
            ),
            ("Arc-rated PPE for qualified staff only",),
        ),
        Hazard(
            "laser",
            "Invisible laser light from optics and fibre ends",
            (
                "Never look into an optic or fibre end, even if it seems dark",
                "Cap every unplugged fibre and optic straight away",
                "Use a fibre scope with a filter, never your eye",
            ),
            ("Safety glasses",),
        ),
        Hazard(
            "hot_surface",
            "Heatsinks and DIMMs stay hot after power-down",
            (
                "Let components cool for a few minutes before handling",
                "Hold heatsinks by the edges",
            ),
        ),
        Hazard(
            "moving_parts",
            "Spinning fans can catch fingers, hair and lanyards",
            (
                "Tie back long hair and tuck in lanyards",
                "Grip the fan module by its handle, not the blades",
            ),
        ),
        Hazard(
            "heat_stress",
            "Hot aisles can exceed 40°C during a cooling event",
            (
                "Limit time in the hot aisle and take breaks in the cold aisle",
                "Drink water and work with a buddy who knows where you are",
                "Know the location of the nearest exit and emergency power off (EPO)",
            ),
        ),
        Hazard(
            "manual_handling",
            "Heavy chassis and rails can cause back injury or crush fingers",
            (
                "Use a server lift for anything above the team lifting limit",
                "Two-person lift for full chassis; agree who calls the lift",
                "Clear the floor path before moving equipment",
            ),
            ("Safety shoes", "Cut-resistant gloves"),
        ),
    )
}

# Checks that apply to every single job, whatever the fault.
GENERAL_CHECKS: tuple[str, ...] = (
    "Ticket open, work approved, and the right host/rack confirmed by serial and location",
    "Customer impact understood: host drained or redundancy confirmed before touching it",
    "Work area clear: floor tiles in place, no trip hazards, aisle doors closed behind you",
    "Stop-work authority: if anything feels unsafe, stop and escalate. Nobody will mind.",
)


@dataclass
class CheckItem:
    """One line on a safety checklist, ticked or not."""

    text: str
    hazard: str | None = None
    done: bool = False


class SafetyGateError(RuntimeError):
    """Raised when someone tries to start a repair with open safety items."""


@dataclass
class SafetyGate:
    """The checklist that must be fully ticked before a repair may start."""

    fault_code: str
    items: list[CheckItem] = field(default_factory=list)

    @classmethod
    def for_fault(cls, code: str) -> SafetyGate:
        """Build the checklist for a fault from its hazards."""
        fault = faults.get(code)
        items = [CheckItem(text) for text in GENERAL_CHECKS]
        for key in fault.hazards:
            hazard = HAZARDS[key]
            items.extend(CheckItem(control, key) for control in hazard.controls)
            items.extend(CheckItem(f"PPE on: {p}", key) for p in hazard.ppe)
        return cls(code, items)

    @property
    def hazards(self) -> list[Hazard]:
        """The hazards this repair involves."""
        return [HAZARDS[k] for k in faults.get(self.fault_code).hazards]

    @property
    def pending(self) -> list[CheckItem]:
        """The items not ticked yet."""
        return [i for i in self.items if not i.done]

    @property
    def cleared(self) -> bool:
        """True only when every item is ticked."""
        return not self.pending

    def acknowledge(self, index: int) -> None:
        """Tick one item."""
        self.items[index].done = True

    def acknowledge_all(self) -> None:
        """Tick every item."""
        for item in self.items:
            item.done = True

    def require_cleared(self) -> None:
        """Stop the repair with an error if anything is still unticked."""
        if not self.cleared:
            todo = "\n".join(f"  - {i.text}" for i in self.pending)
            raise SafetyGateError(
                f"Repair for {self.fault_code} is blocked: {len(self.pending)} safety "
                f"item(s) still open.\n{todo}"
            )

    def to_markdown(self) -> str:
        """The checklist as Markdown tick boxes, ready to print."""
        fault = faults.get(self.fault_code)
        lines = [f"### Safety checklist: {fault.title}", ""]
        for item in self.items:
            box = "x" if item.done else " "
            tag = f" _({item.hazard})_" if item.hazard else ""
            lines.append(f"- [{box}] {item.text}{tag}")
        return "\n".join(lines) + "\n"

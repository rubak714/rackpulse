"""The fault catalogue: how hardware actually fails on a data hall floor.

Each entry is written the way an experienced technician would explain it to a
new starter: what you'll *see* (the symptoms), why it usually happens (the
five whys and the fishbone), what to *do* about it (the repair), and what can
hurt you while you do it (the hazards).

The simulator uses ``symptoms`` to break things. The diagnostics engine never
peeks at this file to find a fault: it has to read the telemetry and work it
out, just like you would.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from rackpulse.models import ComponentKind, Health
from rackpulse.sla import Severity

# The six classic fishbone (Ishikawa) bones, adapted for a data hall.
FISHBONE_CATEGORIES = (
    "Equipment",
    "Environment",
    "Materials",
    "Method",
    "Measurement",
    "People",
)


@dataclass(frozen=True)
class FaultMode:
    code: str
    kind: ComponentKind | None  # None means a rack- or site-level fault
    title: str
    severity: Severity
    health: Health
    symptoms: dict[str, float] = field(default_factory=dict)
    repair: tuple[str, ...] = ()
    hazards: tuple[str, ...] = ()
    five_whys: tuple[str, ...] = ()
    fishbone: dict[str, tuple[str, ...]] = field(default_factory=dict)
    prevention: tuple[str, ...] = ()


CATALOG: dict[str, FaultMode] = {}


def _register(fault: FaultMode) -> FaultMode:
    if fault.code in CATALOG:
        raise ValueError(f"Duplicate fault code {fault.code}")
    unknown = set(fault.fishbone) - set(FISHBONE_CATEGORIES)
    if unknown:
        raise ValueError(f"{fault.code}: unknown fishbone categories {unknown}")
    CATALOG[fault.code] = fault
    return fault


def get(code: str) -> FaultMode:
    try:
        return CATALOG[code]
    except KeyError:
        known = ", ".join(sorted(CATALOG))
        raise KeyError(f"Unknown fault code {code!r}. Known codes: {known}") from None


# --------------------------------------------------------------------------- disks

_register(FaultMode(
    code="DISK_PREDICTIVE_FAIL",
    kind=ComponentKind.DISK,
    title="Disk reporting predictive failure (reallocated + pending sectors)",
    severity=Severity.SEV3,
    health=Health.DEGRADED,
    symptoms={"reallocated_sectors": 184, "pending_sectors": 23, "temp_c": 41},
    repair=(
        "Confirm the host's RAID/erasure set is healthy everywhere else before touching it",
        "Drain or mark the disk out of service in the storage layer",
        "Locate the drive by its blinking locate LED, then double check the serial",
        "Hot-swap the drive with a qualified spare of the same model and firmware",
        "Watch the rebuild start and record the old serial for RMA",
    ),
    hazards=("esd",),
    five_whys=(
        "Why was the disk flagged? Its SMART reallocated-sector count crossed the threshold.",
        "Why were sectors reallocated? The media developed unreadable areas.",
        "Why did the media degrade? The drive has run hot (41°C) for weeks in a "
        "poorly cooled slot.",
        "Why was that slot hot? A blanking panel was missing next to it, so hot air recirculated.",
        "Why was the panel missing? The last rack change didn't include a blanking-panel check.",
    ),
    fishbone={
        "Equipment": ("Drive model nearing end of rated life", "Firmware without latest fixes"),
        "Environment": ("Hot slot from air recirculation", "Vibration from a neighbouring fan"),
        "Materials": ("Batch with higher early-failure rate",),
        "Method": ("No blanking panel check after rack changes",),
        "Measurement": ("SMART alert threshold set late",),
        "People": ("Rack change checklist not followed",),
    },
    prevention=(
        "Add a blanking-panel step to the rack-change checklist",
        "Alert on drive temperature trend, not just SMART thresholds",
    ),
))

_register(FaultMode(
    code="DISK_FAILED",
    kind=ComponentKind.DISK,
    title="Disk failed: SMART fail and media errors, array running degraded",
    severity=Severity.SEV2,
    health=Health.FAILED,
    symptoms={"smart_ok": 0, "media_errors": 912, "reallocated_sectors": 2048},
    repair=(
        "Treat as redundancy lost: one more disk failure in this set means data loss risk",
        "Verify the failed slot via controller output and the amber fault LED",
        "Hot-swap with a qualified spare, never the neighbour by mistake",
        "Confirm the rebuild is running and estimate completion time",
        "Ship the failed unit for RMA with the failure log attached",
    ),
    hazards=("esd",),
    five_whys=(
        "Why did the array go degraded? One member disk dropped out with SMART failure.",
        "Why did the disk fail? Media errors grew until the drive gave up.",
        "Why were the early warnings missed? Predictive alerts went to a low-priority queue.",
        "Why low priority? Predictive alerts had a high false-positive rate last year.",
        "Why was that never revisited? Alert tuning has no owner or review cadence.",
    ),
    fishbone={
        "Equipment": ("Mechanical wear", "Controller kicked disk on timeout"),
        "Environment": ("Thermal cycling",),
        "Measurement": ("Predictive alerts ignored as noise",),
        "Method": ("No proactive swap policy for predictive failures",),
        "People": ("Alert ownership unclear",),
    },
    prevention=(
        "Proactively swap drives on predictive failure",
        "Give alert tuning a named owner and a monthly review",
    ),
))

# ---------------------------------------------------------------------------- power

_register(FaultMode(
    code="PSU_FAILED",
    kind=ComponentKind.PSU,
    title="Power supply failed: server running on a single PSU",
    severity=Severity.SEV2,
    health=Health.FAILED,
    symptoms={"status_ok": 0, "output_watts": 0, "temp_c": 25},
    repair=(
        "Confirm the partner PSU is healthy and carrying the full load",
        "Check the PDU outlet and cord first: a dead feed looks like a dead PSU",
        "Hot-swap the failed PSU (same wattage and efficiency rating)",
        "Verify both PSUs report OK and load is shared again",
    ),
    hazards=("esd", "electrical"),
    five_whys=(
        "Why is the server on one PSU? PSU-B reports failed with zero output.",
        "Why did PSU-B fail? An internal capacitor failed after a long service life.",
        "Why so old? This PSU model is past its recommended replacement age.",
        "Why wasn't it replaced? No age-based PSU refresh is tracked for this fleet.",
        "Why not tracked? Asset records don't store PSU install dates separately from the host.",
    ),
    fishbone={
        "Equipment": ("Capacitor ageing", "Fan inside PSU seized"),
        "Environment": ("High ambient temperature shortens life",),
        "Materials": ("Known-weak PSU revision",),
        "Measurement": ("No PSU age in asset database",),
        "Method": ("No preventive refresh cycle",),
    },
    prevention=(
        "Record FRU-level install dates in the asset database",
        "Plan age-based PSU refreshes before end of life",
    ),
))

_register(FaultMode(
    code="PSU_INPUT_LOST",
    kind=ComponentKind.PSU,
    title="PSU has no input power: suspect cord, PDU outlet or upstream feed",
    severity=Severity.SEV2,
    health=Health.FAILED,
    symptoms={"input_voltage": 0, "output_watts": 0},
    repair=(
        "Do not swap the PSU yet: it is reporting OK, it just isn't being fed",
        "Inspect the power cord seating at both ends and the retention clip",
        "Check the PDU outlet and breaker status on the PDU display",
        "If several hosts on the same feed are affected, escalate to facilities (PDU/upstream)",
    ),
    hazards=("electrical",),
    five_whys=(
        "Why has the PSU no input? The power cord was partially unseated.",
        "Why unseated? It was knocked during work on the neighbouring server.",
        "Why could it be knocked out? The cord had no retention clip fitted.",
        "Why no clip? Clips weren't included in the install kit for this rack type.",
        "Why not in the kit? The kit bill of materials was never updated after a design change.",
    ),
    fishbone={
        "Equipment": ("Loose PDU outlet",),
        "Materials": ("Missing cord retention clips",),
        "Method": ("Install kit missing parts",),
        "People": ("Cable disturbed during adjacent work",),
        "Environment": ("Crowded rear of rack makes cables easy to snag",),
    },
    prevention=(
        "Add retention clips to the install kit",
        "Tug-test power cords at the end of every rear-of-rack job",
    ),
))

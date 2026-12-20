# Code written by Claude (AI). Idea and direction: Rubaiya. Each function has a plain-English line.
"""The fault catalogue: how hardware fails on a data hall floor.

Each entry explains one failure the way I would explain it to a new colleague:
what you see (symptoms), why it usually happens (five whys and fishbone), what
to do (repair steps) and what can hurt you while you do it (hazards).

The simulator uses ``symptoms`` to break things. The diagnostics engine never
reads this file to find a fault. It has to work it out from the telemetry, just
like a person would.
"""

# Rubaiya's note: Seventeen ways for a server to have a bad day. Each one taught me a new word,
# and a few taught me a new respect for fans.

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
    """Everything about one kind of fault: symptoms, repair, hazards, whys and prevention."""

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
    """Add a fault to the catalogue, and refuse duplicates or unknown categories."""
    if fault.code in CATALOG:
        raise ValueError(f"Duplicate fault code {fault.code}")
    unknown = set(fault.fishbone) - set(FISHBONE_CATEGORIES)
    if unknown:
        raise ValueError(f"{fault.code}: unknown fishbone categories {unknown}")
    CATALOG[fault.code] = fault
    return fault


def get(code: str) -> FaultMode:
    """Look up a fault by its code, with a helpful error if the code is wrong."""
    try:
        return CATALOG[code]
    except KeyError:
        known = ", ".join(sorted(CATALOG))
        raise KeyError(f"Unknown fault code {code!r}. Known codes: {known}") from None


# --------------------------------------------------------------------------- disks

_register(
    FaultMode(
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
            "Why was the panel missing? The last rack change did not include a blanking-panel check.",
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
    )
)

_register(
    FaultMode(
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
    )
)

# ---------------------------------------------------------------------------- power

_register(
    FaultMode(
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
            "Why is the server on one PSU? One of its two PSUs reports failed with zero output.",
            "Why did PSU-B fail? An internal capacitor failed after a long service life.",
            "Why so old? This PSU model is past its recommended replacement age.",
            "Why was not it replaced? No age-based PSU refresh is tracked for this fleet.",
            "Why not tracked? Asset records do not store PSU install dates separately from the host.",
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
    )
)

_register(
    FaultMode(
        code="PSU_INPUT_LOST",
        kind=ComponentKind.PSU,
        title="PSU has no input power: suspect cord, PDU outlet or upstream feed",
        severity=Severity.SEV2,
        health=Health.FAILED,
        symptoms={"input_voltage": 0, "output_watts": 0},
        repair=(
            "Do not swap the PSU yet: it is reporting OK, it just is not being fed",
            "Inspect the power cord seating at both ends and the retention clip",
            "Check the PDU outlet and breaker status on the PDU display",
            "If several hosts on the same feed are affected, escalate to facilities (PDU/upstream)",
        ),
        hazards=("electrical",),
        five_whys=(
            "Why has the PSU no input? The power cord was partially unseated.",
            "Why unseated? It was knocked during work on the neighbouring server.",
            "Why could it be knocked out? The cord had no retention clip fitted.",
            "Why no clip? Clips were not included in the install kit for this rack type.",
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
    )
)

# -------------------------------------------------------------------------- network

_register(
    FaultMode(
        code="NIC_LINK_DOWN",
        kind=ComponentKind.NIC,
        title="Network link down: host unreachable on its primary interface",
        severity=Severity.SEV2,
        health=Health.FAILED,
        symptoms={"link_up": 0, "speed_gbps": 0, "rx_power_dbm": -40.0},
        repair=(
            "Check whether other hosts in the rack are down too (ToR problem, not this host)",
            "Inspect the link LEDs on both the NIC and the switch port",
            "Clean and re-seat the optic/DAC, then swap the cable with a known-good one",
            "If still down, swap the optic, then the NIC itself",
            "Confirm link, speed and a clean error counter before closing",
        ),
        hazards=("esd", "laser"),
        five_whys=(
            "Why is the host unreachable? Its uplink shows no light (rx power -40 dBm).",
            "Why no light? The fibre patch lead was cracked near the connector.",
            "Why cracked? It was bent tighter than its minimum bend radius.",
            "Why so tight? The cable management arm pinches it when the server is slid out.",
            "Why was not that noticed? Cable routing is not inspected after server maintenance.",
        ),
        fishbone={
            "Equipment": ("Failed optic", "Failed NIC port"),
            "Materials": ("Damaged patch lead",),
            "Method": ("No post-maintenance cable inspection",),
            "People": ("Cable routed through cable arm pinch point",),
            "Measurement": ("No optical power trend alerting",),
        },
        prevention=(
            "Inspect cable routing after any slide-out maintenance",
            "Alert on rx optical power trending down before the link drops",
        ),
    )
)

_register(
    FaultMode(
        code="NIC_CRC_ERRORS",
        kind=ComponentKind.NIC,
        title="High CRC errors: dirty or damaged optic/cable",
        severity=Severity.SEV3,
        health=Health.DEGRADED,
        symptoms={"crc_errors_1h": 5400, "rx_power_dbm": -9.8},
        repair=(
            "Inspect the fibre end-face with a scope: most CRC storms are dirt",
            "Clean both ends with a one-click cleaner, re-inspect, re-seat",
            "Clear counters and watch for five minutes",
            "If errors continue, replace the optic, then the patch lead",
        ),
        hazards=("laser",),
        five_whys=(
            "Why are CRC errors climbing? Frames are arriving corrupted.",
            "Why corrupted? Received optical power is low (-9.8 dBm).",
            "Why low? The connector end-face is contaminated.",
            "Why contaminated? It was plugged in without being inspected and cleaned.",
            "Why skipped? Fibre scopes are not in every technician's toolkit.",
        ),
        fishbone={
            "Equipment": ("Ageing optic", "Marginal switch port"),
            "Materials": ("Dust caps not used on spares",),
            "Method": ("Inspect-clean-inspect not standard",),
            "Measurement": ("Error counters not baselined",),
            "People": ("Toolkit missing fibre scope",),
        },
        prevention=(
            "Make inspect-clean-inspect mandatory for every fibre connection",
            "Put a fibre scope in every toolkit",
        ),
    )
)

_register(
    FaultMode(
        code="NIC_LINK_FLAP",
        kind=ComponentKind.NIC,
        title="Link flapping: interface bouncing up and down",
        severity=Severity.SEV3,
        health=Health.DEGRADED,
        symptoms={"link_flaps_1h": 17, "crc_errors_1h": 340},
        repair=(
            "Check the switch-side logs for the same flaps (confirms the physical layer)",
            "Re-seat the optic or DAC on both ends",
            "Swap the cable, then the optic, testing after each change (one variable at a time)",
            "Check NIC firmware against the approved baseline",
        ),
        hazards=("esd", "laser"),
        five_whys=(
            "Why does the link flap? The DAC cable loses signal intermittently.",
            "Why intermittently? The connector latch is damaged so it sits loose.",
            "Why damaged? It was removed by pulling the cable, not the pull tab.",
            "Why pulled? The pull tab was tucked behind other cables and hard to reach.",
            "Why hard to reach? Cable dressing in that rack is overcrowded.",
        ),
        fishbone={
            "Equipment": ("Loose connector latch", "NIC firmware bug"),
            "Environment": ("Overcrowded cabling",),
            "Method": ("Cables removed by pulling the lead",),
            "Measurement": ("Flaps only visible in switch logs",),
        },
        prevention=(
            "Re-dress cabling in overcrowded racks",
            "Teach and enforce pull-tab removal",
        ),
    )
)

_register(
    FaultMode(
        code="NIC_SPEED_MISMATCH",
        kind=ComponentKind.NIC,
        title="Link negotiated below expected speed",
        severity=Severity.SEV4,
        health=Health.DEGRADED,
        symptoms={"speed_gbps": 10},
        repair=(
            "Compare the optic part number with the approved 25G optic list",
            "Check the switch port configuration for a forced speed",
            "Replace the optic with the correct type and confirm 25G link",
        ),
        hazards=("laser",),
        five_whys=(
            "Why is the link at 10G? The installed optic only supports 10G.",
            "Why the wrong optic? It was taken from a mixed spares bin.",
            "Why mixed? 10G and 25G optics look nearly identical and share a bin.",
            "Why shared? Spares storage is not labelled by speed.",
            "Why not labelled? No one owns spares-room organisation.",
        ),
        fishbone={
            "Materials": ("Wrong optic type in spares",),
            "Method": ("Spares bins not separated by speed",),
            "Measurement": ("Speed not checked at link-up",),
            "People": ("Look-alike parts",),
        },
        prevention=("Label and separate spares by speed", "Check negotiated speed before closing"),
    )
)

_register(
    FaultMode(
        code="OPTIC_DOM_DRIFT",
        kind=ComponentKind.NIC,
        title="Optic light level drifting low: link still clean, but not for long",
        severity=Severity.SEV4,
        health=Health.DEGRADED,
        symptoms={"rx_power_dbm": -7.2},
        repair=(
            "Plan the fix for the next visit: nothing is broken yet, but the margin is going",
            "Inspect and clean both fibre ends, then read rx power again",
            "If it is still low, swap the optic and compare the readings",
            "Record the before and after values in the ticket",
        ),
        hazards=("laser",),
        five_whys=(
            "Why was the optic flagged? Its received light level dropped to about -7 dBm.",
            "Why did the light drop? The far-end optic's laser is getting weaker with age.",
            "Why was it not replaced earlier? Nobody watches light levels until errors start.",
            "Why only errors? Monitoring alerts on CRC counters, not on optical power.",
            "Why not on optical power? The DOM readings are collected but have no thresholds.",
        ),
        fishbone={
            "Equipment": ("Ageing laser in the far-end optic",),
            "Materials": ("Slightly dirty connector",),
            "Measurement": ("No threshold on rx power",),
            "Method": ("Fix only after errors appear",),
        },
        prevention=("Alert on rx power trends, not only on CRC errors",),
    )
)

# --------------------------------------------------------------------------- memory

_register(
    FaultMode(
        code="DIMM_CORRECTABLE_ECC",
        kind=ComponentKind.DIMM,
        title="DIMM logging a storm of correctable ECC errors",
        severity=Severity.SEV3,
        health=Health.DEGRADED,
        symptoms={"correctable_ecc_24h": 2600},
        repair=(
            "Pull the memory error log to confirm one specific DIMM, not the whole channel",
            "Schedule a drain of the host: correctable storms often turn uncorrectable",
            "Power down, ESD strap on, replace the DIMM in the identified slot",
            "Run a memory test and confirm the counter stays at zero",
        ),
        hazards=("esd", "hot_surface"),
        five_whys=(
            "Why is the host noisy? One DIMM logs thousands of correctable errors per day.",
            "Why that DIMM? A memory cell on it is failing.",
            "Why failing? This DIMM batch has a known early-life defect.",
            "Why still in service? The batch advisory was not matched against installed serials.",
            "Why not matched? Vendor advisories are not linked to the asset database.",
        ),
        fishbone={
            "Equipment": ("Failing DRAM cell", "Marginal memory controller channel"),
            "Materials": ("Defective DIMM batch",),
            "Measurement": ("ECC threshold too high to warn early",),
            "Method": ("Vendor advisories not cross-checked",),
        },
        prevention=("Match vendor advisories against installed serials automatically",),
    )
)

_register(
    FaultMode(
        code="DIMM_UNCORRECTABLE_ECC",
        kind=ComponentKind.DIMM,
        title="Uncorrectable memory error: host crashed or was fenced",
        severity=Severity.SEV2,
        health=Health.FAILED,
        symptoms={"uncorrectable_ecc": 1, "correctable_ecc_24h": 4100},
        repair=(
            "Keep the host out of service: it is not safe to run customer workloads",
            "Identify the DIMM from the machine-check log",
            "Power down, ESD strap on, replace the DIMM, check the slot for debris",
            "Run an extended memory test before returning the host to service",
        ),
        hazards=("esd", "hot_surface"),
        five_whys=(
            "Why did the host crash? An uncorrectable ECC error triggered a machine check.",
            "Why uncorrectable? Correctable errors had been growing for days.",
            "Why not acted on? The correctable error alert fired but nobody drained the host.",
            "Why not drained? The runbook did not say correctable storms need action.",
            "Why not in the runbook? It was written before ECC storm data was collected.",
        ),
        fishbone={
            "Equipment": ("Failed DIMM",),
            "Method": ("Runbook ignored correctable storms",),
            "Measurement": ("Storm alert lacked severity",),
            "People": ("Alert fatigue",),
        },
        prevention=("Auto-drain hosts on correctable ECC storms", "Update the memory runbook"),
    )
)

# ---------------------------------------------------------------------- thermal/fan

_register(
    FaultMode(
        code="FAN_FAILED",
        kind=ComponentKind.FAN,
        title="Chassis fan stopped",
        severity=Severity.SEV3,
        health=Health.FAILED,
        symptoms={"rpm": 0},
        repair=(
            "Check whether the other fans have ramped up to compensate",
            "Hot-swap the fan module (most are tool-less), mind your fingers",
            "Confirm rpm returns to normal and CPU temps settle",
        ),
        hazards=("moving_parts", "esd"),
        five_whys=(
            "Why is the fan at 0 rpm? Its bearing seized.",
            "Why seized? Dust build-up over a long service life.",
            "Why dusty? Filters in this hall were changed late last quarter.",
            "Why late? The filter schedule slipped during a busy build season.",
            "Why did it slip? Maintenance tasks are not protected when build work peaks.",
        ),
        fishbone={
            "Equipment": ("Bearing wear",),
            "Environment": ("Dust in the air path",),
            "Method": ("Filter changes delayed",),
        },
        prevention=("Protect preventive maintenance slots during busy periods",),
    )
)

_register(
    FaultMode(
        code="CPU_THERMAL_THROTTLE",
        kind=ComponentKind.CPU,
        title="CPU running hot and throttling",
        severity=Severity.SEV2,
        health=Health.DEGRADED,
        symptoms={"temp_c": 97, "throttle_events_1h": 320},
        repair=(
            "Check inlet temperature first: if the room is hot, the CPU is a symptom",
            "Check all chassis fans spin and airflow is not blocked by cables",
            "If only this CPU is hot, re-apply thermal paste or re-seat the heatsink",
            "Confirm temperatures drop and throttle events stop",
        ),
        hazards=("esd", "hot_surface"),
        five_whys=(
            "Why is the CPU throttling? It is running at 97°C, above its limit.",
            "Why so hot? The heatsink is not transferring heat well.",
            "Why? The thermal paste dried out and the heatsink was slightly loose.",
            "Why loose? It was not torqued to spec after the last CPU swap.",
            "Why not torqued? The repair procedure had no torque step or torque driver.",
        ),
        fishbone={
            "Equipment": ("Loose heatsink",),
            "Materials": ("Dried thermal compound",),
            "Method": ("No torque spec in procedure",),
            "Environment": ("High inlet temperature",),
        },
        prevention=("Add torque specs and a torque driver to CPU procedures",),
    )
)

_register(
    FaultMode(
        code="BMC_UNRESPONSIVE",
        kind=ComponentKind.BMC,
        title="BMC not responding: server runs fine, but we are blind to it",
        severity=Severity.SEV3,
        health=Health.DEGRADED,
        symptoms={"responding": 0},
        repair=(
            "Confirm the host itself is healthy and serving: this is a monitoring outage",
            "Check the BMC network cable and its switch port",
            "Try a BMC reset (cold reset of the controller only, not the host)",
            "If it still does not answer, schedule a host drain and a full power cycle",
        ),
        hazards=("esd",),
        five_whys=(
            "Why is the server unmonitored? Its BMC stopped answering on the management network.",
            "Why did it stop? The BMC firmware hung after its event log filled up.",
            "Why did the log fill up? Thousands of noisy sensor events were never cleared.",
            "Why were they not cleared? Log clearing is a manual step that nobody owns.",
            "Why manual? The fleet tools never added automatic log rotation for BMCs.",
        ),
        fishbone={
            "Equipment": ("BMC firmware hang",),
            "Measurement": ("Noisy sensor flooding the event log",),
            "Method": ("No automatic log rotation",),
            "People": ("Nobody owns BMC housekeeping",),
        },
        prevention=("Rotate BMC event logs automatically", "Alert when the event log is 90% full"),
    )
)

# ------------------------------------------------------------------ rack/site level

_register(
    FaultMode(
        code="RACK_HOT_AISLE",
        kind=None,
        title="Rack-wide high inlet temperature: cooling or containment problem",
        severity=Severity.SEV1,
        health=Health.DEGRADED,
        repair=(
            "Treat as a facilities event: escalate to the cooling/mechanical team now",
            "Check containment doors and missing blanking panels around the rack",
            "Look for a failed CRAH/CRAC unit or a closed floor tile upstream",
            "Do not swap server parts: they are victims, not the cause",
        ),
        hazards=("heat_stress",),
        five_whys=(
            "Why are inlet temps high? Hot exhaust air is mixing back into the cold aisle.",
            "Why mixing? A containment door was propped open.",
            "Why propped open? It was blocking a cart during a delivery.",
            "Why not closed after? No one owned the door once the delivery was done.",
            "Why no owner? Deliveries into contained aisles have no checklist.",
        ),
        fishbone={
            "Equipment": ("CRAH unit fault", "Failed containment door closer"),
            "Environment": ("Hot air recirculation",),
            "Method": ("No delivery checklist for contained aisles",),
            "People": ("Door propped open",),
            "Measurement": ("Inlet sensors only per row, not per rack",),
        },
        prevention=("Add a containment check to delivery procedures", "Fit door-open alarms"),
    )
)

_register(
    FaultMode(
        code="RACK_PDU_FEED_LOST",
        kind=None,
        title="One power feed lost across a rack: PDU or upstream breaker",
        severity=Severity.SEV1,
        health=Health.DEGRADED,
        repair=(
            "Every host is now on a single feed: one more fault drops the whole rack",
            "Escalate to facilities/electrical; do not open the PDU yourself",
            "Check the PDU display and upstream breaker status with the electrical team",
            "Once restored, confirm every PSU on that feed reports input again",
        ),
        hazards=("electrical", "arc_flash"),
        five_whys=(
            "Why did every PSU on one side lose input? That side's PDU stopped supplying power.",
            "Why? Its upstream breaker tripped.",
            "Why tripped? The rack's B-feed load exceeded the breaker rating.",
            "Why overloaded? New servers were added without updating the power budget.",
            "Why no budget update? Capacity planning and installs use separate spreadsheets.",
        ),
        fishbone={
            "Equipment": ("Breaker tripped", "PDU controller fault"),
            "Method": ("Power budget not checked before install",),
            "Measurement": ("Per-feed load not alerted near limit",),
            "People": ("Planning and install teams not synced",),
        },
        prevention=(
            "Gate new installs on an updated power budget",
            "Alert at 80% of breaker rating per feed",
        ),
    )
)

_register(
    FaultMode(
        code="RACK_TOR_DOWN",
        kind=None,
        title="Top-of-rack switch down or isolated: whole rack unreachable",
        severity=Severity.SEV1,
        health=Health.FAILED,
        repair=(
            "Confirm many hosts in one rack lost link at the same moment (it is the switch)",
            "Check ToR power, status LEDs and console access",
            "Check uplink optics and cables from the ToR to the aggregation layer",
            "Coordinate with network engineering before power cycling or replacing the ToR",
        ),
        hazards=("electrical", "laser", "manual_handling"),
        five_whys=(
            "Why is the rack unreachable? All ToR uplinks went down together.",
            "Why together? The ToR rebooted into a bad state after a power blip.",
            "Why a power blip? Both ToR PSUs were plugged into the same PDU feed.",
            "Why the same feed? The cabling diagram showed A/B but the install did not follow it.",
            "Why not caught? No A/B feed verification at rack handover.",
        ),
        fishbone={
            "Equipment": ("Switch software crash", "Failed switch PSU"),
            "Method": ("No A/B power verification at handover",),
            "Materials": ("Uplink optic failure",),
            "People": ("Diagram not followed",),
        },
        prevention=("Verify A/B power diversity at rack handover",),
    )
)

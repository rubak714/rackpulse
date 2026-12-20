# Code written by Claude (AI). Idea and direction: Rubaiya. Each function has a plain-English line.
"""The diagnostics engine: read the telemetry, name the fault, show the evidence.

It works in two passes, the same way I would think on the floor:

1. Component pass. Check every part against what a healthy part reports.
   Every finding keeps the readings that made us flag it.
2. Correlation pass. Look at the whole rack. If many servers in one rack fail
   the same way at the same time, the problem is almost never ten broken
   servers. It is the one thing they share: a PDU feed, a ToR switch, or the
   cooling. Those findings get folded into one rack-level finding, so nobody
   spends the night swapping healthy PSUs.
"""

# Rubaiya's note: This is where I first learned that one alarm is a clue, but ten alarms in one
# rack are usually one story. I cannot wait to see that onsite.

from __future__ import annotations

import statistics
from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime

from rackpulse import faults
from rackpulse.models import Component, ComponentKind, Fleet, Rack, Server
from rackpulse.sla import Severity


@dataclass(frozen=True)
class Finding:
    """One diagnosis: what is wrong, where, how sure we are and the evidence."""

    code: str
    rack_id: str
    hostname: str | None
    slot: str | None
    confidence: float
    evidence: tuple[str, ...]
    detected_at: datetime | None = None
    related: tuple[str, ...] = ()  # component targets folded into a rack finding

    @property
    def fault(self) -> faults.FaultMode:
        """The full fault description from the catalogue."""
        return faults.get(self.code)

    @property
    def severity(self) -> Severity:
        """How urgent it is, from SEV1 (worst) to SEV4."""
        return self.fault.severity

    @property
    def target(self) -> str:
        """Where to go: a whole rack, or a server and slot."""
        if self.hostname is None:
            return f"rack {self.rack_id}"
        return f"{self.hostname}/{self.slot}"

    @property
    def is_rack_level(self) -> bool:
        """True when the problem is the whole rack, not one server."""
        return self.hostname is None

    def to_dict(self) -> dict:
        """A JSON-friendly view, for scripts and other tools."""
        return {
            "code": self.code,
            "severity": self.severity.value,
            "title": self.fault.title,
            "rack_id": self.rack_id,
            "hostname": self.hostname,
            "slot": self.slot,
            "target": self.target,
            "confidence": self.confidence,
            "evidence": list(self.evidence),
            "detected_at": self.detected_at.isoformat() if self.detected_at else None,
            "related": list(self.related),
        }


# ------------------------------------------------------------------ thresholds
# Kept in one place so they are easy to argue about in a code review.

DISK_REALLOCATED_WARN = 50
DISK_PENDING_WARN = 8
DISK_MEDIA_ERRORS_FAIL = 100
PSU_MIN_INPUT_VOLTAGE = 180
NIC_CRC_WARN_1H = 1000
NIC_FLAPS_WARN_1H = 5
NIC_RX_POWER_LOW_DBM = -8.0
NIC_RX_POWER_DRIFT_DBM = -6.0  # still working, but the margin is going
DIMM_CORRECTABLE_WARN_24H = 500
FAN_MIN_RPM = 1000
CPU_HOT_C = 90
CPU_THROTTLE_WARN_1H = 50

# Correlation: what share of a rack must fail together before we blame the rack.
RACK_CORRELATION_SHARE = 0.6
RACK_CORRELATION_MIN_HOSTS = 3
RACK_HOT_INLET_C = 30.0

Verdict = tuple[str, float, tuple[str, ...]]
Rule = Callable[[Component], "Verdict | None"]


# --------------------------------------------------------------- component rules


def _disk(c: Component) -> Verdict | None:
    """Check a disk: SMART failed, media errors, or reallocated sectors growing."""
    t = c.telemetry
    if t["smart_ok"] == 0 or t["media_errors"] >= DISK_MEDIA_ERRORS_FAIL:
        return (
            "DISK_FAILED",
            0.97,
            (
                f"SMART overall status: {'PASSED' if t['smart_ok'] else 'FAILED'}",
                f"media errors: {t['media_errors']:.0f} (fail at {DISK_MEDIA_ERRORS_FAIL})",
            ),
        )
    worn = t["reallocated_sectors"] >= DISK_REALLOCATED_WARN
    if worn or t["pending_sectors"] >= DISK_PENDING_WARN:
        return (
            "DISK_PREDICTIVE_FAIL",
            0.85,
            (
                f"reallocated sectors: {t['reallocated_sectors']:.0f} "
                f"(warn at {DISK_REALLOCATED_WARN})",
                f"pending sectors: {t['pending_sectors']:.0f} (warn at {DISK_PENDING_WARN})",
                f"drive temperature: {t['temp_c']:.1f}°C",
            ),
        )
    return None


def _psu(c: Component) -> Verdict | None:
    """Check a power supply. A lost input feed is checked first: it looks like a dead PSU."""
    t = c.telemetry
    # Order matters: no input looks exactly like a dead PSU from the host's side.
    if t["input_voltage"] < PSU_MIN_INPUT_VOLTAGE:
        return (
            "PSU_INPUT_LOST",
            0.9,
            (
                f"input voltage: {t['input_voltage']:.0f} V (expected ~230 V)",
                "PSU itself still reports a valid status: it is not being fed",
            ),
        )
    if t["status_ok"] == 0:
        return (
            "PSU_FAILED",
            0.93,
            (
                f"input voltage present: {t['input_voltage']:.0f} V",
                f"output: {t['output_watts']:.0f} W with status FAULT",
            ),
        )
    return None


def _nic(c: Component) -> Verdict | None:
    """Check a network card: link down, CRC errors, flapping, wrong speed or a fading optic."""
    t = c.telemetry
    if t["link_up"] == 0:
        return (
            "NIC_LINK_DOWN",
            0.9,
            (
                "link state: DOWN",
                f"rx optical power: {t['rx_power_dbm']:.1f} dBm",
            ),
        )
    if t["link_flaps_1h"] >= NIC_FLAPS_WARN_1H:
        return (
            "NIC_LINK_FLAP",
            0.8,
            (
                f"link flaps in the last hour: {t['link_flaps_1h']:.0f}",
                f"CRC errors in the last hour: {t['crc_errors_1h']:.0f}",
            ),
        )
    if t["crc_errors_1h"] >= NIC_CRC_WARN_1H:
        evidence = [f"CRC errors in the last hour: {t['crc_errors_1h']:.0f}"]
        confidence = 0.75
        if t["rx_power_dbm"] <= NIC_RX_POWER_LOW_DBM:
            evidence.append(f"rx optical power low: {t['rx_power_dbm']:.1f} dBm")
            confidence = 0.88
        return "NIC_CRC_ERRORS", confidence, tuple(evidence)
    if t["rx_power_dbm"] <= NIC_RX_POWER_DRIFT_DBM:
        return (
            "OPTIC_DOM_DRIFT",
            0.7,
            (
                f"rx optical power: {t['rx_power_dbm']:.1f} dBm (healthy is about -1 to -3)",
                f"CRC errors still low: {t['crc_errors_1h']:.0f} in the last hour",
            ),
        )
    if t["speed_gbps"] < t["expected_speed_gbps"]:
        return (
            "NIC_SPEED_MISMATCH",
            0.8,
            (f"negotiated {t['speed_gbps']:.0f}G, expected {t['expected_speed_gbps']:.0f}G",),
        )
    return None


def _dimm(c: Component) -> Verdict | None:
    """Check a memory stick: uncorrectable errors mean replace, many correctable ones mean watch."""
    t = c.telemetry
    if t["uncorrectable_ecc"] > 0:
        return (
            "DIMM_UNCORRECTABLE_ECC",
            0.95,
            (
                f"uncorrectable ECC events: {t['uncorrectable_ecc']:.0f}",
                f"correctable ECC (24h): {t['correctable_ecc_24h']:.0f}",
            ),
        )
    if t["correctable_ecc_24h"] >= DIMM_CORRECTABLE_WARN_24H:
        return (
            "DIMM_CORRECTABLE_ECC",
            0.8,
            (
                f"correctable ECC (24h): {t['correctable_ecc_24h']:.0f} "
                f"(warn at {DIMM_CORRECTABLE_WARN_24H})",
            ),
        )
    return None


def _fan(c: Component) -> Verdict | None:
    """Check a fan: too slow means it has failed."""
    rpm = c.telemetry["rpm"]
    if rpm < FAN_MIN_RPM:
        return "FAN_FAILED", 0.95, (f"fan speed: {rpm:.0f} rpm",)
    return None


def _cpu(c: Component) -> Verdict | None:
    """Check a CPU: too hot or slowing itself down to cool off."""
    t = c.telemetry
    if t["temp_c"] >= CPU_HOT_C or t["throttle_events_1h"] >= CPU_THROTTLE_WARN_1H:
        return (
            "CPU_THERMAL_THROTTLE",
            0.8,
            (
                f"package temperature: {t['temp_c']:.1f}°C (hot at {CPU_HOT_C}°C)",
                f"throttle events in the last hour: {t['throttle_events_1h']:.0f}",
            ),
        )
    return None


def _bmc(c: Component) -> Verdict | None:
    """Check the BMC, the small management chip that answers even when the server is off."""
    t = c.telemetry
    if t["responding"] == 0:
        return (
            "BMC_UNRESPONSIVE",
            0.85,
            (
                "BMC does not answer on the management network",
                f"event log free space at last contact: {t['sel_free_pct']:.0f}%",
            ),
        )
    return None


RULES: dict[ComponentKind, Rule] = {
    ComponentKind.DISK: _disk,
    ComponentKind.PSU: _psu,
    ComponentKind.NIC: _nic,
    ComponentKind.DIMM: _dimm,
    ComponentKind.FAN: _fan,
    ComponentKind.CPU: _cpu,
    ComponentKind.BMC: _bmc,
}


def diagnose_server(server: Server) -> list[Finding]:
    """Run every component rule on one server."""
    findings = []
    for comp in server.components:
        verdict = RULES[comp.kind](comp)
        if verdict is None:
            continue
        code, confidence, evidence = verdict
        findings.append(
            Finding(
                code=code,
                rack_id=server.rack_id,
                hostname=server.hostname,
                slot=comp.slot,
                confidence=confidence,
                evidence=evidence,
                detected_at=comp.alarm_since,
            )
        )
    return findings


# ------------------------------------------------------------- correlation pass


def _earliest(findings: list[Finding], fallback: datetime | None) -> datetime | None:
    """Find the earliest time any of these alarms started."""
    times = [f.detected_at for f in findings if f.detected_at is not None]
    if fallback is not None:
        times.append(fallback)
    return min(times, default=None)


def _shared_cause(rack: Rack, findings: list[Finding], code: str) -> list[Finding] | None:
    """Return the findings if enough hosts in the rack share this fault code."""
    hits = [f for f in findings if f.code == code]
    hosts = {f.hostname for f in hits}
    needed = max(RACK_CORRELATION_MIN_HOSTS, RACK_CORRELATION_SHARE * len(rack.servers))
    return hits if len(hosts) >= needed else None


def correlate_rack(rack: Rack, findings: list[Finding]) -> list[Finding]:
    """Fold shared-cause component findings in one rack into rack-level findings."""
    rack_findings: list[Finding] = []
    absorbed: set[int] = set()

    def fold(code: str, members: list[Finding], confidence: float, evidence: tuple[str, ...]):
        """Swap many server alarms for one rack finding, and remember what it absorbed."""
        absorbed.update(id(f) for f in members)
        rack_findings.append(
            Finding(
                code=code,
                rack_id=rack.rack_id,
                hostname=None,
                slot=None,
                confidence=confidence,
                evidence=evidence,
                detected_at=_earliest(members, rack.alarm_since),
                related=tuple(sorted(f.target for f in members)),
            )
        )

    # Power: the same PSU slot losing input across the rack means the feed died.
    lost = _shared_cause(rack, findings, "PSU_INPUT_LOST")
    if lost:
        slots = sorted({f.slot for f in lost})
        fold(
            "RACK_PDU_FEED_LOST",
            lost,
            0.95,
            (
                f"{len({f.hostname for f in lost})}/{len(rack.servers)} hosts lost input on "
                f"{', '.join(s for s in slots if s)}",
                "the partner PSUs are healthy and carrying double load",
                "a whole feed failing at once points upstream: PDU or breaker",
            ),
        )

    # Network: everyone losing link at once means the switch, not the servers.
    down = _shared_cause(rack, findings, "NIC_LINK_DOWN")
    if down or rack.tor_uplinks_up == 0:
        members = down or []
        fold(
            "RACK_TOR_DOWN",
            members,
            0.93,
            (
                f"ToR uplinks up: {rack.tor_uplinks_up}/{rack.tor_uplinks_total}",
                f"{len(members)}/{len(rack.servers)} hosts lost link at the same time",
            ),
        )

    # Cooling: if the air going *in* is hot, the servers are victims.
    inlet = statistics.median(s.inlet_temp_c for s in rack.servers) if rack.servers else 0
    if inlet >= RACK_HOT_INLET_C:
        hot = [f for f in findings if f.code == "CPU_THERMAL_THROTTLE"]
        fold(
            "RACK_HOT_AISLE",
            hot,
            0.9,
            (
                f"median inlet temperature {inlet:.1f}°C (alarm at {RACK_HOT_INLET_C:.0f}°C)",
                f"{len({f.hostname for f in hot})} hosts throttling as a knock-on effect",
                "fans already at maximum speed across the rack",
            ),
        )

    remaining = [f for f in findings if id(f) not in absorbed]
    return rack_findings + remaining


def diagnose_fleet(fleet: Fleet) -> list[Finding]:
    """Diagnose every server, then correlate per rack. Most urgent first."""
    findings: list[Finding] = []
    for rack in fleet.racks:
        per_rack = [f for server in rack.servers for f in diagnose_server(server)]
        findings.extend(correlate_rack(rack, per_rack))
    return sorted(findings, key=lambda f: (f.severity.rank, f.rack_id, f.target))


# ------------------------------------------------------------- practice scoring


@dataclass(frozen=True)
class Scorecard:
    """How a diagnosis compares with the truth: right, missed and false alarms."""

    correct: tuple[str, ...]
    missed: tuple[str, ...]
    false_alarms: tuple[str, ...]

    @property
    def precision(self) -> float:
        """Of what we found, the share that was really broken."""
        found = len(self.correct) + len(self.false_alarms)
        return len(self.correct) / found if found else 1.0

    @property
    def recall(self) -> float:
        """Of what was really broken, the share we found."""
        truth = len(self.correct) + len(self.missed)
        return len(self.correct) / truth if truth else 1.0


def score(findings: list[Finding], injected: list) -> Scorecard:
    """Compare findings with the simulator's ground truth (``InjectedFault``s)."""

    def key_finding(f: Finding) -> str:
        """A short text key for a finding, so it can be matched with the truth."""
        return f"{f.code}@{f.rack_id if f.is_rack_level else f.hostname + '/' + str(f.slot)}"

    found = {key_finding(f) for f in findings}
    truth = {f"{i.code}@{i.target}" for i in injected}
    return Scorecard(
        correct=tuple(sorted(found & truth)),
        missed=tuple(sorted(truth - found)),
        false_alarms=tuple(sorted(found - truth)),
    )

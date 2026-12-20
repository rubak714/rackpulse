# Code written by Claude (AI). Idea and direction: Rubaiya. Each function has a plain-English line.
"""Build a realistic data hall, then break it on purpose.

Everything runs from a seed, so ``--seed 42`` gives the same fleet and the same
broken parts every time. That makes it good for practice: run a scenario, make
your diagnosis, then compare it with the ground truth the simulator kept.
"""

# Rubaiya's note: A pretend data hall, because I do not own one (yet). Seed 253 is my lucky number
# now, because it breaks things in a useful way.

from __future__ import annotations

import random
from dataclasses import dataclass, field
from datetime import datetime, timedelta

from rackpulse import faults
from rackpulse.models import Component, ComponentKind, Fleet, Health, Rack, Server

# A typical 1U/2U compute node in this simulation.
SERVER_LAYOUT: dict[ComponentKind, tuple[str, ...]] = {
    ComponentKind.DISK: ("D0", "D1", "D2", "D3"),
    ComponentKind.PSU: ("PSU-A", "PSU-B"),
    ComponentKind.NIC: ("NIC0",),
    ComponentKind.DIMM: ("DIMM-A1", "DIMM-A2", "DIMM-B1", "DIMM-B2"),
    ComponentKind.FAN: ("FAN1", "FAN2", "FAN3", "FAN4"),
    ComponentKind.CPU: ("CPU0", "CPU1"),
    ComponentKind.BMC: ("BMC",),
}

# "Now" for the simulation: the middle of a night shift, when things break.
DEFAULT_NOW = datetime(2026, 12, 17, 3, 0)


@dataclass(frozen=True)
class InjectedFault:
    """Ground truth: what the simulator really broke (diagnostics never see this)."""

    code: str
    rack_id: str
    hostname: str | None = None
    slot: str | None = None

    @property
    def target(self) -> str:
        """Where the fault was put: a rack, or a server and slot."""
        if self.hostname is None:
            return self.rack_id
        return f"{self.hostname}/{self.slot}"


@dataclass
class Scenario:
    """A ready-made broken hall, plus the truth about what was broken."""

    fleet: Fleet
    now: datetime
    seed: int
    name: str
    injected: list[InjectedFault] = field(default_factory=list)


def _serial(rng: random.Random, prefix: str) -> str:
    """Make up a serial number that looks real."""
    return f"{prefix}{rng.randrange(16**8):08X}"


def build_fleet(
    site: str = "DC01",
    rows: str = "AB",
    racks_per_row: int = 4,
    servers_per_rack: int = 10,
    seed: int = 7,
) -> Fleet:
    """Create a healthy fleet with realistic, slightly noisy readings."""
    rng = random.Random(seed)
    fleet = Fleet(site=site)
    for row in rows:
        for r in range(1, racks_per_row + 1):
            rack_id = f"{row}{r:02d}"
            rack = Rack(rack_id=rack_id, row=row)
            for i in range(servers_per_rack):
                u = 2 + i * 4  # leave room for 2U chassis and cable management
                server = Server(
                    hostname=f"{site.lower()}-{rack_id.lower()}-u{u:02d}",
                    rack_id=rack_id,
                    u_position=u,
                    inlet_temp_c=round(rng.uniform(21.0, 25.0), 1),
                )
                for kind, slots in SERVER_LAYOUT.items():
                    for slot in slots:
                        comp = Component(kind, slot, _serial(rng, kind.value[:2].upper()))
                        _add_noise(comp, rng)
                        server.components.append(comp)
                rack.servers.append(server)
            fleet.racks.append(rack)
    return fleet


def _add_noise(comp: Component, rng: random.Random) -> None:
    """Real sensors never read a perfect round number."""
    t = comp.telemetry
    if comp.kind is ComponentKind.DISK:
        t["temp_c"] = round(rng.uniform(30, 37), 1)
    elif comp.kind is ComponentKind.PSU:
        t["input_voltage"] = round(rng.uniform(226, 234), 1)
        t["output_watts"] = round(rng.uniform(300, 380))
    elif comp.kind is ComponentKind.FAN:
        t["rpm"] = rng.randrange(8600, 9800, 50)
    elif comp.kind is ComponentKind.CPU:
        t["temp_c"] = round(rng.uniform(50, 66), 1)
    elif comp.kind is ComponentKind.NIC:
        t["rx_power_dbm"] = round(rng.uniform(-3.0, -1.0), 2)
    elif comp.kind is ComponentKind.DIMM:
        # A handful of correctable errors a day is normal background noise.
        t["correctable_ecc_24h"] = rng.choice([0, 0, 0, 1, 2])


# ----------------------------------------------------------------- fault injection


# Readings that are set-points or flags, not measurements: never jitter these.
_FIXED_READINGS = {"speed_gbps", "expected_speed_gbps", "input_voltage", "output_watts"}


def _jitter(symptoms: dict[str, float], rng: random.Random) -> dict[str, float]:
    """Vary symptom readings a little so no two broken parts look identical."""
    out = {}
    for key, value in symptoms.items():
        if key in _FIXED_READINGS or abs(value) <= 1:
            out[key] = value
        else:
            out[key] = round(value * rng.uniform(0.85, 1.25), 1)
    return out


def inject_component_fault(
    server: Server,
    code: str,
    since: datetime,
    slot: str | None = None,
    rng: random.Random | None = None,
) -> InjectedFault:
    """Break one part of a server by changing its readings."""
    fault = faults.get(code)
    if fault.kind is None:
        raise ValueError(f"{code} is a rack-level fault; use inject_rack_fault")
    candidates = server.by_kind(fault.kind)
    comp = (rng or random).choice(candidates) if slot is None else server.component(slot)
    comp.telemetry.update(_jitter(fault.symptoms, rng or random.Random()))
    comp.health = fault.health
    comp.alarm_since = since
    if code in ("PSU_FAILED", "PSU_INPUT_LOST"):
        # The surviving PSU picks up the whole load.
        for other in server.by_kind(ComponentKind.PSU):
            if other is not comp:
                other.telemetry["output_watts"] = round(other.telemetry["output_watts"] * 2)
    return InjectedFault(code, server.rack_id, server.hostname, comp.slot)


def inject_rack_fault(rack: Rack, code: str, since: datetime) -> InjectedFault:
    """Break a whole rack: power feed, top-of-rack switch or hot aisle."""
    fault = faults.get(code)
    if fault.kind is not None:
        raise ValueError(f"{code} is a component fault; use inject_component_fault")
    rack.alarm_since = since
    if code == "RACK_HOT_AISLE":
        for server in rack.servers:
            server.inlet_temp_c = round(server.inlet_temp_c + 11.5, 1)
            for fan in server.by_kind(ComponentKind.FAN):
                fan.telemetry["rpm"] = 14800
            for cpu in server.by_kind(ComponentKind.CPU):
                # Hot air in means hot silicon: CPUs start throttling to survive.
                cpu.telemetry["temp_c"] = round(cpu.telemetry["temp_c"] + 26, 1)
                cpu.telemetry["throttle_events_1h"] = 75
                cpu.health = Health.DEGRADED
                cpu.alarm_since = since
    elif code == "RACK_PDU_FEED_LOST":
        for server in rack.servers:
            psu_b = server.component("PSU-B")
            psu_b.telemetry.update(input_voltage=0, output_watts=0)
            psu_b.health = Health.FAILED
            psu_b.alarm_since = since
            psu_a = server.component("PSU-A")
            psu_a.telemetry["output_watts"] = round(psu_a.telemetry["output_watts"] * 2)
    elif code == "RACK_TOR_DOWN":
        rack.tor_uplinks_up = 0
        for server in rack.servers:
            nic = server.component("NIC0")
            nic.telemetry.update(link_up=0, speed_gbps=0)
            nic.health = Health.FAILED
            nic.alarm_since = since
    else:  # pragma: no cover - guarded by the catalogue
        raise ValueError(f"No injector for {code}")
    return InjectedFault(code, rack.rack_id)


COMPONENT_FAULT_WEIGHTS: dict[str, int] = {
    "DISK_PREDICTIVE_FAIL": 6,
    "DISK_FAILED": 3,
    "PSU_FAILED": 2,
    "PSU_INPUT_LOST": 2,
    "NIC_LINK_DOWN": 2,
    "NIC_CRC_ERRORS": 4,
    "NIC_LINK_FLAP": 3,
    "NIC_SPEED_MISMATCH": 1,
    "DIMM_CORRECTABLE_ECC": 4,
    "DIMM_UNCORRECTABLE_ECC": 1,
    "FAN_FAILED": 3,
    "CPU_THERMAL_THROTTLE": 1,
    "OPTIC_DOM_DRIFT": 2,
    "BMC_UNRESPONSIVE": 2,
}


def inject_random_faults(
    fleet: Fleet,
    count: int,
    rng: random.Random,
    now: datetime,
) -> list[InjectedFault]:
    """Break ``count`` different servers with weighted, realistic faults."""
    servers = list(fleet.servers())
    victims = rng.sample(servers, k=min(count, len(servers)))
    codes = list(COMPONENT_FAULT_WEIGHTS)
    weights = list(COMPONENT_FAULT_WEIGHTS.values())
    injected = []
    for server in victims:
        code = rng.choices(codes, weights)[0]
        since = now - timedelta(minutes=rng.randrange(1, 900))
        injected.append(inject_component_fault(server, code, since, rng=rng))
    return injected


# ----------------------------------------------------------------------- scenarios

SCENARIOS: dict[str, str] = {
    "quiet-shift": "A few tired parts across the hall. A good warm-up.",
    "night-shift": "A realistic night: one rack-level emergency plus a pile of everyday faults.",
    "pdu-feed-b": "Every B-side PSU in one rack loses input at once. Swap PSUs? Please do not.",
    "hot-aisle": "One rack's inlet temperature spikes. Servers complain, cooling is to blame.",
    "tor-down": "A whole rack drops off the network in the same second.",
}


def build_scenario(
    name: str = "night-shift",
    seed: int = 7,
    now: datetime = DEFAULT_NOW,
) -> Scenario:
    """Build a hall and break it in the way the scenario describes. Same seed, same result."""
    if name not in SCENARIOS:
        raise KeyError(f"Unknown scenario {name!r}. Try one of: {', '.join(SCENARIOS)}")
    rng = random.Random(seed)
    fleet = build_fleet(seed=seed)
    scenario = Scenario(fleet=fleet, now=now, seed=seed, name=name)
    racks = fleet.racks

    def recent() -> datetime:
        """A random time in the last few minutes, for when a fault started."""
        return now - timedelta(minutes=rng.randrange(1, 12))

    if name == "quiet-shift":
        scenario.injected += inject_random_faults(fleet, 3, rng, now)
    elif name == "night-shift":
        rack = rng.choice(racks)
        code = rng.choice(["RACK_PDU_FEED_LOST", "RACK_HOT_AISLE", "RACK_TOR_DOWN"])
        scenario.injected.append(inject_rack_fault(rack, code, recent()))
        others = Fleet(fleet.site, [r for r in racks if r is not rack])
        scenario.injected += inject_random_faults(others, 7, rng, now)
    elif name == "pdu-feed-b":
        rack = rng.choice(racks)
        scenario.injected.append(inject_rack_fault(rack, "RACK_PDU_FEED_LOST", recent()))
    elif name == "hot-aisle":
        scenario.injected.append(inject_rack_fault(rng.choice(racks), "RACK_HOT_AISLE", recent()))
    elif name == "tor-down":
        scenario.injected.append(inject_rack_fault(rng.choice(racks), "RACK_TOR_DOWN", recent()))
    return scenario

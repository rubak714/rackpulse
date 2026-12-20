# Code written by Claude (AI). Idea and direction: Rubaiya. Each function has a plain-English line.
"""The fleet model: site, racks, servers and parts.

A fleet is a site full of racks. A rack is a column of servers. A server is a
box of parts, and every part reports a few numbers (telemetry). I kept it this
small on purpose, so I can read the whole file in one go and still trust the
diagnostics built on top of it.
"""

# Rubaiya's note: Reading the data model made me ask what a rack, a server and a part really
# are. Turns out a server is mostly fans with opinions.

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum


class ComponentKind(str, Enum):
    """The field-replaceable units (FRUs) a technician actually swaps."""

    DISK = "disk"
    PSU = "psu"
    NIC = "nic"
    DIMM = "dimm"
    FAN = "fan"
    CPU = "cpu"
    BMC = "bmc"


class Health(str, Enum):
    """Health ordered from best to worst, so ``max()`` gives the worst."""

    OK = "ok"
    DEGRADED = "degraded"
    FAILED = "failed"

    @property
    def rank(self) -> int:
        """A number for sorting: ok is 0, degraded is 1, failed is 2."""
        return {"ok": 0, "degraded": 1, "failed": 2}[self.value]


def worst(healths: list[Health]) -> Health:
    """Return the most serious health state in a list (OK if empty)."""
    return max(healths, key=lambda h: h.rank, default=Health.OK)


# What a perfectly happy part looks like. Every diagnostic rule measures
# against these numbers, the same way you would compare a reading to the spec sheet.
BASELINE_TELEMETRY: dict[ComponentKind, dict[str, float]] = {
    ComponentKind.DISK: {
        "smart_ok": 1,
        "reallocated_sectors": 0,
        "pending_sectors": 0,
        "media_errors": 0,
        "temp_c": 34,
    },
    ComponentKind.PSU: {
        "status_ok": 1,
        "input_voltage": 230,
        "output_watts": 340,
        "temp_c": 41,
    },
    ComponentKind.NIC: {
        "link_up": 1,
        "speed_gbps": 25,
        "expected_speed_gbps": 25,
        "crc_errors_1h": 0,
        "link_flaps_1h": 0,
        "rx_power_dbm": -2.1,
    },
    ComponentKind.DIMM: {
        "correctable_ecc_24h": 0,
        "uncorrectable_ecc": 0,
    },
    ComponentKind.FAN: {
        "rpm": 9200,
    },
    ComponentKind.CPU: {
        "temp_c": 58,
        "throttle_events_1h": 0,
        "mce_count": 0,
    },
    ComponentKind.BMC: {
        "responding": 1,
        "sel_free_pct": 80,
    },
}


@dataclass
class Component:
    """One field-replaceable unit sitting in a named slot."""

    kind: ComponentKind
    slot: str
    serial: str
    health: Health = Health.OK
    telemetry: dict[str, float] = field(default_factory=dict)
    # When the BMC first logged an alarm for this part (None while healthy).
    alarm_since: datetime | None = None

    def __post_init__(self) -> None:
        # Start from the healthy baseline and let callers override readings.
        """Fill in healthy default readings for anything not given."""
        merged = dict(BASELINE_TELEMETRY[self.kind])
        merged.update(self.telemetry)
        self.telemetry = merged

    @property
    def label(self) -> str:
        """A short name like 'DISK 3'."""
        return f"{self.kind.value.upper()} {self.slot}"


@dataclass
class Server:
    """A server sitting at a U position inside a rack."""

    hostname: str
    rack_id: str
    u_position: int
    components: list[Component] = field(default_factory=list)
    inlet_temp_c: float = 23.0

    def by_kind(self, kind: ComponentKind) -> list[Component]:
        """All parts of one kind in this server, for example every fan."""
        return [c for c in self.components if c.kind == kind]

    def component(self, slot: str) -> Component:
        """The part in a given slot, or an error if the slot is empty."""
        for comp in self.components:
            if comp.slot == slot:
                return comp
        raise KeyError(f"{self.hostname} has no component in slot {slot!r}")

    @property
    def health(self) -> Health:
        """The server is as healthy as its sickest part."""
        return worst([c.health for c in self.components])


@dataclass
class Rack:
    """A rack: a column of servers plus a top-of-rack (ToR) switch."""

    rack_id: str
    row: str
    servers: list[Server] = field(default_factory=list)
    tor_uplinks_total: int = 4
    tor_uplinks_up: int = 4
    # When a rack-level alarm (cooling, power feed, ToR) first fired.
    alarm_since: datetime | None = None

    @property
    def health(self) -> Health:
        """The rack is as healthy as its worst server or switch uplink."""
        states = [s.health for s in self.servers]
        if self.tor_uplinks_up == 0:
            states.append(Health.FAILED)
        elif self.tor_uplinks_up < self.tor_uplinks_total:
            states.append(Health.DEGRADED)
        return worst(states)


@dataclass
class Fleet:
    """Everything on one site, e.g. a single data hall."""

    site: str
    racks: list[Rack] = field(default_factory=list)

    def servers(self) -> Iterator[Server]:
        """Every server in the hall, rack by rack."""
        for rack in self.racks:
            yield from rack.servers

    def rack(self, rack_id: str) -> Rack:
        """Find a rack by its id."""
        for rack in self.racks:
            if rack.rack_id == rack_id:
                return rack
        raise KeyError(f"No rack called {rack_id!r} at {self.site}")

    def server(self, hostname: str) -> Server:
        """Find a server by its name."""
        for server in self.servers():
            if server.hostname == hostname:
                return server
        raise KeyError(f"No server called {hostname!r} at {self.site}")

    @property
    def server_count(self) -> int:
        """How many servers the hall has."""
        return sum(len(r.servers) for r in self.racks)

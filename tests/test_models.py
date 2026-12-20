# Tests written by Claude (AI). Idea and direction: Rubaiya. The test names say what they check.
# Rubaiya's note: Small tests for the building blocks. Boring in the best way.

import pytest

from rackpulse.models import (
    BASELINE_TELEMETRY,
    Component,
    ComponentKind,
    Fleet,
    Health,
    Rack,
    Server,
    worst,
)


def test_component_starts_from_healthy_baseline():
    disk = Component(ComponentKind.DISK, "D0", "SN1")
    assert disk.telemetry == BASELINE_TELEMETRY[ComponentKind.DISK]


def test_component_overrides_merge_into_baseline():
    disk = Component(ComponentKind.DISK, "D0", "SN1", telemetry={"pending_sectors": 8})
    assert disk.telemetry["pending_sectors"] == 8
    assert disk.telemetry["smart_ok"] == 1


def test_baseline_is_not_shared_between_components():
    a = Component(ComponentKind.FAN, "F0", "SN1")
    b = Component(ComponentKind.FAN, "F1", "SN2")
    a.telemetry["rpm"] = 0
    assert b.telemetry["rpm"] == BASELINE_TELEMETRY[ComponentKind.FAN]["rpm"]


def test_worst_health_wins():
    assert worst([Health.OK, Health.FAILED, Health.DEGRADED]) is Health.FAILED
    assert worst([]) is Health.OK


def test_server_health_is_its_worst_component():
    server = Server(
        "h1",
        "R1",
        1,
        [
            Component(ComponentKind.DISK, "D0", "SN1"),
            Component(ComponentKind.PSU, "PSU-A", "SN2", health=Health.DEGRADED),
        ],
    )
    assert server.health is Health.DEGRADED


def test_rack_health_counts_tor_uplinks():
    rack = Rack("R1", "A", servers=[], tor_uplinks_up=3)
    assert rack.health is Health.DEGRADED
    rack.tor_uplinks_up = 0
    assert rack.health is Health.FAILED


def test_fleet_lookups():
    server = Server("h1", "R1", 1)
    fleet = Fleet("DC01", [Rack("R1", "A", [server])])
    assert fleet.server("h1") is server
    assert fleet.rack("R1").servers == [server]
    assert fleet.server_count == 1
    with pytest.raises(KeyError):
        fleet.server("nope")
    with pytest.raises(KeyError):
        server.component("D9")

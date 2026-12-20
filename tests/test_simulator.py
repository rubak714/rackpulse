# Tests written by Claude (AI). Idea and direction: Rubaiya. The test names say what they check.
# Rubaiya's note: Same seed, same broken parts. Reproducible chaos is the best kind of chaos.

import random

import pytest

from rackpulse import simulator
from rackpulse.models import ComponentKind, Health


def test_fleet_shape_and_naming():
    fleet = simulator.build_fleet(rows="AB", racks_per_row=2, servers_per_rack=3)
    assert [r.rack_id for r in fleet.racks] == ["A01", "A02", "B01", "B02"]
    assert fleet.server_count == 12
    first = fleet.racks[0].servers[0]
    assert first.hostname == "dc01-a01-u02"
    assert len(first.by_kind(ComponentKind.PSU)) == 2


def test_fresh_fleet_is_healthy():
    fleet = simulator.build_fleet()
    assert all(s.health is Health.OK for s in fleet.servers())


def test_same_seed_same_fleet():
    a = simulator.build_scenario("night-shift", seed=11)
    b = simulator.build_scenario("night-shift", seed=11)
    assert a.injected == b.injected


def test_component_injection_applies_symptoms():
    fleet = simulator.build_fleet(servers_per_rack=1, racks_per_row=1, rows="A")
    server = next(fleet.servers())
    injected = simulator.inject_component_fault(
        server, "FAN_FAILED", simulator.DEFAULT_NOW, slot="FAN2"
    )
    fan = server.component("FAN2")
    assert fan.telemetry["rpm"] == 0
    assert fan.health is Health.FAILED
    assert injected.target == f"{server.hostname}/FAN2"


def test_rack_and_component_injectors_refuse_the_wrong_kind():
    fleet = simulator.build_fleet(servers_per_rack=1, racks_per_row=1, rows="A")
    with pytest.raises(ValueError):
        server = next(fleet.servers())
        simulator.inject_component_fault(server, "RACK_TOR_DOWN", simulator.DEFAULT_NOW)
    with pytest.raises(ValueError):
        simulator.inject_rack_fault(fleet.racks[0], "FAN_FAILED", simulator.DEFAULT_NOW)


def test_pdu_feed_loss_hits_every_b_side_psu():
    scenario = simulator.build_scenario("pdu-feed-b", seed=3)
    rack = scenario.fleet.rack(scenario.injected[0].rack_id)
    assert all(s.component("PSU-B").telemetry["input_voltage"] == 0 for s in rack.servers)


def test_random_faults_hit_distinct_servers():
    fleet = simulator.build_fleet()
    injected = simulator.inject_random_faults(fleet, 5, random.Random(1), simulator.DEFAULT_NOW)
    assert len({f.hostname for f in injected}) == 5


@pytest.mark.parametrize("name", list(simulator.SCENARIOS))
def test_every_scenario_builds(name):
    scenario = simulator.build_scenario(name, seed=5)
    assert scenario.injected


def test_unknown_scenario():
    with pytest.raises(KeyError):
        simulator.build_scenario("chaos-monkey")

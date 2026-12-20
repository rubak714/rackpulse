# Tests written by Claude (AI). Idea and direction: Rubaiya. The test names say what they check.
# Rubaiya's note: Every rule has to earn its place here. A rule without a test is just a strong
# opinion.

import pytest

from rackpulse import diagnostics, faults, simulator
from rackpulse.models import Component, ComponentKind, Server


def one_server():
    fleet = simulator.build_fleet(rows="A", racks_per_row=1, servers_per_rack=1)
    return fleet, next(fleet.servers())


def test_healthy_fleet_has_no_findings():
    assert diagnostics.diagnose_fleet(simulator.build_fleet()) == []


component_faults = [code for code, fault in faults.CATALOG.items() if fault.kind is not None]


@pytest.mark.parametrize("code", component_faults)
def test_every_component_fault_is_diagnosed_from_telemetry_alone(code):
    _, server = one_server()
    injected = simulator.inject_component_fault(server, code, simulator.DEFAULT_NOW)
    findings = diagnostics.diagnose_server(server)
    assert [(f.code, f.slot) for f in findings] == [(code, injected.slot)]
    assert findings[0].evidence
    assert findings[0].detected_at == simulator.DEFAULT_NOW


def test_input_loss_is_not_mistaken_for_a_dead_psu():
    psu = Component(ComponentKind.PSU, "PSU-B", "SN", telemetry={"input_voltage": 0})
    server = Server("h", "R", 1, [psu])
    assert diagnostics.diagnose_server(server)[0].code == "PSU_INPUT_LOST"


def test_low_rx_power_raises_crc_confidence():
    noisy = Component(ComponentKind.NIC, "NIC0", "S", telemetry={"crc_errors_1h": 2000})
    dim = Component(
        ComponentKind.NIC, "NIC0", "S", telemetry={"crc_errors_1h": 2000, "rx_power_dbm": -10}
    )
    rule = diagnostics.RULES[ComponentKind.NIC]
    assert rule(dim)[1] > rule(noisy)[1]


@pytest.mark.parametrize(
    "scenario, code",
    [
        ("pdu-feed-b", "RACK_PDU_FEED_LOST"),
        ("tor-down", "RACK_TOR_DOWN"),
        ("hot-aisle", "RACK_HOT_AISLE"),
    ],
)
def test_rack_events_are_folded_into_one_finding(scenario, code):
    sc = simulator.build_scenario(scenario, seed=4)
    findings = diagnostics.diagnose_fleet(sc.fleet)
    assert [f.code for f in findings] == [code]
    rack = findings[0]
    assert rack.is_rack_level and rack.target == f"rack {rack.rack_id}"
    assert len(rack.related) == len(sc.fleet.rack(rack.rack_id).servers) * (
        2 if code == "RACK_HOT_AISLE" else 1
    )


def test_two_lonely_failures_do_not_blame_the_rack():
    fleet = simulator.build_fleet(rows="A", racks_per_row=1)
    for server in fleet.racks[0].servers[:2]:
        simulator.inject_component_fault(server, "PSU_INPUT_LOST", simulator.DEFAULT_NOW, "PSU-B")
    codes = [f.code for f in diagnostics.diagnose_fleet(fleet)]
    assert codes == ["PSU_INPUT_LOST", "PSU_INPUT_LOST"]


def test_findings_are_sorted_most_urgent_first():
    sc = simulator.build_scenario("night-shift", seed=7)
    ranks = [f.severity.rank for f in diagnostics.diagnose_fleet(sc.fleet)]
    assert ranks == sorted(ranks)


@pytest.mark.parametrize("seed", range(10))
@pytest.mark.parametrize("name", list(simulator.SCENARIOS))
def test_engine_matches_ground_truth(name, seed):
    sc = simulator.build_scenario(name, seed=seed)
    card = diagnostics.score(diagnostics.diagnose_fleet(sc.fleet), sc.injected)
    assert card.recall == 1.0, card.missed
    assert card.precision == 1.0, card.false_alarms


def test_scorecard_counts_misses_and_false_alarms():
    sc = simulator.build_scenario("quiet-shift", seed=1)
    card = diagnostics.score([], sc.injected)
    assert card.recall == 0.0 and card.precision == 1.0
    assert len(card.missed) == len(sc.injected)


def test_finding_to_dict_is_json_ready():
    import json

    sc = simulator.build_scenario("pdu-feed-b", seed=2)
    data = diagnostics.diagnose_fleet(sc.fleet)[0].to_dict()
    assert json.loads(json.dumps(data)) == data
    assert data["severity"] == "SEV1" and data["hostname"] is None
    assert len(data["related"]) == 10

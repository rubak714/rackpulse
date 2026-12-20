# Tests written by Claude (AI). Idea and direction: Rubaiya. The test names say what they check.
# Rubaiya's note: If a hazard is missing from a checklist, this file says no. I like a test that
# says no.

import pytest

from rackpulse import faults
from rackpulse.safety import GENERAL_CHECKS, HAZARDS, SafetyGate, SafetyGateError


@pytest.mark.parametrize("code", list(faults.CATALOG))
def test_every_fault_hazard_is_defined(code):
    for key in faults.get(code).hazards:
        assert key in HAZARDS


def test_gate_includes_general_checks_and_hazard_controls():
    gate = SafetyGate.for_fault("PSU_FAILED")
    texts = [i.text for i in gate.items]
    assert texts[: len(GENERAL_CHECKS)] == list(GENERAL_CHECKS)
    assert any("PDU feed" in t for t in texts)  # electrical control
    assert any("wrist strap" in t.lower() for t in texts)  # esd control


def test_stop_work_authority_is_always_on_the_list():
    for code in faults.CATALOG:
        assert any("Stop-work" in i.text for i in SafetyGate.for_fault(code).items)


def test_repair_is_blocked_until_every_item_is_ticked():
    gate = SafetyGate.for_fault("NIC_CRC_ERRORS")
    with pytest.raises(SafetyGateError, match="blocked"):
        gate.require_cleared()
    for i in range(len(gate.items) - 1):
        gate.acknowledge(i)
    with pytest.raises(SafetyGateError, match="1 safety item"):
        gate.require_cleared()
    gate.acknowledge(len(gate.items) - 1)
    gate.require_cleared()
    assert gate.cleared


def test_markdown_shows_ticked_and_open_items():
    gate = SafetyGate.for_fault("FAN_FAILED")
    gate.acknowledge(0)
    md = gate.to_markdown()
    assert md.count("- [x]") == 1
    assert "(moving_parts)" in md

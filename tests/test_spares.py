# Tests written by Claude (AI). Idea and direction: Rubaiya. The test names say what they check.
# Rubaiya's note: Tests both a full shelf and an empty one, because real shelves are never as full
# as the spreadsheet says.

from datetime import timedelta

import pytest

from rackpulse import faults, simulator, spares, triage
from rackpulse.diagnostics import Finding

NOW = simulator.DEFAULT_NOW


def incident(code, minutes_ago, host):
    f = Finding(code, "A01", host, "X", 0.9, ("e",), NOW - timedelta(minutes=minutes_ago))
    return f


def test_every_fault_has_a_part_decision():
    assert set(spares.PART_FOR_FAULT) == set(faults.CATALOG)


def test_most_urgent_job_gets_the_last_part():
    sev2 = incident("DISK_FAILED", 30, "urgent")  # SEV2
    sev3 = incident("DISK_PREDICTIVE_FAIL", 30, "later")  # SEV3
    incidents = triage.open_incidents([sev3, sev2], NOW)
    plans = spares.plan_parts(incidents, NOW, stock={"disk": 1})
    by_host = {p.incident.finding.hostname: p.status for p in plans}
    assert by_host == {
        "urgent": spares.PartStatus.RESERVED,
        "later": spares.PartStatus.OUT_OF_STOCK,
    }


def test_rack_and_cable_jobs_need_no_part():
    incidents = triage.open_incidents([incident("PSU_INPUT_LOST", 5, "h")], NOW)
    plan = spares.plan_parts(incidents, NOW)[0]
    assert plan.status is spares.PartStatus.NOT_NEEDED
    assert plan.note == "no part needed"


def test_the_stock_passed_in_is_not_changed():
    stock = {"fan": 1}
    incidents = triage.open_incidents([incident("FAN_FAILED", 5, "h")], NOW)
    spares.plan_parts(incidents, NOW, stock=stock)
    assert stock == {"fan": 1}


def test_parse_stock_overrides_the_default():
    stock = spares.parse_stock("disk=0, PSU=3")
    assert stock["disk"] == 0 and stock["psu"] == 3 and stock["fan"] == 2


@pytest.mark.parametrize("bad", ["disk", "disk=two", "=3"])
def test_parse_stock_explains_bad_input(bad):
    with pytest.raises(ValueError, match="part=count"):
        spares.parse_stock(bad)

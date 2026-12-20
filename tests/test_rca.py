# Tests written by Claude (AI). Idea and direction: Rubaiya. The test names say what they check.
# Rubaiya's note: Checks that every report stays blameless and complete. The fishbone has to have
# all its bones.

import pytest

from rackpulse import diagnostics, faults, rca, simulator, triage


def incidents_for(scenario, seed=7):
    sc = simulator.build_scenario(scenario, seed=seed)
    return sc, triage.open_incidents(diagnostics.diagnose_fleet(sc.fleet), sc.now)


def test_report_has_every_section():
    sc, incidents = incidents_for("quiet-shift")
    report = rca.build_report(incidents[0], sc.now)
    for heading in (
        "## What happened",
        "## Evidence",
        "## Timeline",
        "## Five whys",
        "## Fishbone",
        "## Actions",
        "## Safety notes",
    ):
        assert heading in report
    assert "blameless" in report
    assert "**Root cause:**" in report


def test_rack_level_report_lists_affected_components():
    sc, incidents = incidents_for("pdu-feed-b")
    report = rca.build_report(incidents[0], sc.now)
    assert "shared-cause event" in report
    assert report.count("/PSU-B`") == 10


@pytest.mark.parametrize("code", list(faults.CATALOG))
def test_fishbone_is_valid_looking_mermaid(code):
    chart = rca.fishbone_mermaid(faults.get(code))
    assert chart.startswith("```mermaid\nflowchart LR")
    assert chart.endswith("```")
    # Quotes inside labels would break Mermaid.
    for line in chart.splitlines()[2:-4]:
        assert line.count('"') % 2 == 0


def test_five_whys_table_has_five_rows():
    table = rca.five_whys_table(faults.get("DISK_FAILED"))
    assert len(table.splitlines()) == 2 + 5

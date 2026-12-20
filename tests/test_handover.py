# Tests written by Claude (AI). Idea and direction: Rubaiya. The test names say what they check.
# Rubaiya's note: Testing a report sounds boring until you realise a missing line can mean a
# missed job.

from rackpulse import diagnostics, handover, simulator, triage


def report(name="night-shift", seed=12):
    sc = simulator.build_scenario(name, seed=seed)
    incidents = triage.open_incidents(diagnostics.diagnose_fleet(sc.fleet), sc.now)
    return incidents, handover.build_handover(incidents, sc.now)


def test_handover_has_every_section():
    _, md = report()
    for heading in (
        "# Shift hand-over",
        "## Already breached",
        "## Will breach in the next 4h",
        "## Waiting (on track)",
        "## Be careful with",
        "## Notes for the next shift",
    ):
        assert heading in md
    assert "**Go first:**" in md


def test_every_incident_appears_exactly_once():
    incidents, md = report()
    for inc in incidents:
        assert md.count(f"| {inc.id} |") == 1


def test_rack_events_are_called_out():
    _, md = report("tor-down", seed=1)
    assert "## Rack-level events" in md
    assert "alarms folded in" in md


def test_quiet_handover():
    md = handover.build_handover([], simulator.DEFAULT_NOW)
    assert "All quiet" in md
    assert md.count("_None._") == 3


def test_handover_lists_missing_parts():
    incidents, md = report(seed=253)
    assert "Every job that needs a part has one" in md
    md = handover.build_handover(incidents, simulator.DEFAULT_NOW, stock={})
    assert "order one" in md

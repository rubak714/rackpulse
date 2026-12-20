# Tests written by Claude (AI). Idea and direction: Rubaiya. The test names say what they check.
# Rubaiya's note: Makes sure the worst fault is always first in line. No queue jumping for easy
# jobs.

from datetime import timedelta

from rackpulse import diagnostics, simulator, triage
from rackpulse.diagnostics import Finding
from rackpulse.sla import SlaState

NOW = simulator.DEFAULT_NOW


def finding(code, minutes_ago, host="h1"):
    return Finding(code, "A01", host, "X", 0.9, ("e",), NOW - timedelta(minutes=minutes_ago))


def test_one_incident_per_finding_with_stable_ids():
    incidents = triage.open_incidents([finding("FAN_FAILED", 5), finding("DISK_FAILED", 50)], NOW)
    assert [i.id for i in incidents] == ["INC-DC01-0001", "INC-DC01-0002"]
    # Oldest detection gets the lowest number.
    assert incidents[0].finding.code == "DISK_FAILED"


def test_auto_acknowledge_only_once_half_the_response_window_has_passed():
    fresh, old = triage.open_incidents(
        [finding("RACK_TOR_DOWN", 1), finding("RACK_HOT_AISLE", 20)], NOW
    )[::-1]
    assert fresh.acknowledged_at is None
    assert old.acknowledged_at == old.opened_at + timedelta(minutes=2, seconds=30)


def test_severity_beats_lateness():
    late_sev3 = finding("FAN_FAILED", 60 * 30, "late")
    fresh_sev1 = finding("RACK_PDU_FEED_LOST", 1, "fresh")
    queue = triage.triage(triage.open_incidents([late_sev3, fresh_sev1], NOW), NOW)
    assert queue[0].finding.code == "RACK_PDU_FEED_LOST"
    assert queue[1].clock(NOW).state is SlaState.BREACHED


def test_within_a_severity_the_closest_to_breach_goes_first():
    a = finding("DISK_FAILED", 30, "a")
    b = finding("DISK_FAILED", 200, "b")
    queue = triage.triage(triage.open_incidents([a, b], NOW), NOW)
    assert [i.finding.hostname for i in queue] == ["b", "a"]


def test_resolved_incidents_leave_the_queue():
    inc = triage.open_incidents([finding("FAN_FAILED", 5)], NOW)
    inc[0].resolved_at = NOW
    assert triage.triage(inc, NOW) == []


def test_summary_headline():
    sc = simulator.build_scenario("night-shift", seed=7)
    incidents = triage.open_incidents(diagnostics.diagnose_fleet(sc.fleet), sc.now)
    summary = triage.summarize(incidents, sc.now)
    assert summary.total == len(incidents)
    assert summary.first_up.finding.severity.value == "SEV1"
    assert "SEV1" in summary.headline()


def test_quiet_summary():
    assert "quiet" in triage.summarize([], NOW).headline()


def test_forecast_lists_what_breaches_next_soonest_first():
    a = finding("FAN_FAILED", 60 * 22, "a")  # SEV3, about 2h left
    b = finding("DISK_FAILED", 60 * 3, "b")  # SEV2, about 1h left
    c = finding("FAN_FAILED", 10, "c")  # SEV3, almost a full day left
    incidents = triage.open_incidents([a, b, c], NOW)
    soon = triage.forecast(incidents, NOW, hours=3)
    assert [i.finding.hostname for i in soon] == ["b", "a"]


def test_forecast_skips_already_breached():
    late = finding("FAN_FAILED", 60 * 30, "late")
    assert triage.forecast(triage.open_incidents([late], NOW), NOW, hours=100) == []


def test_replay_shows_breaches_as_the_clock_moves():
    a = finding("DISK_FAILED", 60 * 3, "a")  # SEV2, about 1h left
    incidents = triage.open_incidents([a], NOW)
    snaps = triage.replay(incidents, NOW, hours=2, step_minutes=30)
    assert len(snaps) == 5
    assert snaps[0].by_state.get("breached", 0) == 0
    assert snaps[-1].by_state == {"breached": 1}
    went_red = [s for s in snaps if s.newly_breached]
    assert len(went_red) == 1 and went_red[0].newly_breached == (incidents[0].id,)


def test_replay_rejects_a_zero_step():
    import pytest

    with pytest.raises(ValueError):
        triage.replay([], NOW, hours=1, step_minutes=0)

# Tests written by Claude (AI). Idea and direction: Rubaiya. The test names say what they check.
# Rubaiya's note: Time is tricky to test, so the clock is always passed in. Best trick I picked up
# here.

from datetime import datetime, timedelta

from rackpulse.sla import Severity, SlaClock, SlaState, humanize

T0 = datetime(2026, 12, 17, 8, 0)


def clock(sev, minutes_open, **kw):
    return SlaClock(sev, opened_at=T0, now=T0 + timedelta(minutes=minutes_open), **kw)


def test_severity_rank_orders_urgency():
    assert sorted(Severity, key=lambda s: s.rank)[0] is Severity.SEV1


def test_fresh_incident_is_on_track_when_acknowledged():
    c = clock(Severity.SEV3, 10, acknowledged_at=T0 + timedelta(minutes=2))
    assert c.state is SlaState.ON_TRACK


def test_missed_response_window_is_a_breach():
    # SEV1 must be picked up within 5 minutes.
    assert clock(Severity.SEV1, 6).state is SlaState.BREACHED


def test_at_risk_in_last_quarter_of_window():
    ack = T0 + timedelta(minutes=1)
    # SEV2 resolve window is 4h; 3h20m in leaves 40m (about 17%).
    assert clock(Severity.SEV2, 200, acknowledged_at=ack).state is SlaState.AT_RISK


def test_resolve_window_breach():
    ack = T0 + timedelta(minutes=1)
    assert clock(Severity.SEV2, 241, acknowledged_at=ack).state is SlaState.BREACHED


def test_resolved_in_time_is_met():
    c = clock(Severity.SEV2, 300, acknowledged_at=T0, resolved_at=T0 + timedelta(hours=3))
    assert c.state is SlaState.MET


def test_humanize():
    assert humanize(timedelta(hours=2, minutes=5)) == "2h 05m"
    assert humanize(timedelta(minutes=-14)) == "-14m"
    assert humanize(timedelta(seconds=30)) == "0m"

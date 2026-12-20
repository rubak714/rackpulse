# Tests written by Claude (AI). Idea and direction: Rubaiya. The test names say what they check.
# Rubaiya's note: Fixtures that look like real smartctl and ethtool output. I want to add one from
# my own machine soon.

from pathlib import Path

from rackpulse import diagnostics, parsers
from rackpulse.models import ComponentKind

FIXTURES = Path(__file__).parent / "fixtures"


def read(name):
    return (FIXTURES / name).read_text()


def test_healthy_smartctl_has_no_finding():
    parsed = parsers.parse_smartctl(read("smartctl_healthy.txt"))
    t = parsed.component.telemetry
    assert t["smart_ok"] == 1 and t["reallocated_sectors"] == 0 and t["temp_c"] == 34
    assert set(parsed.found) >= {"smart_ok", "reallocated_sectors", "pending_sectors"}
    assert diagnostics.RULES[ComponentKind.DISK](parsed.component) is None


def test_failing_disk_is_predictive_fail():
    parsed = parsers.parse_smartctl(read("smartctl_failing.txt"))
    verdict = diagnostics.RULES[ComponentKind.DISK](parsed.component)
    assert verdict[0] == "DISK_PREDICTIVE_FAIL"


def test_failed_disk_is_failed():
    parsed = parsers.parse_smartctl(read("smartctl_failed.txt"))
    assert parsed.component.telemetry["smart_ok"] == 0
    assert diagnostics.RULES[ComponentKind.DISK](parsed.component)[0] == "DISK_FAILED"


def test_ethtool_crc_and_speed():
    parsed = parsers.parse_ethtool(read("ethtool_stats_dirty.txt"), read("ethtool_link.txt"))
    t = parsed.component.telemetry
    assert t["crc_errors_1h"] == 5874 and t["speed_gbps"] == 10 and t["link_up"] == 1
    assert diagnostics.RULES[ComponentKind.NIC](parsed.component)[0] == "NIC_CRC_ERRORS"


def test_missing_fields_keep_healthy_baseline():
    parsed = parsers.parse_smartctl("nothing useful here")
    assert parsed.found == []
    assert diagnostics.RULES[ComponentKind.DISK](parsed.component) is None

# Tests written by Claude (AI). Idea and direction: Rubaiya. The test names say what they check.
# Rubaiya's note: These tests type the commands so I do not have to remember every flag at 3am.

import pytest

from rackpulse import cli


def run(capsys, *argv):
    code = cli.main([*argv, "--no-color"])
    out = capsys.readouterr()
    return code, out.out, out.err


def test_scenarios_and_faults_listings(capsys):
    assert run(capsys, "scenarios")[1].count("\n") >= 5
    assert "RACK_PDU_FEED_LOST" in run(capsys, "faults")[1]


def test_scan_with_check_scores_perfectly(capsys):
    code, out, _ = run(capsys, "scan", "--scenario", "night-shift", "--seed", "3", "--check")
    assert code == 0
    assert "precision 100%, recall 100%" in out
    assert "\033[" not in out  # --no-color really means no colour


def test_triage_tells_you_where_to_go_first(capsys):
    code, out, _ = run(capsys, "triage", "--scenario", "tor-down")
    assert code == 0
    assert "Go first:" in out and "SEV1" in out


def test_safety_checklist_can_be_saved(capsys, tmp_path):
    target = tmp_path / "check.md"
    code, out, _ = run(capsys, "safety", "nic_link_down", "--markdown", str(target))
    assert code == 0
    assert "Never look into an optic" in out
    assert target.read_text().startswith("### Safety checklist")


def test_rca_for_one_incident_and_for_all(capsys, tmp_path):
    code, out, _ = run(capsys, "rca", "INC-DC01-0001", "--scenario", "hot-aisle")
    assert code == 0 and out.startswith("# RCA INC-DC01-0001")
    code, out, _ = run(capsys, "rca", "--all", "-o", str(tmp_path), "--scenario", "quiet-shift")
    assert code == 0
    assert len(list(tmp_path.glob("INC-*.md"))) == 3


def test_rca_unknown_incident_is_a_friendly_error(capsys):
    code, _, err = run(capsys, "rca", "INC-NOPE")
    assert code == 2
    assert "Open incidents" in err


def test_dashboard_writes_html(capsys, tmp_path):
    target = tmp_path / "d" / "dash.html"
    code, _, _ = run(capsys, "dashboard", "-o", str(target))
    assert code == 0
    html = target.read_text()
    assert html.startswith("<!DOCTYPE html>")
    assert "Rack elevations" in html


def test_unknown_command_exits_with_usage():
    with pytest.raises(SystemExit):
        cli.main(["reboot-everything"])


def test_explain_tells_the_whole_story(capsys):
    code, out, _ = run(capsys, "explain", "psu_input_lost")
    assert code == 0
    for heading in ("What you will see", "What to do", "Why it usually happens"):
        assert heading in out
    assert "rackpulse safety PSU_INPUT_LOST" in out


def test_explain_rack_fault_has_no_symptom_list(capsys):
    _, out, _ = run(capsys, "explain", "RACK_TOR_DOWN")
    assert "whole rack" in out
    assert "What you will see" not in out


def test_scan_json_is_machine_readable(capsys):
    import json

    code, out, _ = run(capsys, "scan", "--scenario", "tor-down", "--json")
    data = json.loads(out)
    assert code == 0 and data[0]["code"] == "RACK_TOR_DOWN"


def test_triage_json_keeps_queue_order(capsys):
    import json

    _, out, _ = run(capsys, "triage", "--json")
    queue = json.loads(out)
    ranks = [int(i["finding"]["severity"][-1]) for i in queue]
    assert ranks == sorted(ranks)
    assert {"id", "sla_state", "seconds_left"} <= set(queue[0])


def test_forecast_command(capsys):
    code, out, _ = run(capsys, "forecast", "--hours", "6")
    assert code == 0 and "breaches at" in out
    _, out, _ = run(capsys, "forecast", "--scenario", "quiet-shift", "--hours", "0.01")
    assert "Nothing breaches" in out


def test_handover_command_prints_and_saves(capsys, tmp_path):
    code, out, _ = run(capsys, "handover")
    assert code == 0 and out.startswith("# Shift hand-over")
    target = tmp_path / "ho.md"
    run(capsys, "handover", "-o", str(target))
    assert "## Already breached" in target.read_text()


FIX = "tests/fixtures/"


def test_check_smart_on_real_output(capsys):
    code, out, _ = run(capsys, "check", "smart", FIX + "smartctl_failing.txt")
    assert code == 1 and "DISK_PREDICTIVE_FAIL" in out
    code, out, _ = run(capsys, "check", "smart", FIX + "smartctl_healthy.txt")
    assert code == 0 and "Looks healthy" in out


def test_check_nic_with_link_file(capsys):
    code, out, _ = run(
        capsys, "check", "nic", FIX + "ethtool_stats_dirty.txt", "--link", FIX + "ethtool_link.txt"
    )
    assert code == 1 and "NIC_CRC_ERRORS" in out


def test_check_rejects_unknown_text(capsys, tmp_path):
    junk = tmp_path / "junk.txt"
    junk.write_text("hello")
    code, out, _ = run(capsys, "check", "smart", str(junk))
    assert code == 2 and "right output" in out


def test_spares_command(capsys):
    code, out, _ = run(capsys, "spares", "--stock", "psu=0,disk=0")
    assert code == 0 and "order one" in out and "cannot be finished tonight" in out
    code, _, err = run(capsys, "spares", "--stock", "disk")
    assert code == 2 and "part=count" in err


def test_replay_command(capsys):
    code, out, _ = run(capsys, "replay", "--hours", "4", "--step", "60")
    assert code == 0 and "nobody fixes anything" in out
    assert out.count("\n  0") + out.count(":00") >= 5
    assert "breached" in out


def test_benchmark_prints_scores_and_lab_progress(capsys, tmp_path):
    proof = tmp_path / "proof.md"
    proof.write_text("| 1 | Open a PC | 2026-12-21 | x | y |\n| 2 | RAM | *not done yet* | | |\n")
    table = tmp_path / "out" / "results.md"
    code, out, _ = run(
        capsys, "benchmark", "--seeds", "2", "--markdown", str(table), "--proof", str(proof)
    )
    assert code == 0
    assert "hot-aisle" in out and "100%" in out
    assert "Planned hands-on labs done, with dated proof: 1 of 2" in out
    assert "| **All** |" in table.read_text()


def test_benchmark_skips_lab_line_without_a_proof_page(capsys, tmp_path):
    code, out, _ = run(capsys, "benchmark", "--seeds", "1", "--proof", str(tmp_path / "nope.md"))
    assert code == 0
    assert "Hands-on labs" not in out

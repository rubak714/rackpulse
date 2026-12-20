# Tests written by Claude (AI). Idea and direction: Rubaiya. The test names say what they check.
# Rubaiya's note: If the benchmark ever claims more than the code can do, these tests should be
# the first to complain.

from rackpulse import benchmark, simulator


def test_every_scenario_is_measured():
    results = benchmark.run_all(seeds=3)
    assert [r.scenario for r in results] == list(simulator.SCENARIOS)
    assert all(r.runs == 3 for r in results)


def test_rules_match_ground_truth_on_many_seeds():
    for r in benchmark.run_all(seeds=10):
        assert r.precision == 1.0, r.scenario
        assert r.recall == 1.0, r.scenario
        assert r.first_up_right == r.runs, r.scenario


def test_correlation_cuts_alarm_noise_on_rack_events():
    result = benchmark.run_scenario("hot-aisle", range(5))
    assert result.raw_alarms > result.incidents
    assert result.noise_reduction > 0.5


def test_quiet_shift_has_nothing_to_fold():
    result = benchmark.run_scenario("quiet-shift", range(5))
    assert result.noise_reduction == 0.0


def test_empty_result_does_not_divide_by_zero():
    empty = benchmark.ScenarioResult("x", 1, 0, 0, 0, 0, 0, 0, 0, (0.1,))
    assert empty.precision == 1.0
    assert empty.recall == 1.0
    assert empty.noise_reduction == 0.0
    assert empty.median_scan_ms == 0.1


def test_markdown_table_has_a_total_row():
    text = benchmark.to_markdown(benchmark.run_all(seeds=2))
    assert "| **All** | **10** |" in text
    assert "Measured with Python" in text


PROOF = """
| # | Exercise | Date | Proof | Entry |
|---|---|---|---|---|
| 1 | Open a PC | 2026-12-21 | ![pc](photos/pc.png) | [entry](entries/01.md) |
| 2 | Reseat RAM | *not done yet* | | |
| 3 | Memtest | *next* | | |
| 4 | Crimp | *planned* | | |
"""


def test_lab_progress_counts_only_dated_rows():
    assert benchmark.lab_progress(PROOF) == (1, 4)


def test_lab_progress_on_the_real_proof_page_is_honest():
    from pathlib import Path

    text = Path(__file__).parent.parent.joinpath("docs/hands-on-lab/proof.md").read_text()
    done, total = benchmark.lab_progress(text)
    assert total == 13
    assert 0 <= done <= total

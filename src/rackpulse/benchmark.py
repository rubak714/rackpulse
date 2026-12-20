# Code written by Claude (AI). Idea and direction: Rubaiya. Each function has a plain-English line.
"""Measure RackPulse instead of just claiming things about it.

Runs every scenario over many seeds and counts what really happened:

* **Accuracy**: precision and recall of the findings against the simulator's
  ground truth.
* **Alarm noise**: how many raw component alarms the hall produced, and how
  many incidents a technician actually had to open after correlation.
* **Right place first**: whether the top of the triage queue is the most
  severe fault the simulator really injected.
* **Speed**: how long it takes to diagnose the whole hall. This one depends on
  the machine, so it is reported with the Python version it ran on.

Every number in docs/results.md comes from this file. Run it yourself:

    rackpulse benchmark --seeds 50
"""

# Rubaiya's note: I wanted numbers I can defend in an interview, not numbers that only look good
# on a slide. Every one of them is counted here.

from __future__ import annotations

import platform
import re
import statistics
import time
from dataclasses import dataclass

from rackpulse import diagnostics, faults, simulator, triage


@dataclass(frozen=True)
class ScenarioResult:
    """The scores for one scenario, added up over many seeds."""

    scenario: str
    runs: int
    injected: int
    raw_alarms: int
    incidents: int
    correct: int
    missed: int
    false_alarms: int
    first_up_right: int
    scan_ms: tuple[float, ...]

    @property
    def precision(self) -> float:
        """Of the incidents we opened, the share that were real faults."""
        found = self.correct + self.false_alarms
        return self.correct / found if found else 1.0

    @property
    def recall(self) -> float:
        """Of the real faults, the share we opened an incident for."""
        truth = self.correct + self.missed
        return self.correct / truth if truth else 1.0

    @property
    def noise_reduction(self) -> float:
        """Share of raw alarms that did not need their own incident."""
        return 1 - self.incidents / self.raw_alarms if self.raw_alarms else 0.0

    @property
    def median_scan_ms(self) -> float:
        """The middle scan time, so one slow run does not skew it."""
        return statistics.median(self.scan_ms)


def _raw_alarm_count(fleet) -> int:
    """Count every part-level alarm before rack correlation folds them together."""
    return sum(len(diagnostics.diagnose_server(s)) for s in fleet.servers())


def run_scenario(name: str, seeds: range) -> ScenarioResult:
    """Build the scenario once per seed, diagnose it, and score it against the truth."""
    injected = raw = incidents = correct = missed = false_alarms = first_right = 0
    times: list[float] = []
    for seed in seeds:
        sc = simulator.build_scenario(name, seed=seed)
        start = time.perf_counter()
        findings = diagnostics.diagnose_fleet(sc.fleet)
        times.append((time.perf_counter() - start) * 1000)
        card = diagnostics.score(findings, sc.injected)
        injected += len(sc.injected)
        raw += _raw_alarm_count(sc.fleet)
        incidents += len(findings)
        correct += len(card.correct)
        missed += len(card.missed)
        false_alarms += len(card.false_alarms)
        queue = triage.triage(triage.open_incidents(findings, sc.now), sc.now)
        worst_truth = min(faults.get(i.code).severity.rank for i in sc.injected)
        if queue and queue[0].finding.severity.rank == worst_truth:
            first_right += 1
    return ScenarioResult(
        name,
        len(seeds),
        injected,
        raw,
        incidents,
        correct,
        missed,
        false_alarms,
        first_right,
        tuple(times),
    )


def run_all(seeds: int = 50) -> list[ScenarioResult]:
    """Run every practice scenario with the same number of seeds."""
    return [run_scenario(name, range(seeds)) for name in simulator.SCENARIOS]


def to_markdown(results: list[ScenarioResult]) -> str:
    """Turn the results into the Markdown table used in docs/results.md."""
    total_raw = sum(r.raw_alarms for r in results)
    total_inc = sum(r.incidents for r in results)
    total_correct = sum(r.correct for r in results)
    total_truth = sum(r.correct + r.missed for r in results)
    total_found = sum(r.correct + r.false_alarms for r in results)
    runs = sum(r.runs for r in results)
    first = sum(r.first_up_right for r in results)
    all_ms = [ms for r in results for ms in r.scan_ms]
    lines = [
        "| Scenario | Runs | Faults injected | Raw alarms | Incidents opened | Noise cut "
        "| Precision | Recall | Right job first | Median scan |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for r in results:
        lines.append(
            f"| `{r.scenario}` | {r.runs} | {r.injected} | {r.raw_alarms} | {r.incidents} "
            f"| {r.noise_reduction:.0%} | {r.precision:.0%} | {r.recall:.0%} "
            f"| {r.first_up_right}/{r.runs} | {r.median_scan_ms:.1f} ms |"
        )
    lines.append(
        f"| **All** | **{runs}** | **{sum(r.injected for r in results)}** | **{total_raw}** "
        f"| **{total_inc}** | **{1 - total_inc / total_raw:.0%}** "
        f"| **{total_correct / total_found:.0%}** | **{total_correct / total_truth:.0%}** "
        f"| **{first}/{runs}** | **{statistics.median(all_ms):.1f} ms** |"
    )
    lines += [
        "",
        f"_Measured with Python {platform.python_version()} on {platform.machine()}. "
        "Counts are exact and the same on every machine; scan times depend on the computer._",
    ]
    return "\n".join(lines)


def lab_progress(proof_markdown: str) -> tuple[int, int]:
    """Count hands-on exercises with real evidence on the proof page.

    A row counts as done only when its date cell holds a real date (YYYY-MM-DD).
    Planned rows say "next" and do not count.
    Returns (done, total). The code cannot fake this number: it only moves
    when a dated row is committed to docs/hands-on-lab/proof.md.
    """
    done = total = 0
    for line in proof_markdown.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 3 or not cells[0].isdigit():
            continue
        total += 1
        if re.match(r"\d{4}-\d{2}-\d{2}", cells[2]):
            done += 1
    return done, total

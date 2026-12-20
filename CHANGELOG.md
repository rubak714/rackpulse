# Changelog

> 💬 **Rubaiya's note:** Writing down what changed is a habit I want to bring to every shift log.

All notable changes to RackPulse are written down here, newest first.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project
uses [semantic versioning](https://semver.org/).

## [Unreleased]

### Added
- `rackpulse spares`: reserve spare parts in triage order, with a `--stock` override.
- A parts section in the shift hand-over.
- `rackpulse replay`: move the clock forward and see which SLAs breach, hour by hour.
- `rackpulse benchmark`: 250 simulated shifts scored against the truth, with alarm noise,
  precision, recall and scan time, plus a count of hands-on labs with dated proof.
- `docs/results.md` and a "By the numbers" section in the README.

## [0.2.0] - 2026-12-17

### Added
- Two slow-failure faults: `OPTIC_DOM_DRIFT` and `BMC_UNRESPONSIVE`, with a BMC on every server.
- `rackpulse explain CODE`: the full story of one fault.
- `rackpulse forecast`: which incidents breach in the next few hours.
- `rackpulse handover`: a shift hand-over report in Markdown.
- `rackpulse check smart|nic FILE`: run the rules on real `smartctl` and `ethtool` output.
- `--json` for `scan` and `triage`.
- A learning journey, an open "how this was built" page, and a hands-on proof page.
- Runbook for an unresponsive BMC, Makefile, Dependabot and a `py.typed` marker.

### Changed
- Bigger, clearer rack view in the dashboard, and a large workflow diagram in the README.
- All docs rewritten in plain words, without contractions or long dashes.
- Default night shift is now seed 253.

## [0.1.0] - 2026-12-17

The first release: a full night shift, from alarm to RCA.

### Added
- Seeded fleet simulator for a two-row, eight-rack, eighty-server hall, with five scenarios.
- Fault catalogue with 15 fault modes, each with symptoms, repair, hazards, five whys,
  fishbone and prevention.
- Diagnostics engine with a component pass and a rack-level correlation pass, scored against
  ground truth.
- SLA clock with respond and resolve timers and at-risk warnings; triage queue and shift summary.
- Safety gate that blocks repairs until every checklist item is acknowledged.
- Blameless RCA reports in Markdown with Mermaid fishbone diagrams.
- Offline one-file HTML dashboard.
- `rackpulse` CLI: `scenarios`, `faults`, `scan`, `triage`, `safety`, `rca`, `dashboard`.
- Runbooks, architecture diagrams, a knowledge base and a hands-on lab log.
- CI on Python 3.10 to 3.13 with lint, format, tests and a night-shift smoke run.

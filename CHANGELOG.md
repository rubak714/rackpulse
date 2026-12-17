# Changelog

All notable changes to RackPulse are written down here, newest first.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project
uses [semantic versioning](https://semver.org/).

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

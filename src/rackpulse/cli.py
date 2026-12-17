"""The ``rackpulse`` command line.

    rackpulse scan --scenario night-shift      # what's broken, and how do we know?
    rackpulse triage                           # what do I walk to first?
    rackpulse safety PSU_FAILED                # what keeps me safe while I fix it?
    rackpulse rca INC-FRA60-0001               # why did it break, really?
    rackpulse dashboard -o out/dashboard.html  # the whole hall on one screen
"""

from __future__ import annotations

import argparse
import sys

from rackpulse import __version__, diagnostics, faults, simulator, triage
from rackpulse.term import Style


def _load(args: argparse.Namespace):
    scenario = simulator.build_scenario(args.scenario, seed=args.seed)
    findings = diagnostics.diagnose_fleet(scenario.fleet)
    incidents = triage.open_incidents(findings, scenario.now, site=scenario.fleet.site)
    return scenario, findings, incidents


def _banner(s: Style, scenario: simulator.Scenario) -> None:
    fleet = scenario.fleet
    print(s(f"RackPulse {__version__}", "bold", "orange"), s("·", "dim"),
          f"{fleet.site}", s("·", "dim"),
          f"{len(fleet.racks)} racks, {fleet.server_count} servers", s("·", "dim"),
          f"scenario {s(scenario.name, 'cyan')} (seed {scenario.seed})", s("·", "dim"),
          f"{scenario.now:%Y-%m-%d %H:%M}")
    print()


# ----------------------------------------------------------------------- commands


def cmd_scenarios(args: argparse.Namespace, s: Style) -> int:
    for name, blurb in simulator.SCENARIOS.items():
        print(f"  {s(name.ljust(12), 'bold', 'cyan')} {blurb}")
    return 0


def cmd_faults(args: argparse.Namespace, s: Style) -> int:
    for code, fault in sorted(faults.CATALOG.items(), key=lambda kv: kv[1].severity.rank):
        scope = fault.kind.value if fault.kind else "rack"
        print(f"  {s.severity(fault.severity.value)}  {s(code.ljust(24), 'bold')} "
              f"{s(scope.ljust(5), 'dim')} {fault.title}")
    return 0


# ------------------------------------------------------------------------ parser


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="rackpulse",
        description="Diagnose, triage, fix safely and learn why: a DCO toolkit.",
    )
    parser.add_argument("--version", action="version", version=f"rackpulse {__version__}")
    parser.add_argument("--no-color", action="store_true", help="plain output, no ANSI colours")
    sub = parser.add_subparsers(dest="command", required=True)

    def scenario_args(p: argparse.ArgumentParser) -> argparse.ArgumentParser:
        p.add_argument("--scenario", default="night-shift", choices=list(simulator.SCENARIOS))
        p.add_argument("--seed", type=int, default=7, help="same seed, same broken parts")
        return p

    sub.add_parser("scenarios", help="list practice scenarios").set_defaults(fn=cmd_scenarios)
    sub.add_parser("faults", help="list the fault catalogue").set_defaults(fn=cmd_faults)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    style = Style(enabled=False if args.no_color else None)
    return args.fn(args, style)


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())

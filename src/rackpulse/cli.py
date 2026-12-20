# Code written by Claude (AI). Idea and direction: Rubaiya. Each function has a plain-English line.
"""The ``rackpulse`` command line.

rackpulse scan --scenario night-shift      # what is broken, and how do we know?
rackpulse triage                           # where do I go first?
rackpulse safety PSU_FAILED                # what keeps me safe while I fix it?
rackpulse rca INC-DC01-0001               # why did it break?
rackpulse dashboard -o out/dashboard.html  # the whole hall on one screen
"""

# Rubaiya's note: Every command here is one I practise typing. If I can explain the output out
# loud, I understand the module behind it.

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from rackpulse import (
    __version__,
    benchmark,
    dashboard,
    diagnostics,
    faults,
    handover,
    parsers,
    rca,
    simulator,
    spares,
    triage,
)
from rackpulse.safety import SafetyGate
from rackpulse.sla import humanize
from rackpulse.term import STATE_STYLE, Style, bar


def _load(args: argparse.Namespace):
    """Build the chosen scenario, diagnose it and open incidents. Most commands start here."""
    scenario = simulator.build_scenario(args.scenario, seed=args.seed)
    findings = diagnostics.diagnose_fleet(scenario.fleet)
    incidents = triage.open_incidents(findings, scenario.now, site=scenario.fleet.site)
    return scenario, findings, incidents


def _banner(s: Style, scenario: simulator.Scenario) -> None:
    """Print the one-line header: version, site, racks, servers and the time."""
    fleet = scenario.fleet
    print(
        s(f"RackPulse {__version__}", "bold", "orange"),
        s("·", "dim"),
        f"{fleet.site}",
        s("·", "dim"),
        f"{len(fleet.racks)} racks, {fleet.server_count} servers",
        s("·", "dim"),
        f"scenario {s(scenario.name, 'cyan')} (seed {scenario.seed})",
        s("·", "dim"),
        f"{scenario.now:%Y-%m-%d %H:%M}",
    )
    print()


# ----------------------------------------------------------------------- commands


def cmd_scenarios(args: argparse.Namespace, s: Style) -> int:
    """rackpulse scenarios: list the practice scenarios."""
    for name, blurb in simulator.SCENARIOS.items():
        print(f"  {s(name.ljust(12), 'bold', 'cyan')} {blurb}")
    return 0


def cmd_faults(args: argparse.Namespace, s: Style) -> int:
    """rackpulse faults: list every fault the tool knows, worst first."""
    for code, fault in sorted(faults.CATALOG.items(), key=lambda kv: kv[1].severity.rank):
        scope = fault.kind.value if fault.kind else "rack"
        print(
            f"  {s.severity(fault.severity.value)}  {s(code.ljust(24), 'bold')} "
            f"{s(scope.ljust(5), 'dim')} {fault.title}"
        )
    return 0


def cmd_scan(args: argparse.Namespace, s: Style) -> int:
    """rackpulse scan: print what is broken, and with --check, score it."""
    scenario, findings, _ = _load(args)
    if args.json:
        print(json.dumps([f.to_dict() for f in findings], indent=2))
        return 0
    _banner(s, scenario)
    if not findings:
        print(s("✔ Every part in the hall is healthy.", "green", "bold"))
        return 0
    print(s(f"{len(findings)} finding(s), most urgent first", "bold"))
    print()
    for f in findings:
        print(
            f"{s.severity(f.severity.value)}  {s(f.code, 'bold')}  {s(f.target, 'cyan')}  "
            f"{s(f'{f.confidence:.0%} confident', 'dim')}"
        )
        print(f"      {f.fault.title}")
        for line in f.evidence:
            print(s(f"      • {line}", "dim"))
        if f.related:
            print(s(f"      • folded {len(f.related)} component alarms into this one", "dim"))
        print()
    if args.check:
        card = diagnostics.score(findings, scenario.injected)
        print(
            s("Check against ground truth:", "bold"),
            f"precision {card.precision:.0%}, recall {card.recall:.0%}",
        )
        for miss in card.missed:
            print(s(f"  missed: {miss}", "red"))
        for fa in card.false_alarms:
            print(s(f"  false alarm: {fa}", "yellow"))
    return 0


def cmd_triage(args: argparse.Namespace, s: Style) -> int:
    """rackpulse triage: print the incident queue in the order to work it."""
    scenario, _, incidents = _load(args)
    now = scenario.now
    if args.json:
        queue = triage.triage(incidents, now)
        print(json.dumps([i.to_dict(now) for i in queue], indent=2))
        return 0
    _banner(s, scenario)
    summary = triage.summarize(incidents, now)
    print(s(summary.headline(), "bold"))
    print()
    queue = triage.triage(incidents, now)
    header = f"  {'#':>2}  {'INCIDENT':<15} {'SEV':<5} {'SLA':<9} {'LEFT':>8}  {'':12}  TARGET"
    print(s(header, "dim"))
    for n, inc in enumerate(queue, start=1):
        clock = inc.clock(now)
        print(
            f"  {n:>2}  {inc.id:<15} {s.severity(inc.finding.severity.value)}  "
            f"{s.state(clock.state.value.ljust(9))} {humanize(clock.time_left):>8}  "
            f"{s(bar(clock.fraction_left), STATE_STYLE.get(clock.state.value, 'dim'))}  "
            f"{inc.finding.target}"
        )
    if summary.first_up:
        first = summary.first_up
        print()
        print(s("Go first:", "bold", "orange"), f"{first.id} at {first.finding.target}")
        print(f"  {first.finding.fault.repair[0]}")
        print(s(f"  Safety checklist: rackpulse safety {first.finding.code}", "dim"))
    return 0


def cmd_safety(args: argparse.Namespace, s: Style) -> int:
    """rackpulse safety CODE: print the safety checklist for one fault."""
    gate = SafetyGate.for_fault(args.code)
    fault = faults.get(args.code)
    print(s(f"Safety checklist · {fault.code}", "bold", "orange"))
    print(f"{fault.title}")
    print()
    for hazard in gate.hazards:
        print(f"  {s('⚠', 'yellow')}  {s(hazard.title, 'bold')}")
    print()
    for n, item in enumerate(gate.items, start=1):
        tag = s(f" [{item.hazard}]", "dim") if item.hazard else ""
        print(f"  {n:>2}. [ ] {item.text}{tag}")
    print()
    if args.markdown:
        Path(args.markdown).parent.mkdir(parents=True, exist_ok=True)
        Path(args.markdown).write_text(gate.to_markdown(), encoding="utf-8")
        print(s(f"Saved a printable copy to {args.markdown}", "green"))
    print(s("Every box ticked? Then, and only then, start the repair:", "dim"))
    for n, step in enumerate(fault.repair, start=1):
        print(s(f"  {n}. {step}", "dim"))
    return 0


def cmd_rca(args: argparse.Namespace, s: Style) -> int:
    """rackpulse rca: write a root cause analysis for one or all incidents."""
    scenario, _, incidents = _load(args)
    if args.all:
        chosen = incidents
    else:
        wanted = (args.incident or "").upper()
        chosen = [i for i in incidents if i.id == wanted]
        if not chosen:
            ids = ", ".join(i.id for i in incidents) or "none"
            print(
                s(f"No incident {args.incident!r} in this scenario. Open incidents: {ids}", "red"),
                file=sys.stderr,
            )
            return 2
    for inc in chosen:
        report = rca.build_report(inc, scenario.now)
        if args.out:
            out_dir = Path(args.out)
            out_dir.mkdir(parents=True, exist_ok=True)
            path = out_dir / f"{inc.id}.md"
            path.write_text(report, encoding="utf-8")
            print(s("✔", "green"), f"wrote {path}")
        else:
            print(report)
    return 0


def cmd_dashboard(args: argparse.Namespace, s: Style) -> int:
    """rackpulse dashboard: save the whole hall as one HTML page."""
    scenario, findings, incidents = _load(args)
    html = dashboard.render(scenario.fleet, findings, incidents, scenario.now, scenario.name)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding="utf-8")
    print(s("✔", "green"), f"dashboard written to {out}  (open it in any browser)")
    return 0


def cmd_explain(args: argparse.Namespace, s: Style) -> int:
    """rackpulse explain CODE: symptoms, repair steps and the five whys for one fault."""
    fault = faults.get(args.code)
    scope = fault.kind.value if fault.kind else "whole rack"
    print(s(f"{fault.code}", "bold", "orange"), s(f"· {fault.severity.value} · {scope}", "dim"))
    print(fault.title)
    if fault.symptoms:
        print()
        print(s("What you will see", "bold"))
        for key, value in fault.symptoms.items():
            print(f"  • {key} = {value:g}")
    print()
    print(s("What to do", "bold"))
    for n, step in enumerate(fault.repair, start=1):
        print(f"  {n}. {step}")
    print()
    print(s("Why it usually happens", "bold"))
    for n, why in enumerate(fault.five_whys, start=1):
        print(f"  {n}. {why}")
    print()
    print(s("How to stop it happening again", "bold"))
    for item in fault.prevention:
        print(f"  • {item}")
    print()
    print(s(f"Hazards: {', '.join(fault.hazards)}  →  rackpulse safety {fault.code}", "dim"))
    return 0


def cmd_forecast(args: argparse.Namespace, s: Style) -> int:
    """rackpulse forecast: which incidents will break their SLA soon if nobody acts."""
    scenario, _, incidents = _load(args)
    _banner(s, scenario)
    soon = triage.forecast(incidents, scenario.now, args.hours)
    if not soon:
        print(s(f"Nothing breaches in the next {args.hours:g}h. Good start.", "green", "bold"))
        return 0
    print(
        s(f"{len(soon)} incident(s) will breach in the next {args.hours:g}h if untouched:", "bold")
    )
    print()
    for inc in soon:
        clock = inc.clock(scenario.now)
        print(
            f"  {s.severity(inc.finding.severity.value)}  {inc.id}  "
            f"breaches at {clock.resolve_deadline:%H:%M} ({humanize(clock.time_left)} left)  "
            f"{inc.finding.target}"
        )
    return 0


def cmd_handover(args: argparse.Namespace, s: Style) -> int:
    """rackpulse handover: write the shift hand-over report."""
    scenario, _, incidents = _load(args)
    report = handover.build_handover(
        incidents, scenario.now, site=scenario.fleet.site, horizon_hours=args.hours
    )
    if args.out:
        out = Path(args.out)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(report, encoding="utf-8")
        print(s("✔", "green"), f"hand-over written to {out}")
    else:
        print(report)
    return 0


def cmd_check(args: argparse.Namespace, s: Style) -> int:
    """rackpulse check: run the rules on real smartctl or ethtool output from a file."""
    text = Path(args.file).read_text(encoding="utf-8", errors="replace")
    if args.tool == "smart":
        parsed = parsers.parse_smartctl(text, slot=Path(args.file).stem)
    else:
        link = Path(args.link).read_text(encoding="utf-8") if args.link else ""
        parsed = parsers.parse_ethtool(text, link, slot=Path(args.file).stem)
    if not parsed.found:
        print(s("Could not find any fields I know in that file. Is it the right output?", "red"))
        return 2
    print(s(f"Read {len(parsed.found)} field(s): {', '.join(parsed.found)}", "dim"))
    verdict = diagnostics.RULES[parsed.component.kind](parsed.component)
    if verdict is None:
        print(s("✔ Looks healthy against RackPulse thresholds.", "green", "bold"))
        return 0
    code, confidence, evidence = verdict
    fault = faults.get(code)
    sure = s(f"{confidence:.0%} confident", "dim")
    print(f"{s.severity(fault.severity.value)}  {s(code, 'bold')}  {sure}")
    print(f"      {fault.title}")
    for line in evidence:
        print(s(f"      • {line}", "dim"))
    print(s(f"Next: rackpulse explain {code}", "dim"))
    return 1


def cmd_spares(args: argparse.Namespace, s: Style) -> int:
    """rackpulse spares: reserve a spare part for each job, most urgent job first."""
    try:
        stock = spares.parse_stock(args.stock or "")
    except ValueError as err:
        print(s(str(err), "red"), file=sys.stderr)
        return 2
    scenario, _, incidents = _load(args)
    _banner(s, scenario)
    plans = spares.plan_parts(incidents, scenario.now, stock)
    style = {"reserved": "green", "not needed": "dim", "out of stock": "red"}
    for plan in plans:
        inc = plan.incident
        print(
            f"  {s.severity(inc.finding.severity.value)}  {inc.id}  "
            f"{inc.finding.target:<24} {s(plan.note, style[plan.status.value])}"
        )
    missing = [p for p in plans if p.status is spares.PartStatus.OUT_OF_STOCK]
    print()
    if missing:
        print(s(f"{len(missing)} job(s) cannot be finished tonight without new parts.", "bold"))
    else:
        print(s("Every job that needs a part has one. Nice shelf.", "green", "bold"))
    return 0


def cmd_replay(args: argparse.Namespace, s: Style) -> int:
    """rackpulse replay: move the clock forward hour by hour and watch SLAs breach."""
    scenario, _, incidents = _load(args)
    _banner(s, scenario)
    snaps = triage.replay(incidents, scenario.now, args.hours, args.step)
    print(s("What happens if nobody fixes anything:", "bold"))
    print()
    print(s(f"  {'TIME':<6} {'ON TRACK':>8} {'AT RISK':>8} {'BREACHED':>9}  ", "dim"))
    for snap in snaps:
        ok = snap.by_state.get("on-track", 0)
        risk = snap.by_state.get("at-risk", 0)
        red = snap.by_state.get("breached", 0)
        bar_text = s("█" * red, "red") + s("█" * risk, "orange") + s("█" * ok, "green")
        line = f"  {snap.at:%H:%M}  {ok:>8} {risk:>8} {red:>9}   {bar_text}"
        if snap.newly_breached:
            line += s(f"  ← {', '.join(snap.newly_breached)} breached", "red")
        print(line)
    return 0


def cmd_benchmark(args: argparse.Namespace, s: Style) -> int:
    """rackpulse benchmark: score the tool on many shifts and count planned labs done."""
    results = benchmark.run_all(args.seeds)
    table = benchmark.to_markdown(results)
    if args.markdown:
        Path(args.markdown).parent.mkdir(parents=True, exist_ok=True)
        Path(args.markdown).write_text(table + "\n", encoding="utf-8")
        print(s(f"Saved {args.markdown}", "green"))
    print(s(f"Every scenario, seeds 0 to {args.seeds - 1}, scored against the truth:", "bold"))
    print()
    print(f"  {'SCENARIO':<12} {'RAW':>5} {'INC':>5} {'NOISE CUT':>9} {'PREC':>5} {'RECALL':>6}")
    for r in results:
        print(
            f"  {r.scenario:<12} {r.raw_alarms:>5} {r.incidents:>5} {r.noise_reduction:>9.0%} "
            f"{r.precision:>5.0%} {r.recall:>6.0%}"
        )
    proof = Path(args.proof)
    if proof.exists():
        done, total = benchmark.lab_progress(proof.read_text(encoding="utf-8"))
        print()
        print(s(f"Planned hands-on labs done, with dated proof: {done} of {total}", "bold"))
    return 0


# ------------------------------------------------------------------------ parser


def build_parser() -> argparse.ArgumentParser:
    """Describe every command and option, so argparse can read what you typed."""
    parser = argparse.ArgumentParser(
        prog="rackpulse",
        description="Diagnose, triage, fix safely and learn why: a DCO toolkit.",
    )
    parser.add_argument("--version", action="version", version=f"rackpulse {__version__}")
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--no-color", action="store_true", help="plain output, no ANSI colours")
    sub = parser.add_subparsers(dest="command", required=True)

    def command(name: str, help: str) -> argparse.ArgumentParser:
        # Every command understands --no-color, wherever you type it.
        """Add one command, and give it --no-color too."""
        return sub.add_parser(name, help=help, parents=[common])

    def scenario_args(p: argparse.ArgumentParser) -> argparse.ArgumentParser:
        """Add the --scenario and --seed options that most commands share."""
        p.add_argument("--scenario", default="night-shift", choices=list(simulator.SCENARIOS))
        p.add_argument("--seed", type=int, default=253, help="same seed, same broken parts")
        return p

    command("scenarios", "list practice scenarios").set_defaults(fn=cmd_scenarios)
    command("faults", "list the fault catalogue").set_defaults(fn=cmd_faults)
    scan = scenario_args(command("scan", "diagnose every part in the hall"))
    scan.add_argument("--check", action="store_true", help="score against the ground truth")
    scan.add_argument("--json", action="store_true", help="print findings as JSON")
    scan.set_defaults(fn=cmd_scan)
    tri = scenario_args(command("triage", "the incident queue, in the order to work it"))
    tri.add_argument("--json", action="store_true", help="print the queue as JSON")
    tri.set_defaults(fn=cmd_triage)
    safety = command("safety", "the safety checklist for a fault code")
    safety.add_argument("code", type=str.upper, choices=sorted(faults.CATALOG), metavar="CODE")
    safety.add_argument("--markdown", metavar="FILE", help="also save it as a Markdown checklist")
    safety.set_defaults(fn=cmd_safety)
    rca_cmd = scenario_args(command("rca", "write a root cause analysis report"))
    rca_cmd.add_argument("incident", nargs="?", help="incident id, e.g. INC-DC01-0001")
    rca_cmd.add_argument("--all", action="store_true", help="one report per open incident")
    rca_cmd.add_argument("-o", "--out", metavar="DIR", help="write reports into DIR")
    rca_cmd.set_defaults(fn=cmd_rca)
    dash = scenario_args(command("dashboard", "render the hall as a one-file HTML dashboard"))
    dash.add_argument("-o", "--out", default="out/dashboard.html", metavar="FILE")
    dash.set_defaults(fn=cmd_dashboard)
    explain = command("explain", "the full story of one fault: symptoms, repair, whys")
    explain.add_argument("code", type=str.upper, choices=sorted(faults.CATALOG), metavar="CODE")
    explain.set_defaults(fn=cmd_explain)
    fc = scenario_args(command("forecast", "what breaches next if nobody acts"))
    fc.add_argument("--hours", type=float, default=4, help="how far ahead to look (default 4)")
    fc.set_defaults(fn=cmd_forecast)
    ho = scenario_args(command("handover", "write the shift hand-over report"))
    ho.add_argument("--hours", type=float, default=4, help="breach look-ahead (default 4)")
    ho.add_argument("-o", "--out", metavar="FILE", help="write it to FILE instead of printing")
    ho.set_defaults(fn=cmd_handover)
    chk = command("check", "run the rules on real smartctl or ethtool output")
    chk.add_argument("tool", choices=["smart", "nic"], help="smart: smartctl -a, nic: ethtool -S")
    chk.add_argument("file", help="saved command output")
    chk.add_argument("--link", metavar="FILE", help="for nic: saved plain 'ethtool eth0' output")
    chk.set_defaults(fn=cmd_check)
    sp = scenario_args(command("spares", "reserve spare parts for the queue, most urgent first"))
    sp.add_argument("--stock", metavar="PART=N,...", help="override the shelf, e.g. disk=0,psu=2")
    sp.set_defaults(fn=cmd_spares)
    rp = scenario_args(command("replay", "move the clock forward and watch SLAs breach"))
    rp.add_argument("--hours", type=float, default=8, help="how far to replay (default 8)")
    rp.add_argument("--step", type=int, default=60, help="minutes per step (default 60)")
    rp.set_defaults(fn=cmd_replay)
    bm = command("benchmark", "measure accuracy and alarm noise over many seeds")
    bm.add_argument("--seeds", type=int, default=50, help="seeds per scenario (default 50)")
    bm.add_argument("--markdown", metavar="FILE", help="also save the results table")
    bm.add_argument("--proof", default="docs/hands-on-lab/proof.md", metavar="FILE")
    bm.set_defaults(fn=cmd_benchmark)
    return parser


def main(argv: list[str] | None = None) -> int:
    """Entry point: read the command line, pick colours, and run the chosen command."""
    args = build_parser().parse_args(argv)
    style = Style(enabled=False if args.no_color else None)
    return args.fn(args, style)


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())

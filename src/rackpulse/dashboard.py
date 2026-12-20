# Code written by Claude (AI). Idea and direction: Rubaiya. Each function has a plain-English line.
"""A one-file HTML dashboard: the whole data hall on one screen.

No build step, no framework, no CDN. Open the file in any browser, even
offline, and you get:

* a headline and four numbers that show how the night is going,
* rack views where every server is a slot with a colour and an icon (so colour
  is never the only clue),
* the incident queue with SLA bars, in the order to work it.
"""

# Rubaiya's note: One HTML file, no internet needed. I picture it on a laptop on a crash cart,
# which I have not pushed yet but really want to.

from __future__ import annotations

from datetime import datetime
from html import escape

from rackpulse import __version__
from rackpulse.diagnostics import Finding
from rackpulse.models import Fleet, Health, Rack, Server
from rackpulse.sla import humanize
from rackpulse.triage import Incident, summarize, triage

# Status colours: reserved for state, always paired with an icon and a label.
STATUS = {
    "ok": ("#0aac23", "✓", "Healthy"),
    "degraded": ("#fbb315", "!", "Degraded"),
    "failed": ("#dc3c3d", "✕", "Failed"),
}
SLA_COLOUR = {
    "on-track": "#0aac23",
    "at-risk": "#f18a59",
    "breached": "#dc3c3d",
    "met": "#0aac23",
}

CSS = """
:root { --bg:#0f1720; --panel:#17212c; --ink:#eef2f6; --muted:#9aa8b6; --line:#2a3644;
        --accent:#ff9900; }
* { box-sizing: border-box; }
body { margin:0; background:var(--bg); color:var(--ink);
       font:14px/1.45 system-ui, -apple-system, "Segoe UI", Roboto, sans-serif; }
header { padding:28px 32px 8px; }
h1 { margin:0; font-size:22px; letter-spacing:.2px; }
h1 span { color:var(--accent); }
.sub { color:var(--muted); margin-top:4px; }
.headline { font-size:18px; margin:18px 0 0; }
main { padding:8px 32px 40px; display:grid; gap:24px; }
.kpis { display:grid; grid-template-columns:repeat(4, minmax(140px, 1fr)); gap:12px; }
.kpi { background:var(--panel); border:1px solid var(--line); border-radius:10px; padding:14px 16px; }
.kpi b { display:block; font-size:28px; font-variant-numeric:tabular-nums; }
.kpi small { color:var(--muted); }
section { background:var(--panel); border:1px solid var(--line); border-radius:12px; padding:18px 20px; }
section h2 { margin:0 0 14px; font-size:15px; color:var(--muted); font-weight:600;
             text-transform:uppercase; letter-spacing:.8px; }
.row { display:grid; grid-template-columns:64px repeat(4, minmax(170px, 1fr)); gap:16px;
       margin-bottom:20px; align-items:stretch; }
.row-label { color:var(--muted); font-weight:700; align-self:center; font-size:13px;
             writing-mode:vertical-rl; transform:rotate(180deg); letter-spacing:2px;
             text-align:center; justify-self:center; }
.rack { border:2px solid #34455a; border-radius:12px; padding:10px 10px 12px;
        background:linear-gradient(180deg, #1a2532 0%, #10171f 100%);
        box-shadow:inset 0 1px 0 rgba(255,255,255,.05), 0 6px 18px rgba(0,0,0,.35); }
.rack.alert { border-color:#dc3c3d; box-shadow:0 0 0 4px rgba(220,60,61,.20), 0 6px 18px rgba(0,0,0,.35); }
.rack h3 { margin:0 0 8px; font-size:15px; display:flex; justify-content:space-between;
           align-items:center; letter-spacing:.5px; }
.pill { font-size:11px; font-weight:700; padding:2px 8px; border-radius:20px; color:#0b0b0b; }
.tor { height:22px; border-radius:5px; margin-bottom:6px; font-size:11px; line-height:22px;
       text-align:center; color:#0b0b0b; font-weight:800; letter-spacing:.4px; }
.slot { height:24px; border-radius:5px; margin-top:4px; font-size:11.5px; line-height:24px;
        padding:0 8px; display:flex; gap:8px; align-items:center; color:#0b0b0b;
        font-weight:600; cursor:default; border:1px solid rgba(255,255,255,.04); }
.slot .u { font-variant-numeric:tabular-nums; min-width:28px; }
.slot .what { flex:1; overflow:hidden; white-space:nowrap; text-overflow:ellipsis; font-size:10.5px;
              font-weight:700; }
.slot .led { width:7px; height:7px; border-radius:50%; background:#0aac23; box-shadow:0 0 6px #0aac23; }
.slot.ok { background:#15241d; color:#cfe8d5; }
.slot.degraded { background:#fbb315; }
.slot.degraded .led { background:#0b0b0b; box-shadow:none; }
.slot.failed { background:#dc3c3d; color:#fff; }
.slot.failed .led { background:#fff; box-shadow:0 0 6px #fff; }
.slot:hover { outline:2px solid #ff9900; }
.legend { display:flex; gap:18px; color:var(--muted); font-size:12px; margin-top:4px; }
.legend i { display:inline-block; width:12px; height:12px; border-radius:3px; margin-right:6px;
            vertical-align:-2px; }
table { width:100%; border-collapse:collapse; font-variant-numeric:tabular-nums; }
th, td { text-align:left; padding:8px 10px; border-bottom:1px solid var(--line); vertical-align:top; }
th { color:var(--muted); font-weight:600; font-size:12px; }
.sev { font-weight:700; padding:1px 8px; border-radius:20px; font-size:12px; border:1px solid; }
.SEV1 { color:#ff6b6b; border-color:#ff6b6b; } .SEV2 { color:#f18a59; border-color:#f18a59; }
.SEV3 { color:#fbb315; border-color:#fbb315; } .SEV4 { color:#8fb4ff; border-color:#8fb4ff; }
.bar { width:120px; height:8px; background:#2a3644; border-radius:4px; overflow:hidden; margin-top:6px; }
.bar > span { display:block; height:100%; border-radius:4px; }
.muted { color:var(--muted); }
.nw { white-space:nowrap; }
footer { color:var(--muted); padding:0 32px 32px; font-size:12px; }
#tip { position:fixed; pointer-events:none; background:#0b0f14; border:1px solid var(--line);
       border-radius:8px; padding:8px 10px; font-size:12px; max-width:320px; display:none;
       white-space:pre-line; z-index:10; }
"""

TOOLTIP_JS = """
const tip = document.getElementById('tip');
document.querySelectorAll('[data-tip]').forEach(el => {
  el.addEventListener('mousemove', e => {
    tip.textContent = el.dataset.tip; tip.style.display = 'block';
    tip.style.left = (e.clientX + 14) + 'px'; tip.style.top = (e.clientY + 14) + 'px';
  });
  el.addEventListener('mouseleave', () => { tip.style.display = 'none'; });
});
"""


def _issues_by_host(findings: list[Finding]) -> dict[str, list[str]]:
    """Group the findings by server name, for the hover text on each server."""
    out: dict[str, list[str]] = {}
    for f in findings:
        if f.hostname:
            out.setdefault(f.hostname, []).append(f"{f.slot}: {f.code}")
        for target in f.related:
            host, _, slot = target.partition("/")
            out.setdefault(host, []).append(f"{slot}: part of {f.code} (rack-level)")
    return out


def _slot(server: Server, issues: list[str]) -> str:
    """Draw one server in the rack picture, with its health colour and hover text."""
    health = server.health.value
    _, icon, label = STATUS[health]
    tip = f"{server.hostname} · U{server.u_position:02d}\n{label} · inlet {server.inlet_temp_c}°C"
    if issues:
        tip += "\n" + "\n".join(issues)
    what = issues[0].split(" (")[0].replace(": ", " · ") if issues else ""
    return (
        f'<div class="slot {health}" data-tip="{escape(tip)}">'
        f'<span class="led"></span><span class="u">U{server.u_position:02d}</span>'
        f'<span class="what">{escape(what)}</span><span>{icon}</span></div>'
    )


def _rack(rack: Rack, issues: dict[str, list[str]], rack_alerts: set[str]) -> str:
    """Draw one rack: its servers, its switch state and any rack-wide alert."""
    tor_state = (
        "failed"
        if rack.tor_uplinks_up == 0
        else ("degraded" if rack.tor_uplinks_up < rack.tor_uplinks_total else "ok")
    )
    colour, icon, _ = STATUS[tor_state]
    alert = " alert" if rack.rack_id in rack_alerts else ""
    tor_tip = f"Top-of-rack switch · uplinks {rack.tor_uplinks_up}/{rack.tor_uplinks_total}"
    # Servers are drawn top-down, highest U first, like a real rack elevation.
    slots = "".join(
        _slot(s, issues.get(s.hostname, []))
        for s in sorted(rack.servers, key=lambda s: -s.u_position)
    )
    return (
        f'<div class="rack{alert}"><h3><span>{escape(rack.rack_id)}</span>'
        f'<span class="pill" style="background:{STATUS[rack.health.value][0]}">'
        f"{STATUS[rack.health.value][1]} {STATUS[rack.health.value][2]}</span></h3>"
        f'<div class="tor" style="background:{colour}" data-tip="{escape(tor_tip)}">'
        f"ToR {icon}</div>{slots}</div>"
    )


def _incident_rows(queue: list[Incident], now: datetime) -> str:
    """Build the table rows of the incident queue, with an SLA bar for each."""
    rows = []
    for n, inc in enumerate(queue, start=1):
        clock = inc.clock(now)
        f = inc.finding
        pct = round(clock.fraction_left * 100)
        state = clock.state.value
        evidence = escape("; ".join(f.evidence))
        rows.append(
            "<tr>"
            f"<td>{n}</td>"
            f"<td class='nw'><b>{inc.id}</b><div class='muted'>{inc.opened_at:%H:%M} detected</div></td>"
            f"<td><span class='sev {f.severity.value}'>{f.severity.value}</span></td>"
            f"<td>{escape(f.fault.title)}<div class='muted'>{evidence}</div></td>"
            f"<td class='nw'>{escape(f.target)}</td>"
            f"<td class='nw' data-tip='{pct}% of the resolve window left'><b>{state}</b> · "
            f"{humanize(clock.time_left)}<div class='bar'><span style='width:{pct}%;"
            f"background:{SLA_COLOUR[state]}'></span></div></td>"
            "</tr>"
        )
    return "\n".join(rows)


def render(
    fleet: Fleet,
    findings: list[Finding],
    incidents: list[Incident],
    now: datetime,
    scenario_name: str = "",
) -> str:
    """Put the whole page together: summary, racks and queue, in one HTML file."""
    summary = summarize(incidents, now)
    queue = triage(incidents, now)
    issues = _issues_by_host(findings)
    rack_alerts = {f.rack_id for f in findings if f.is_rack_level}
    servers = list(fleet.servers())
    healthy = sum(1 for s in servers if s.health is Health.OK)
    breached = summary.by_state.get("breached", 0) + summary.by_state.get("at-risk", 0)

    rows_html = []
    for row in sorted({r.row for r in fleet.racks}):
        racks = "".join(_rack(r, issues, rack_alerts) for r in fleet.racks if r.row == row)
        rows_html.append(f'<div class="row"><div class="row-label">Row {row}</div>{racks}</div>')

    legend = "".join(
        f"<span><i style='background:{c}'></i>{icon} {label}</span>"
        for c, icon, label in STATUS.values()
    )
    kpis = [
        (f"{healthy}/{len(servers)}", "servers healthy"),
        (str(summary.total), "open incidents"),
        (str(summary.by_severity.get("SEV1", 0)), "SEV1 right now"),
        (str(breached), "breached or at risk"),
    ]
    kpi_html = "".join(f"<div class='kpi'><b>{v}</b><small>{k}</small></div>" for v, k in kpis)
    scenario = f" · scenario <b>{escape(scenario_name)}</b>" if scenario_name else ""

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>RackPulse · {escape(fleet.site)}</title>
<style>{CSS}</style>
</head>
<body>
<header>
  <h1><span>RackPulse</span> · {escape(fleet.site)} data hall</h1>
  <div class="sub">{now:%A %d %B %Y, %H:%M}{scenario} · {len(fleet.racks)} racks,
    {len(servers)} servers</div>
  <p class="headline">{escape(summary.headline())}</p>
</header>
<main>
  <div class="kpis">{kpi_html}</div>
  <section>
    <h2>Rack elevations</h2>
    {"".join(rows_html)}
    <div class="legend">{legend}<span>Red border = rack-level incident</span></div>
  </section>
  <section>
    <h2>Incident queue · work top to bottom</h2>
    <table>
      <thead><tr><th>#</th><th>Incident</th><th>Sev</th><th>What and why</th>
        <th>Where</th><th>SLA</th></tr></thead>
      <tbody>
{_incident_rows(queue, now) or '<tr><td colspan="6">Nothing open. Lovely.</td></tr>'}
      </tbody>
    </table>
  </section>
</main>
<footer>Generated by RackPulse {__version__} · simulated data for training and portfolio use ·
  safety first, always.</footer>
<div id="tip"></div>
<script>{TOOLTIP_JS}</script>
</body>
</html>
"""

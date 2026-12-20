<div align="center">

<img src="docs/assets/logo.svg" alt="RackPulse" width="560">

### Keep a finger on the pulse of every rack.

**A Data Center Operations toolkit I built to practise the real job:** simulate a hall full of
servers, find hardware and network faults from the raw numbers, sort them by SLA, repair
them safely, and write the root cause analysis so the same thing does not break twice.

[![CI](https://github.com/rubak714/rackpulse/actions/workflows/ci.yml/badge.svg)](https://github.com/rubak714/rackpulse/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.10%20%E2%86%92%203.13-3776AB?logo=python&logoColor=white)
![Dependencies](https://img.shields.io/badge/runtime%20dependencies-0-0aac23)
![Tests](https://img.shields.io/badge/tests-240%2B%20passing-0aac23)
![Coverage](https://img.shields.io/badge/coverage-99%25-0aac23)
[![License: MIT](https://img.shields.io/badge/license-MIT-ff9900)](LICENSE)

[Quick start](#-quick-start-60-seconds) ·
[What it does](#-what-it-does) ·
[By the numbers](#-by-the-numbers) ·
[My own runs](#-my-own-runs) ·
[What would I do if...?](docs/what-would-i-do.md) ·
[Try the scenarios](#-practice-mode-can-you-beat-the-engine) ·
[How it works](docs/architecture.md) ·
[Runbooks](docs/runbooks/README.md) ·
[Safety](docs/safety-culture.md)

</div>

---

## 👋 Hi, I am Rubaiya

> **Right now I work as a sortation associate**, where I keep parcels moving on time, every
> shift. As a woman who is really into IT and the cloud, I would gladly take a role in a data
> center, on the operations side or the facilities side, because it would teach me a lot
> and I am ready to learn it from the ground up.

RackPulse is how I practise the whole job on paper and in a simulation: find the fault,
decide what is most urgent, stay safe, and keep asking "why did this happen?" until the
answer is something we can actually fix.

> **To be clear from the start:** RackPulse is **software running on a simulated** data
> hall. I do **not have hands-on hardware repair experience yet**. I have not swapped a part
> in a real data center, I have not done hardware troubleshooting recently, and I am building
> that experience now, one dated lab at a time.
> The servers, the faults and the sensor numbers all come from code. The troubleshooting logic, the
> safety rules, the tests and the work behind them are real. The hands-on side is my
> [planned hands-on practice](docs/hands-on-lab/README.md) roadmap, and a row only gets a
> date when I have really done it. How I learned all of this is in
> [my learning journey](docs/learning-journey/README.md).

> [!NOTE]
> 🧰 **About the code and the labs.** I know a data center technician is not hired to write
> code, and I am not pretending to be a developer. The code here is a practice ground. I did
> my B.Sc. in Electrical and Electronic Engineering, finished in 2019, and back then I worked
> with cables, circuits and lab hardware. These labs are how I bring that knowledge back up
> to date and connect it to how a modern data center runs.

> [!TIP]
> 🔎 **I am looking for opportunities** to learn this job on a real data center floor,
> with a team that likes questions. If that is your team, I would love to talk.

---

## 🧭 Why I built this

I have spent my time so far on the software side of the cloud: Azure, Terraform and
Kubernetes, where a server is one line in a config file. But my B.Sc. is in Electrical and
Electronic Engineering and my M.Sc. is in Communication Systems and Networks, so I know
that one line is really a box with fans, disks, optics and two power feeds. I am moving
down the stack to the physical layer that keeps the cloud up, and RackPulse is the server
and network side of that move. Its sibling,
[dc-facilities-ops-lab](https://github.com/rubak714/dc-facilities-ops-lab), covers the
facilities side: power, cooling and the building around the racks.

---

## 🧑‍💻 The role I am growing into: IT Support Specialist, Data Center Operations

I picture myself as the calm person on the floor who keeps the cloud running: the one who
finds the fault, fixes it safely, writes down why it happened and hands over a clean shift.
Here is how I see each part of that job, and how RackPulse helped me get ready for it.

| The job | How I see myself doing it | How RackPulse prepared me |
|---|---|---|
| 🦺 **Safety, always first** | Checklist before hands, and I speak up if anything feels wrong, even as the newest person | [`rackpulse safety`](docs/safety-culture.md) blocks a repair until every item is ticked |
| 🔍 **Diagnose hardware and network problems** | Read the signals, cheapest check first, and think about the rack, not only the box | 17 fault modes from disks to optics, and the [runbooks](docs/runbooks/README.md) |
| 🔧 **Then the physical repair** | Right part, right bay, right steps, and confirm it is healthy before I walk away | Repair steps for every fault; real practice is on my [planned roadmap](docs/hands-on-lab/README.md) |
| ⏱️ **Troubleshoot within SLAs** | Worst first, then whatever is about to breach, and tell my lead early, not late | `rackpulse triage`, `forecast` and `replay` |
| 🧠 **Root cause analysis** | Ask why until the answer is a process we can fix, and never blame a person | [Blameless RCA reports](docs/examples/rca-hot-aisle.md) with five whys and a fishbone |
| 🌙 **Rotating shifts and on-call** | Night shift is fine by me. I already work shifts, and a good hand-over is my love language | `rackpulse handover` writes the report for the next shift |
| 📦 **Lifting and moving equipment** | Proper lifting, team lifts for heavy kit, and no hero moves | Lifting is a hazard in the safety catalogue, and I am used to physical work on shift |

**Flexible, with one clear direction.** IT support, cloud, hardware, networks, even the
facilities side: all of it interests me, and I am happy to go where the team needs me. But
the direction is clear. I want to work where the cloud physically lives, learn it from the
floor up, and grow with the team. I do not have hands-on data center experience yet, and I
am honest about that. What I bring is an engineering degree, shift discipline, a safety
habit, and a lot of curiosity.

---

## 🚀 Quick start (60 seconds)

You only need Python 3.10 or newer. No Docker, no cloud account, nothing else to install.

```bash
git clone https://github.com/rubak714/rackpulse.git
cd rackpulse
pip install -e .

rackpulse triage        # what is broken tonight, and where do I go first?
```

<p align="center"><img src="docs/assets/demo-triage.png" alt="rackpulse triage output: eight incidents sorted by severity and SLA time left, with a hot aisle in rack B03 at the top" width="820"></p>

This is the default **night shift**: one emergency for a whole rack, four SLAs already
breached, one at risk, and a few tired parts. The tool says go to rack B03 first, and it
says why. (Small spoiler: the servers are fine. The air is not.)

Then try the rest:

```bash
rackpulse scan                           # every finding, with the evidence behind it
rackpulse safety RACK_HOT_AISLE          # the checklist you tick BEFORE you touch anything
rackpulse rca INC-DC01-0008             # a blameless root cause analysis in Markdown
rackpulse dashboard -o out/hall.html     # the whole hall on one screen, works offline
rackpulse forecast --hours 4             # what turns red before my break if I do nothing?
rackpulse handover -o out/handover.md    # the report the next shift reads first
rackpulse spares --stock psu=0            # which jobs have a spare part on the shelf tonight?
rackpulse replay --hours 8               # watch the shift go red if nobody acts
rackpulse explain OPTIC_DOM_DRIFT        # the whole story of one fault
rackpulse check smart sda.txt            # run the disk rules on real smartctl output
```

Add `--json` to `scan` or `triage` if you want to feed the results into another tool.

---

## 🧰 What it does

RackPulse follows a fault the same way a technician does: **notice it, understand it,
decide how urgent it is, fix it safely, learn from it.**

<p align="center"><img src="docs/assets/workflow.svg" alt="Seven steps from alarm to lesson: simulate, diagnose, correlate, triage, safety gate, repair, learn with an RCA, and prevention actions loop back" width="100%"></p>

| What | In practice | Where |
|---|---|---|
| **Hardware diagnostics** | Disks (SMART), PSUs, memory (ECC), fans, CPUs (overheating) | [`diagnostics.py`](src/rackpulse/diagnostics.py) |
| **Network diagnostics** | Link down, CRC errors, flapping links, wrong speed, dead ToR switch | [`diagnostics.py`](src/rackpulse/diagnostics.py) |
| **Finding the shared cause** | Ten PSUs lose power on the same side? That is one dead PDU feed, not ten dead PSUs | [`correlate_rack`](src/rackpulse/diagnostics.py) |
| **SLA triage** | SEV1 to SEV4, respond and resolve timers, "at risk" warnings before a breach | [`sla.py`](src/rackpulse/sla.py), [`triage.py`](src/rackpulse/triage.py) |
| **Root cause analysis** | Blameless reports with five whys, a fishbone diagram, repair and prevention steps | [`rca.py`](src/rackpulse/rca.py) |
| **Safety** | Checklists built from each fault's hazards: ESD, electrical, arc flash, laser, heat, lifting | [`safety.py`](src/rackpulse/safety.py) |
| **Dashboard** | One HTML file, works without internet, readable without relying on colour | [`dashboard.py`](src/rackpulse/dashboard.py) |
| **Runbooks** | Five step-by-step guides with flowcharts, cheapest check first | [`docs/runbooks`](docs/runbooks/README.md) |

---

## 📊 By the numbers

I did not want a README full of big words and no proof, so I made RackPulse measure
itself. One command runs all 5 scenarios on 50 seeds each, **250 simulated shifts** on a
hall of 80 servers and 1,440 monitored parts, and scores every shift against the truth.

```bash
rackpulse benchmark
```

| What I measured | Result | Why a technician cares |
|---|---|---|
| Raw alarms vs incidents opened | **3,200 alarms became 700 incidents (78% less noise)** | One dead PDU feed should be one ticket, not ten |
| Noise cut on rack-wide events | **90% (PDU feed, ToR switch), 95% (hot aisle)** | You walk to the cause, not to every symptom |
| Precision and recall vs ground truth | **100% and 100%** on all 250 shifts | No good parts swapped, no broken part left behind |
| Most severe fault at the top of the queue | **250 out of 250 shifts** | The first walk of the shift goes to the right rack |
| Time to diagnose the whole hall | **under 1 ms** (median 0.2 ms) on my test machine | Fast enough to rerun after every single fix |
| Planned hands-on labs done | **0 of 13 so far (all planned)** | Counted from the [roadmap page](docs/hands-on-lab/proof.md): only a real date counts |

> [!NOTE]
> The 100% is a consistency check, not a promise about real hardware. I wrote the
> simulator and the rules together, so they should agree. The point is that the benchmark
> and the tests catch it the moment a change breaks a rule. Full table, the meaning of
> every column and the honest small print: [docs/results.md](docs/results.md).

---

## 📸 My own runs

These are screenshots from my own laptop, taken on 20 December 2026 in Git Bash on Windows.
The default seed, so the results match the rest of this page. I cropped only the
prompt line with my folder path.

**1. Setup.** Installing RackPulse from the repo with `pip install -e .`

<img src="screenshots/01-setup-pip-install.png" alt="pip install -e . finishing with Successfully installed rackpulse-0.2.0" width="480">

**2. The benchmark.** All 5 scenarios, 50 seeds each, scored against the truth. Rack-wide
events cut the alarm noise by 90 to 95 percent.

<img src="screenshots/02-benchmark.png" alt="rackpulse benchmark table: raw alarms, incidents, noise cut, precision and recall per scenario" width="720">

**3. Triage.** The night shift queue: 8 incidents, and the hot aisle in rack B03 goes first
because it is the only SEV1.

<img src="screenshots/03-triage.png" alt="rackpulse triage: 8 open incidents ordered by severity and SLA time left, go first INC-DC01-0008 at rack B03" width="820">

**4. Forecast.** What breaches in the next 4 hours if nobody acts: a PSU job in 24 minutes and
the hot aisle in 57.

<img src="screenshots/04-forecast.png" alt="rackpulse forecast: two incidents breach within 4 hours" width="820">

---

## 🛠️ How this was built (honestly)

> [!IMPORTANT]
> **Quick question before you go on: would you trust a technician who hides things?**
> Me neither. So here it is: **Claude, an AI assistant, wrote most of the code, tests and
> docs in this repo.**

```text
╔══════════════════════════════════════════════════════════════════╗
║  INC-DC01-HONESTY             SEV: none (honesty never breaches) ║
╠══════════════════════════════════════════════════════════════════╣
║  Reported by : Rubaiya                                           ║
║  Symptom     : a hiring manager wonders "who really built this?" ║
║  Evidence    : the table below, and 228+ commits of history      ║
║  Root cause  : AI wrote most of the code; I set the goal & rules ║
║  Action      : tell the truth first, then earn the rest          ║
║  Status      : RESOLVED  (SLA met with time to spare)            ║
╚══════════════════════════════════════════════════════════════════╝
```

### 🧾 Who did what

| Job | 🤖 Claude | 🙋 Me |
|---|:---:|:---:|
| Picked the goal: a Data Center Operations role | | ✅ |
| Set the bar, the rules and the tone | | ✅ |
| Made the one big rule: **nothing here claims what I have not done** | | ✅ |
| Wrote most of the code, tests and docs | ✅ | |
| Explained data center concepts I did not know yet | ✅ | |
| Asked "but why?" until it made sense | | ✅ |
| Owns this repository and every claim in it | | ✅ |
| Hands-on practice on real hardware | | 🗓️ planned, [see the roadmap](docs/hands-on-lab/proof.md) |
| Drank the coffee ☕ | ❌ *(no mouth)* | ✅ |

### 🤝 Why build it this way?

Because a data center runs on trust. When a technician says *"the disk is replaced and the
array is healthy"*, the whole team has to believe it. I want to be that person. So I start
here, with my own work, by telling you exactly what is mine.

> [!NOTE]
> **What is mine, today, is the hunger.** I am learning every file until I can explain it
> without notes, and I write that down in my [learning journey](docs/learning-journey/README.md).
> Hands-on practice is separate: my [roadmap](docs/hands-on-lab/proof.md) says *next* on
> every row today, and a row only gets a date when I have earned it.

> [!TIP]
> **I may not have fixed a server yet.** But I will show up, follow the safety steps, ask
> why, and own the result. **Give me the rack, and I will learn it.** 🚀

<sub>The full breakdown of who did what is in [How this was built](docs/how-this-was-built.md).</sub>

---

## 🖥️ The whole hall on one screen

<p align="center"><img src="docs/assets/dashboard-racks.png" alt="Close-up of the RackPulse rack view: eight racks, each server slot showing its status, the failed part and the fault code, with rack B03 outlined in red for a hot aisle" width="100%"></p>

<details>
<summary><b>🖥️ See the full dashboard (headline numbers + incident queue)</b></summary>
<br>
<p align="center"><img src="docs/assets/dashboard.png" alt="RackPulse dashboard: headline numbers, rack elevations and the incident queue with SLA bars" width="100%"></p>
</details>

Every server is a slot in its rack, drawn from the top down like a real rack. A broken slot
tells you the part and the fault right away (rack B03 is outlined in red: that is the hot
aisle). Hover over a slot and you see the hostname, inlet temperature and every alarm on it. Each status has an
**icon and a colour** (✓ ! ✕). If a dashboard only works for people who can tell red from
green, it is not finished.

```bash
rackpulse dashboard -o out/hall.html && open out/hall.html   # or xdg-open on Linux
```

<details>
<summary><b>📐 What is inside a rack? (click to open the diagram)</b></summary>
<br>
<p align="center"><img src="docs/assets/rack-elevation.svg" alt="Exploded view of a rack and one server, with each component labelled with the fault codes RackPulse can diagnose" width="760"></p>

Every part in this picture has a healthy baseline in [`models.py`](src/rackpulse/models.py)
and at least one way to fail in [`faults.py`](src/rackpulse/faults.py).
</details>

---

## 🧩 My favourite part: think about the rack, not only the box

Picture this. It is 3am and ten servers in one rack all shout "PSU failure!" at the same
second. A tired brain opens ten tickets and goes to get ten spare PSUs.

RackPulse looks at the whole rack first. If most of a rack fails **the same way at the same
time**, the cause is usually the one thing those servers share:

<p align="center"><img src="docs/assets/demo-scan.png" alt="rackpulse scan folding ten PSU-B input-loss alarms into one RACK_PDU_FEED_LOST finding, with 100% precision and recall against ground truth" width="820"></p>

| If many servers in one rack show... | ...the real cause is probably | So RackPulse says |
|---|---|---|
| PSUs on the same side with **no input power** | The PDU feed or its breaker | `RACK_PDU_FEED_LOST`: call facilities, do not swap PSUs |
| Network **link down** at the same moment | The top-of-rack switch | `RACK_TOR_DOWN`: it is the switch, not the servers |
| CPUs **throttling**, fans at full speed | Hot air getting into the cold aisle | `RACK_HOT_AISLE`: fix the cooling, the servers are only the victims |

The simulator also remembers what it really broke, so every run can be checked. Across all
five scenarios and many seeds, the engine gets **100% precision and 100% recall**, and a
[test](tests/test_diagnostics.py) makes sure it stays that way.

---

## 🎯 Practice mode: can you beat the engine?

Every scenario uses a seed, so you and a friend can open the exact same broken hall and
compare answers. Read the clues, make your call, then open the answer.

| Scenario | What kind of night it is |
|---|---|
| `quiet-shift` | A few tired parts around the hall. A good warm-up. |
| `night-shift` | One emergency for a whole rack plus a pile of everyday faults. *(default)* |
| `pdu-feed-b` | Every B-side PSU in one rack loses power at once. |
| `hot-aisle` | The inlet temperature of one rack shoots up. |
| `tor-down` | A whole rack drops off the network in the same second. |

**Puzzle 1.** Ten servers in the same rack. Every PSU-B shows `input_voltage: 0`. Every
PSU-A is carrying double its normal load. What do you do?

<details><summary>Show the answer</summary>

Do not touch a single PSU. The PSUs are fine, they just have no power coming in. This is
`RACK_PDU_FEED_LOST`, a **SEV1**, because every server is now one more fault away from
going dark. Call facilities and the electrical team with the rack ID and the feed letter,
and stay away from the PDU. Run `rackpulse safety RACK_PDU_FEED_LOST` to see why (hint:
arc flash).
</details>

**Puzzle 2.** One server, about 5,000 CRC errors an hour, rx optical power at -10 dBm,
link still up. Is it the cable, the optic or the NIC?

<details><summary>Show the answer</summary>

None of them yet. Look at the fibre end-face first. Low light plus CRC errors is very often
just **dirt**. Inspect, clean, inspect again, clear the counters and watch for five
minutes. Only after that, swap the cable, then the optic, then the NIC, one at a time. See
the [network runbook](docs/runbooks/network-links.md).
</details>

**Puzzle 3.** A CPU is at 97°C and throttling. You have thermal paste in your pocket. Go?

<details><summary>Show the answer</summary>

Check the **inlet** temperature first. If the air going into the server is hot, the whole
rack will look like this, and new thermal paste will not fix anything. If the inlet is
normal and only this CPU is hot, then look at the fans, the airflow and the heatsink.
</details>

Want the engine's answer for a whole hall?

```bash
rackpulse scan --scenario hot-aisle --seed 5 --check
```

---

## 🦺 Safety first (and second, and third)

No repair can start until its safety checklist is fully ticked. This is not only written
in the docs, it is [enforced in the code](src/rackpulse/safety.py):

```python
gate = SafetyGate.for_fault("PSU_FAILED")
gate.require_cleared()
# SafetyGateError: Repair for PSU_FAILED is blocked: 11 safety item(s) still open.
```

Every checklist comes from the real hazards of that fault, plus four checks for every job.
The fourth one is my favourite:

> **Stop-work authority:** if anything feels unsafe, stop and escalate. Nobody will mind.

More in [Safety culture](docs/safety-culture.md): the hazard map, the hierarchy of
controls for a data hall, and why near misses are the cheapest lessons you can get.

---

## 📝 Root cause analysis, the blameless way

Fixing the box is the job for tonight. Fixing the reason is the job for this week.

```bash
rackpulse rca INC-DC01-0008 -o out/rca     # one incident
rackpulse rca --all -o out/rca              # every open incident
```

Every report has: what happened, the evidence, a timeline, **five whys**, a **fishbone
diagram** that GitHub draws for you, repair steps, prevention actions with owners, and
safety notes. Have a look at two real ones:

- 🌡️ [Hot aisle in rack B03](docs/examples/rca-hot-aisle.md) (whole rack, 20 alarms folded into one)
- 🔌 [A PSU with no input power](docs/examples/rca-psu-input-lost.md) (one part, SLA at risk)
- 🔁 [A full shift hand-over](docs/examples/handover-night-shift.md) (what the next shift reads first)

A small piece of the fishbone for a hot aisle:

```mermaid
flowchart LR
    HEAD(["Rack-wide high inlet temperature"])
    BEq["Equipment"]:::bone --> HEAD
    BEn["Environment"]:::bone --> HEAD
    BMe["Method"]:::bone --> HEAD
    BPe["People"]:::bone --> HEAD
    c1["CRAH unit fault"]:::cause --> BEq
    c2["Hot air recirculation"]:::cause --> BEn
    c3["No delivery checklist<br/>for contained aisles"]:::cause --> BMe
    c4["Door propped open"]:::cause --> BPe
    classDef bone fill:#232F3E,color:#FFFFFF,stroke:#FF9900,stroke-width:2px
    classDef cause fill:#FFF7E6,color:#232F3E,stroke:#FF9900
    style HEAD fill:#D13212,color:#FFFFFF,stroke:#7A1D0B,stroke-width:3px
```

---

## ⏱️ Severity and the SLA clock

Every incident starts two timers when it is detected. *(These are example targets for the
simulation, not the real internal SLAs of any company.)*

| Severity | Means | Respond within | Resolve within |
|---|---|---|---|
| 🔴 **SEV1** | A whole rack, or many servers, affected right now | 5 min | 1 h |
| 🟠 **SEV2** | One server down, or the backup (redundancy) is gone | 15 min | 4 h |
| 🟡 **SEV3** | Still working but a part is getting tired | 1 h | 24 h |
| 🔵 **SEV4** | Cosmetic or capacity only | 4 h | 72 h |

The queue is sorted by **severity first**, then SLA state (breached, then at risk, then on
track), then time left. A SEV1 that is on track still goes before a late SEV3, because a
dead rack hurts more people than a tired disk. When less than a quarter of the time is
left, the incident turns **at risk**, so it gets attention before it breaches and not after.

---

## 🗺️ How it is built

```text
rackpulse/
├── src/rackpulse/
│   ├── models.py        # fleet → rack → server → component, with healthy baselines
│   ├── faults.py        # 17 fault modes: symptoms, repairs, hazards, 5 whys, fishbones
│   ├── simulator.py     # seeded fleet + fault injection + named scenarios
│   ├── diagnostics.py   # component rules + rack-level correlation + scoring
│   ├── sla.py           # severities, timers, at-risk and breach logic
│   ├── triage.py        # incidents, shift hand-over, queue order, summary
│   ├── safety.py        # hazards, controls, PPE, and the gate
│   ├── rca.py           # blameless Markdown reports with Mermaid fishbones
│   ├── dashboard.py     # one-file offline HTML dashboard
│   └── cli.py           # the `rackpulse` command
├── tests/               # 230+ tests, including ground-truth scoring
└── docs/
    ├── architecture.md  # diagrams: data flow, sequence, lifecycle, decision tree
    ├── runbooks/        # disks, power, network, memory, thermal
    ├── knowledge/       # the theory behind every module, with self-checks
    ├── learning-journey/# how I learned all of this, honestly
    ├── hands-on-lab/    # planned hands-on practice, dated when done
    └── safety-culture.md
```

Three choices I made on purpose:

1. **Zero dependencies to run it.** A tool you need at 3am on the data hall floor should
   work on any laptop with plain Python. No surprises from `pip install`.
2. **The diagnostics engine does not cheat.** The simulator breaks things using the fault
   catalogue. The engine has to work out what broke from the numbers only, like reading a
   BMC log. That is why the 100% score means something.
3. **Every threshold has a name** and sits at the top of
   [`diagnostics.py`](src/rackpulse/diagnostics.py), so it is easy to find, discuss and
   change in a code review.

The full tour with five diagrams is in [docs/architecture.md](docs/architecture.md).

---

## ✅ Quality, because "it works on my machine" is not a plan

```bash
pip install -e ".[dev]"
pytest                          # 240+ tests in under a second
ruff check src tests            # lint
ruff format --check src tests   # formatting
```

- **CI on every push** for Python 3.10, 3.11, 3.12 and 3.13.
- A **night-shift smoke job** runs every scenario from start to end, checks the engine
  against the ground truth, and uploads the dashboard and RCAs so you can download them.
- **Guard-rail tests:** every fault must have symptoms, repair steps, hazards, exactly five
  whys, a fishbone and prevention actions, or the build fails. *A fault without a repair is
  just a complaint.*
- **An escaping test** for the dashboard, because hostnames are data, and data can be cheeky.

---

## 🔧 Where the code meets my hands

A simulator can teach the logic, but it cannot teach how a RAM latch feels when it clicks.
So I keep a [**planned hands-on practice**](docs/hands-on-lab/README.md) roadmap with
thirteen practical exercises (reseating RAM, running memory tests, reading SMART data, rebuilding a
RAID 1, crimping and testing cables, new thermal paste on a CPU...). Each one is linked to a
fault in RackPulse. I have not done them on real hardware yet, so all thirteen say *next*.
When I do one, it gets a date, the steps, photos and what I learned, including what went
wrong the first time. That part most of all.

🙋 **I am looking for volunteer chances to practise these**, like a repair café, a school or
charity IT day, or refurbishing old PCs. If you know one, I would love to hear about it.

### 🗓️ Planned hands-on practice

| Exercise | Status | Proof |
|---|---|---|
| All 13 exercises | *next* | [roadmap page](docs/hands-on-lab/proof.md) |

**Progress right now: 0 of 13.** I do not type that number by hand. `rackpulse benchmark`
reads the proof page and counts the rows that have a real date, so the only way to move it
is to do the lab and commit the evidence.

## 📚 Learn with me

I had to learn a lot to build this, so I wrote it down. If you are starting out in data
center work too, these might save you some time:

| Read | You will learn |
|---|---|
| [My learning journey](docs/learning-journey/README.md) | What I did not know, how I learned it, and what I still want to learn |
| [Server hardware](docs/knowledge/server-hardware.md) | FRUs, BMC/IPMI/Redfish, SMART, RAID, ECC memory, POST |
| [Networking for the data hall](docs/knowledge/networking.md) | OSI layers for technicians, ToR and leaf-spine, optics vs. DAC, CRC |
| [Power and cooling](docs/knowledge/power-and-cooling.md) | A/B feeds, PDUs, UPS, N+1 vs. 2N, hot and cold aisles |
| [Troubleshooting method](docs/knowledge/troubleshooting-method.md) | A loop you can repeat, five whys, fishbones, MTTR and MTBF |
| [Runbooks](docs/runbooks/README.md) | Step-by-step repairs with flowcharts |
| [🤔 What would I do if...?](docs/what-would-i-do.md) | Ten interview-style scenarios, from a 3am SEV1 to a coffee cup on a server, answered in my own words |

Each page ends with self-check questions. No peeking.

---

## 💡 What I care about

<!-- DRAFT for rubaiya: rewrite these in your own words before you share the repo. -->

- **Honesty over hype.** I say what I did and what I did not do. If I have not done
  something yet, I say "not yet", and then I go and do it.
- **Safety before speed.** A fast repair that hurts someone is a failure. I like that
  this project makes safety impossible to skip.
- **Learning by asking why.** I ask the basic questions, then I ask why until it makes
  sense, then I check it myself.
- **Owning the result.** If my name is on it, I can explain it, and I fix it when it breaks.
- **Kindness in teams.** Blameless reviews, clear docs, and helping the next person on shift.

## 🎯 What I am doing next

- [ ] The [planned hands-on practice](docs/hands-on-lab/proof.md), through volunteer chances or my own PC
- [ ] My own fault mode in RackPulse, written and committed by me
- [ ] Explain every module out loud without notes
- [ ] Study for a hardware certification (for example CompTIA A+)

---

## 🛣️ Roadmap

What I want to add next. Ideas and pull requests are very welcome!

- [x] Component diagnostics for disks, PSUs, NICs, DIMMs, fans and CPUs
- [x] Rack-level correlation for power feeds, ToR switches and cooling
- [x] SLA triage, safety gate, blameless RCA, offline dashboard
- [x] `BMC_UNRESPONSIVE` and `OPTIC_DOM_DRIFT` fault modes (slow failures are sneaky)
- [x] Replay mode: step through a shift and watch the SLA clocks
- [x] Spare-parts stock, so triage knows when you *cannot* fix something tonight
- [x] Read real `smartctl` and `ethtool` output so the rules can run on a real machine
- [x] Shift hand-over report: what is open, what is at risk, what the next shift needs to know

## 🤝 Contributing

Found a bug, know a failure I missed, or have a better five whys? I would really love to
hear it. Start with [CONTRIBUTING.md](CONTRIBUTING.md). There is even an issue form for
[suggesting a new fault](../../issues/new?template=new_fault_mode.yml).
Please be kind, we follow a [Code of Conduct](CODE_OF_CONDUCT.md).

## 🙏 Acknowledgements

- **[Claude](https://claude.ai)** (Anthropic's AI assistant) was my pair programmer and my
  teacher on this project. It helped write code, tests and docs, and explained the data
  center concepts I did not know yet. I reviewed it, ran it, asked a lot of questions and
  learned from it. The full story is in [my learning journey](docs/learning-journey/README.md).
- The fishbone diagram comes from Kaoru Ishikawa and the five whys from the Toyota
  Production System. Still the best tools I know to turn a bad night into a better process.
- Every data center technician who ever wrote a good runbook. You are the real heroes of 3am.

## 📄 License

[MIT](LICENSE). Use it, learn from it, break it on purpose. That is what it is for.

<div align="center">
<br>
<sub>Made with curiosity, a lot of coffee ☕ and big respect for everyone who keeps the cloud running.<br>
If this made you smile or taught you something, a ⭐ would make my day.</sub>
</div>

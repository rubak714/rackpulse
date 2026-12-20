# How RackPulse fits together

> 💬 **Rubaiya's note:** This map helped me see the whole flow at once. It is the page I come back to when I get lost in the code.

I kept RackPulse small on purpose. Every module has one job, and the data moves in one
direction: from the (simulated) hardware to a decision a person can act on.

## The big picture

```mermaid
flowchart LR
    subgraph World["🏭 The data hall (simulated)"]
        SIM["simulator.py<br/>seeded fleet + fault injection"]
        MOD["models.py<br/>fleet · rack · server · part"]
        SIM --> MOD
    end

    subgraph Brain["🧠 Thinking"]
        DIAG["diagnostics.py<br/>component rules +<br/>rack correlation"]
        CAT[("faults.py<br/>fault catalogue")]
    end

    subgraph Decide["⏱️ Deciding"]
        TRI["triage.py<br/>incidents + queue order"]
        SLA["sla.py<br/>respond / resolve timers"]
        TRI --- SLA
    end

    subgraph Act["🦺 Acting and learning"]
        SAFE["safety.py<br/>gate: no ticks, no repair"]
        RCA["rca.py<br/>five whys + fishbone"]
        DASH["dashboard.py<br/>one-file HTML"]
    end

    MOD -- telemetry --> DIAG
    DIAG -- findings --> TRI
    CAT -. "titles, repairs,<br/>hazards, whys" .-> TRI
    CAT -.-> SAFE
    CAT -.-> RCA
    TRI --> SAFE
    TRI --> RCA
    TRI --> DASH

    CLI{{"cli.py<br/>rackpulse ..."}}
    CLI ==> SIM
    CLI ==> DASH

    classDef world fill:#16263a,stroke:#5b8ac2,color:#eef2f6
    classDef brain fill:#2b2410,stroke:#fbb315,color:#eef2f6
    classDef decide fill:#2a1a12,stroke:#ff9900,color:#eef2f6
    classDef act fill:#14261a,stroke:#0aac23,color:#eef2f6
    class SIM,MOD world
    class DIAG,CAT brain
    class TRI,SLA decide
    class SAFE,RCA,DASH act
```

One rule matters more than any other here: **the diagnostics engine never reads the fault
catalogue to find a fault.** The simulator uses the catalogue to *break* things; the
engine has to work out what broke from the telemetry alone, exactly like a technician
reading a BMC log. The catalogue only comes back in later, to supply the title, the repair
steps, the hazards and the five whys for a fault that has already been diagnosed.

## A night shift, step by step

```mermaid
sequenceDiagram
    autonumber
    actor Tech as 👩‍🔧 On-shift technician
    participant CLI as rackpulse
    participant Diag as Diagnostics
    participant Tri as Triage
    participant Gate as Safety gate
    participant RCA as RCA

    Tech->>CLI: rackpulse scan --scenario night-shift
    CLI->>Diag: diagnose_fleet(fleet)
    Diag->>Diag: component pass (every part vs. baseline)
    Diag->>Diag: correlation pass (10× PSU-B input lost → one PDU feed)
    Diag-->>CLI: findings + evidence
    Tech->>CLI: rackpulse triage
    CLI->>Tri: open incidents, start SLA clocks
    Tri-->>Tech: "Go first: rack B02, SEV1, 53m left"
    Tech->>CLI: rackpulse safety RACK_PDU_FEED_LOST
    CLI->>Gate: build checklist from hazards
    Gate-->>Tech: electrical · arc flash · stop-work authority
    Note over Tech,Gate: No ticks, no repair. Facilities owns the PDU.
    Tech->>CLI: rackpulse rca INC-DC01-0008 -o out/rca
    CLI->>RCA: five whys + fishbone + actions
    RCA-->>Tech: blameless Markdown report
```

## Life of an incident

```mermaid
stateDiagram-v2
    direction LR
    [*] --> Detected: BMC / sensor alarm
    Detected --> Acknowledged: someone owns it
    Detected --> Breached: response window missed
    Acknowledged --> SafetyCheck: walk to the rack
    SafetyCheck --> Repairing: every box ticked
    SafetyCheck --> Escalated: stop-work / facilities job
    Repairing --> Verified: readings back to baseline
    Escalated --> Verified
    Verified --> RCA: why did it happen?
    RCA --> [*]: prevention actions owned
    Acknowledged --> Breached: resolve window missed
    Breached --> SafetyCheck: still fix it, safely
```

## How the correlation pass thinks

This is the most important part of the tool. It turns a long list of alarms into one
real diagnosis.

```mermaid
flowchart TD
    A["Findings in one rack"] --> B{"≥ 60% of hosts<br/>lost input on the<br/>same PSU slot?"}
    B -- yes --> PDU["🔌 RACK_PDU_FEED_LOST<br/>call facilities, do not swap PSUs"]
    B -- no --> C{"ToR uplinks all down<br/>or ≥ 60% links down?"}
    C -- yes --> TOR["🔀 RACK_TOR_DOWN<br/>it is the switch, not the servers"]
    C -- no --> D{"Median inlet<br/>≥ 30°C?"}
    D -- yes --> HOT["🌡️ RACK_HOT_AISLE<br/>cooling problem, CPUs are victims"]
    D -- no --> E["Keep each component finding<br/>and fix them one by one"]
    PDU --> F["Fold the member alarms<br/>into one incident"]
    TOR --> F
    HOT --> F

    style PDU fill:#3a1414,stroke:#dc3c3d,color:#fff
    style TOR fill:#3a1414,stroke:#dc3c3d,color:#fff
    style HOT fill:#3a1414,stroke:#dc3c3d,color:#fff
    style E fill:#14261a,stroke:#0aac23,color:#eef2f6
```

The thresholds live at the top of `diagnostics.py` as named constants, so they are easy to
find, argue about and tune.

## SLA windows at a glance

These are illustrative targets for the simulation, not any real company's internal SLAs.

```mermaid
gantt
    title Resolve windows from detection (respond window in brackets)
    dateFormat HH:mm
    axisFormat %H:%M
    section SEV1 (5 min)
    Whole rack or many hosts :crit, s1, 00:00, 1h
    section SEV2 (15 min)
    One host down or redundancy lost :active, s2, 00:00, 4h
    section SEV3 (1 h)
    Degraded but serving :s3, 00:00, 24h
```

SEV4 (respond in 4 hours, resolve in 72) is left off the chart so the others stay readable.

## Module map

| Module | Job | Lines you will want to read first |
|---|---|---|
| `models.py` | Fleet, rack, server, component, healthy baselines | `BASELINE_TELEMETRY` |
| `faults.py` | The catalogue: symptoms, repairs, hazards, whys, fishbones | any `_register(...)` |
| `simulator.py` | Seeded fleet, fault injection, named scenarios | `build_scenario` |
| `diagnostics.py` | Component rules and the correlation pass | `correlate_rack` |
| `sla.py` | Severities, timers, at-risk and breach logic | `SlaClock.state` |
| `triage.py` | Incidents, hand-over acknowledgement, queue order | `priority_key` |
| `safety.py` | Hazards, controls, PPE and the gate | `SafetyGate.for_fault` |
| `rca.py` | Blameless Markdown reports with Mermaid fishbones | `build_report` |
| `dashboard.py` | Offline HTML view of the whole hall | `render` |
| `handover.py` | Shift hand-over report in Markdown | `build_handover` |
| `parsers.py` | Read real `smartctl` and `ethtool` output | `parse_smartctl` |
| `spares.py` | Reserve spare parts in triage order | `plan_parts` |
| `cli.py` | The `rackpulse` command | `build_parser` |

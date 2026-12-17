# How RackPulse fits together

RackPulse is small on purpose. Every module has one job, and data flows in one direction,
from the physical world (simulated) to a decision a human can act on.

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

One rule keeps the project honest: **the diagnostics engine never reads the fault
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
    Tech->>CLI: rackpulse rca INC-FRA60-0008 -o out/rca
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

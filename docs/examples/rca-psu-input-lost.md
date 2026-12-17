# RCA INC-FRA60-0007: PSU has no input power: suspect cord, PDU outlet or upstream feed

> This is a blameless review. People acted on the information and tools they had; the actions below fix systems and processes, not individuals.

| | |
|---|---|
| **Severity** | SEV2 |
| **Where** | fra60-a01-u34/PSU-A (rack A01) |
| **Detected** | 2026-12-16 23:24 |
| **SLA** | at-risk, 24m left on the resolve timer |
| **Diagnosis confidence** | 90% |
| **Author** | On-shift DCO technician |

## What happened

PSU has no input power: suspect cord, PDU outlet or upstream feed. Diagnostics flagged **fra60-a01-u34/PSU-A** with fault code `PSU_INPUT_LOST`.

## Evidence

- input voltage: 0 V (expected ~230 V)
- PSU itself still reports a valid status: it is not being fed

## Timeline

| Time | Event |
|---|---|
| 2026-12-16 23:24 | Alarm raised, incident opened |
| 2026-12-16 23:31 | Acknowledged and owned on shift |
| 2026-12-17 03:00 | This report generated |

## Five whys

| # | Question | Answer |
|---|---|---|
| 1 | Why has the PSU no input? | The power cord was partially unseated. |
| 2 | Why unseated? | It was knocked during work on the neighbouring server. |
| 3 | Why could it be knocked out? | The cord had no retention clip fitted. |
| 4 | Why no clip? | Clips were not included in the install kit for this rack type. |
| 5 | Why not in the kit? | The kit bill of materials was never updated after a design change. |

**Root cause:** The kit bill of materials was never updated after a design change.

## Fishbone

```mermaid
flowchart LR
    HEAD(["PSU has no input power: suspect cord, PDU outlet or upstream feed"])
    BEquipment["Equipment"]:::bone --> HEAD
    BEquipment_0["Loose PDU outlet"]:::cause --> BEquipment
    BEnvironment["Environment"]:::bone --> HEAD
    BEnvironment_0["Crowded rear of rack makes cables easy to snag"]:::cause --> BEnvironment
    BMaterials["Materials"]:::bone --> HEAD
    BMaterials_0["Missing cord retention clips"]:::cause --> BMaterials
    BMethod["Method"]:::bone --> HEAD
    BMethod_0["Install kit missing parts"]:::cause --> BMethod
    BPeople["People"]:::bone --> HEAD
    BPeople_0["Cable disturbed during adjacent work"]:::cause --> BPeople
    classDef bone fill:#232F3E,color:#FFFFFF,stroke:#FF9900,stroke-width:2px
    classDef cause fill:#FFF7E6,color:#232F3E,stroke:#FF9900
    style HEAD fill:#D13212,color:#FFFFFF,stroke:#7A1D0B,stroke-width:3px
```

## Actions

### Repair (tonight)

1. Do not swap the PSU yet: it is reporting OK, it just is not being fed
2. Inspect the power cord seating at both ends and the retention clip
3. Check the PDU outlet and breaker status on the PDU display
4. If several hosts on the same feed are affected, escalate to facilities (PDU/upstream)

### Prevention (this week)

| Action | Owner | Due |
|---|---|---|
| Add retention clips to the install kit | _tbd_ | _tbd_ |
| Tug-test power cords at the end of every rear-of-rack job | _tbd_ | _tbd_ |

## Safety notes

- **Live power inside the rack.** Identify which PDU feed powers what before touching any cord.


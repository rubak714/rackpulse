# RCA INC-FRA60-0005: Power supply failed: server running on a single PSU

> This is a blameless review. People acted on the information and tools they had; the actions below fix systems and processes, not individuals.

| | |
|---|---|
| **Severity** | SEV2 |
| **Where** | fra60-a02-u34/PSU-A (rack A02) |
| **Detected** | 2026-12-16 23:24 |
| **SLA** | at-risk, 24m left on the resolve timer |
| **Diagnosis confidence** | 93% |
| **Author** | On-shift DCO technician |

## What happened

Power supply failed: server running on a single PSU. Diagnostics flagged **fra60-a02-u34/PSU-A** with fault code `PSU_FAILED`.

## Evidence

- input voltage present: 230 V
- output: 0 W with status FAULT

## Timeline

| Time | Event |
|---|---|
| 2026-12-16 23:24 | Alarm raised, incident opened |
| 2026-12-16 23:31 | Acknowledged and owned on shift |
| 2026-12-17 03:00 | This report generated |

## Five whys

| # | Question | Answer |
|---|---|---|
| 1 | Why is the server on one PSU? | One of its two PSUs reports failed with zero output. |
| 2 | Why did PSU-B fail? | An internal capacitor failed after a long service life. |
| 3 | Why so old? | This PSU model is past its recommended replacement age. |
| 4 | Why was not it replaced? | No age-based PSU refresh is tracked for this fleet. |
| 5 | Why not tracked? | Asset records do not store PSU install dates separately from the host. |

**Root cause:** Asset records do not store PSU install dates separately from the host.

## Fishbone

```mermaid
flowchart LR
    HEAD(["Power supply failed: server running on a single PSU"])
    BEquipment["Equipment"]:::bone --> HEAD
    BEquipment_0["Capacitor ageing"]:::cause --> BEquipment
    BEquipment_1["Fan inside PSU seized"]:::cause --> BEquipment
    BEnvironment["Environment"]:::bone --> HEAD
    BEnvironment_0["High ambient temperature shortens life"]:::cause --> BEnvironment
    BMaterials["Materials"]:::bone --> HEAD
    BMaterials_0["Known-weak PSU revision"]:::cause --> BMaterials
    BMethod["Method"]:::bone --> HEAD
    BMethod_0["No preventive refresh cycle"]:::cause --> BMethod
    BMeasurement["Measurement"]:::bone --> HEAD
    BMeasurement_0["No PSU age in asset database"]:::cause --> BMeasurement
    classDef bone fill:#232F3E,color:#FFFFFF,stroke:#FF9900,stroke-width:2px
    classDef cause fill:#FFF7E6,color:#232F3E,stroke:#FF9900
    style HEAD fill:#D13212,color:#FFFFFF,stroke:#7A1D0B,stroke-width:3px
```

## Actions

### Repair (tonight)

1. Confirm the partner PSU is healthy and carrying the full load
2. Check the PDU outlet and cord first: a dead feed looks like a dead PSU
3. Hot-swap the failed PSU (same wattage and efficiency rating)
4. Verify both PSUs report OK and load is shared again

### Prevention (this week)

| Action | Owner | Due |
|---|---|---|
| Record FRU-level install dates in the asset database | _tbd_ | _tbd_ |
| Plan age-based PSU refreshes before end of life | _tbd_ | _tbd_ |

## Safety notes

- **Electrostatic discharge can silently damage components.** Wrist strap clipped to a bare-metal ground point and tested.
- **Live power inside the rack.** Identify which PDU feed powers what before touching any cord.


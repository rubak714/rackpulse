# RCA INC-FRA60-0008: Rack-wide high inlet temperature: cooling or containment problem

> This is a blameless review. People acted on the information and tools they had; the actions below fix systems and processes, not individuals.

| | |
|---|---|
| **Severity** | SEV1 |
| **Where** | rack B04 |
| **Detected** | 2026-12-17 02:49 |
| **SLA** | on-track, 49m left on the resolve timer |
| **Diagnosis confidence** | 90% |
| **Author** | On-shift DCO technician |

## What happened

Rack-wide high inlet temperature: cooling or containment problem. Diagnostics flagged **rack B04** with fault code `RACK_HOT_AISLE`.

This is a shared-cause event: **20 component alarms** in the rack were folded into one incident, because they failed the same way at the same time.

<details><summary>Affected components</summary>

- `fra60-b04-u02/CPU0`
- `fra60-b04-u02/CPU1`
- `fra60-b04-u06/CPU0`
- `fra60-b04-u06/CPU1`
- `fra60-b04-u10/CPU0`
- `fra60-b04-u10/CPU1`
- `fra60-b04-u14/CPU0`
- `fra60-b04-u14/CPU1`
- `fra60-b04-u18/CPU0`
- `fra60-b04-u18/CPU1`
- `fra60-b04-u22/CPU0`
- `fra60-b04-u22/CPU1`
- `fra60-b04-u26/CPU0`
- `fra60-b04-u26/CPU1`
- `fra60-b04-u30/CPU0`
- `fra60-b04-u30/CPU1`
- `fra60-b04-u34/CPU0`
- `fra60-b04-u34/CPU1`
- `fra60-b04-u38/CPU0`
- `fra60-b04-u38/CPU1`

</details>

## Evidence

- median inlet temperature 34.1°C (alarm at 30°C)
- 10 hosts throttling as a knock-on effect
- fans already at maximum speed across the rack

## Timeline

| Time | Event |
|---|---|
| 2026-12-17 02:49 | Alarm raised, incident opened |
| 2026-12-17 02:51 | Acknowledged and owned on shift |
| 2026-12-17 03:00 | This report generated |

## Five whys

| # | Question | Answer |
|---|---|---|
| 1 | Why are inlet temps high? | Hot exhaust air is mixing back into the cold aisle. |
| 2 | Why mixing? | A containment door was propped open. |
| 3 | Why propped open? | It was blocking a cart during a delivery. |
| 4 | Why not closed after? | No one owned the door once the delivery was done. |
| 5 | Why no owner? | Deliveries into contained aisles have no checklist. |

**Root cause:** Deliveries into contained aisles have no checklist.

## Fishbone

```mermaid
flowchart LR
    HEAD(["Rack-wide high inlet temperature: cooling or containment problem"])
    BEquipment["Equipment"]:::bone --> HEAD
    BEquipment_0["CRAH unit fault"]:::cause --> BEquipment
    BEquipment_1["Failed containment door closer"]:::cause --> BEquipment
    BEnvironment["Environment"]:::bone --> HEAD
    BEnvironment_0["Hot air recirculation"]:::cause --> BEnvironment
    BMethod["Method"]:::bone --> HEAD
    BMethod_0["No delivery checklist for contained aisles"]:::cause --> BMethod
    BMeasurement["Measurement"]:::bone --> HEAD
    BMeasurement_0["Inlet sensors only per row, not per rack"]:::cause --> BMeasurement
    BPeople["People"]:::bone --> HEAD
    BPeople_0["Door propped open"]:::cause --> BPeople
    classDef bone fill:#232F3E,color:#FFFFFF,stroke:#FF9900,stroke-width:2px
    classDef cause fill:#FFF7E6,color:#232F3E,stroke:#FF9900
    style HEAD fill:#D13212,color:#FFFFFF,stroke:#7A1D0B,stroke-width:3px
```

## Actions

### Repair (tonight)

1. Treat as a facilities event: escalate to the cooling/mechanical team now
2. Check containment doors and missing blanking panels around the rack
3. Look for a failed CRAH/CRAC unit or a closed floor tile upstream
4. Do not swap server parts: they are victims, not the cause

### Prevention (this week)

| Action | Owner | Due |
|---|---|---|
| Add a containment check to delivery procedures | _tbd_ | _tbd_ |
| Fit door-open alarms | _tbd_ | _tbd_ |

## Safety notes

- **Hot aisles can exceed 40°C during a cooling event.** Limit time in the hot aisle and take breaks in the cold aisle.


# Runbook: thermal (fans, CPUs and cooling)

> 💬 **Rubaiya's note:** When a whole aisle runs hot, look at the room before the server. A lesson I want to see for real.

**Fault codes:** `FAN_FAILED` (SEV3), `CPU_THERMAL_THROTTLE` (SEV2), `RACK_HOT_AISLE` (SEV1)
**Hazards:** moving parts · hot surfaces · heat stress · **Checklist:** `rackpulse safety RACK_HOT_AISLE`

## First question, always: is the air going in hot?

![Hall airflow](../assets/hall-airflow.svg)

If the **inlet** temperature is high across a whole rack, every server in it will look
sick: fans screaming, CPUs throttling. Swapping fans or re-pasting CPUs will not help.
The servers are victims; the cause is cooling or containment.

```mermaid
flowchart TD
    A["Thermal alarm"] --> B{"Median rack inlet<br/>≥ 30°C?"}
    B -- yes --> H["RACK_HOT_AISLE · SEV1<br/>escalate to facilities,<br/>check containment doors,<br/>blanking panels, CRAH units"]
    B -- no --> C{"A fan at<br/>0 rpm?"}
    C -- yes --> F["FAN_FAILED<br/>hot-swap the module"]
    C -- no --> D{"Only one CPU hot?"}
    D -- yes --> P["Heatsink seating and<br/>thermal paste"]
    D -- no --> O["Check airflow inside the chassis:<br/>cables blocking, missing shroud"]
    style H fill:#3a1414,stroke:#dc3c3d,color:#fff
```

## Looking after yourself

Hot aisles can go above 40°C during a cooling event. Work in short spells, step back into
the cold aisle to cool down, drink water, and make sure someone knows where you are.

## Repair

**Fan:** most fan modules are hot-swappable and tool-less. Hold the module by its handle,
keep hair and lanyards clear, swap it, and check the other fans settle back to normal speed.

**CPU:** power down, let it cool, remove the heatsink, clean off old paste, apply fresh
paste, and re-fit the heatsink to the vendor's torque spec in a cross pattern.

## Verify and close

- Inlet back below ~27°C, fans at normal speed, CPU temperatures settled, and no new
  throttle events.

## Learn

Most hot-aisle events trace back to people and process: a door propped open, a blanking
panel not refitted, a floor tile moved. Fix the checklist, not the person.

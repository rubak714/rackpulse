# Runbook: disks and storage

> 💬 **Rubaiya's note:** Find the right bay before you pull anything. I have read the horror stories and I plan to never star in one.

**Fault codes:** `DISK_PREDICTIVE_FAIL` (SEV3), `DISK_FAILED` (SEV2)
**Hazards:** ESD · **Checklist:** `rackpulse safety DISK_FAILED`

## Before you touch anything

- Confirm the **hostname, rack, U position and drive serial** all match the ticket.
  Pulling the wrong disk from a degraded array is the classic way to turn a SEV2 into data loss.
- Check the rest of the array is healthy. If a *second* disk in the same set is also
  struggling, stop and escalate before you pull anything.
- Wrist strap on and tested.

## Diagnose

```mermaid
flowchart TD
    A["Disk alarm"] --> B{"SMART overall<br/>status FAILED or<br/>media errors ≥ 100?"}
    B -- yes --> F["DISK_FAILED<br/>redundancy is gone: SEV2"]
    B -- no --> C{"Reallocated ≥ 50 or<br/>pending ≥ 8?"}
    C -- yes --> P["DISK_PREDICTIVE_FAIL<br/>swap before it dies: SEV3"]
    C -- no --> D{"Drive temp<br/>above ~40°C?"}
    D -- yes --> T["Check airflow and blanking<br/>panels before blaming the disk"]
    D -- no --> N["Likely a controller or cable<br/>issue: check logs, reseat"]
```

## Repair

1. Mark the disk out of service in the storage layer (drain it) so nothing new lands there.
2. Turn on the locate LED and find it physically. Check the serial on the caddy label.
3. Release the caddy, wait a few seconds for the platters to spin down, then pull it out.
4. Insert a qualified spare: **same model family, capacity and approved firmware**.
5. Watch the rebuild start. Note the estimated completion time in the ticket.

## Verify and close

- The controller shows the new disk as online or rebuilding, not foreign or failed.
- SMART on the new drive is clean: zero reallocated and pending sectors.
- The amber fault LED is off.
- The old drive is bagged and labelled for RMA or secure destruction, as your process requires.

## Learn

Ask *why this drive, why now*. Hot slots, missing blanking panels, one bad batch, or
alerts that were muted as noise all show up again and again. `rackpulse rca` gives you
the five whys skeleton to start from.

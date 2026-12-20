# Runbook: power (PSUs, cords and feeds)

> 💬 **Rubaiya's note:** Electrical safety is not optional. My engineering degree taught me to respect power, and this runbook keeps that respect.

**Fault codes:** `PSU_FAILED` (SEV2), `PSU_INPUT_LOST` (SEV2), `RACK_PDU_FEED_LOST` (SEV1)
**Hazards:** ESD · electrical · arc flash (feeds) · **Checklist:** `rackpulse safety PSU_FAILED`

## Before you touch anything

- Servers here have **two PSUs on two separate feeds (A and B)**. With one gone, the
  server is still up but has lost its safety net.
- Find out which feed powers what **before** you touch a cord.
- You never open a PSU or a PDU. You swap whole units, or you call facilities.

## Diagnose: is it the PSU or what feeds it?

This is the most important question in this runbook. A PSU with no input power looks
exactly like a dead PSU from the server's point of view.

```mermaid
flowchart TD
    A["PSU alarm"] --> B{"Input voltage<br/>present (~230 V)?"}
    B -- yes --> C{"PSU status FAULT,<br/>output 0 W?"}
    C -- yes --> F["PSU_FAILED<br/>hot-swap the PSU"]
    C -- no --> OK["Re-read telemetry,<br/>could be a sensor glitch"]
    B -- no --> D{"Other hosts in the<br/>rack lost the same feed?"}
    D -- "yes, most of them" --> R["RACK_PDU_FEED_LOST<br/>SEV1: call facilities now"]
    D -- "no, just this one" --> E["PSU_INPUT_LOST<br/>check cord seating, clip,<br/>PDU outlet"]
    style R fill:#3a1414,stroke:#dc3c3d,color:#fff
```

## Repair

**PSU failed (input present):**
1. Confirm the partner PSU is OK and carrying the load.
2. Hot-swap the failed unit with the same wattage and efficiency rating.
3. Confirm both PSUs report OK and load sharing is back.

**Input lost on one host:**
1. Check the cord is fully seated at both ends and the retention clip is fitted.
2. Check the PDU outlet status on the PDU display.
3. Try a known-good cord. Only then suspect the PSU.

**Whole feed lost (SEV1):**
1. Do not swap anything. Every host is now one fault away from going dark.
2. Escalate to facilities and electrical immediately, with the rack ID and the feed letter.
3. Keep people away from the PDU and breaker until the electrical lead says otherwise.
4. Once power is restored, confirm every PSU on that feed reports input again.

## Verify and close

- Both PSUs report OK with balanced load.
- No new input-loss events for 15 minutes.

## Learn

Feed losses are almost never random. Look at the power budget for that feed, recent
installs, and whether the A/B diversity matches the drawings.

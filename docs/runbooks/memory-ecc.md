# Runbook: memory (ECC errors)

> 💬 **Rubaiya's note:** ESD strap on first. I practise saying it before I touch anything, even my own PC.

**Fault codes:** `DIMM_CORRECTABLE_ECC` (SEV3), `DIMM_UNCORRECTABLE_ECC` (SEV2)
**Hazards:** ESD · hot surfaces · **Checklist:** `rackpulse safety DIMM_UNCORRECTABLE_ECC`

## What ECC errors are telling you

Server memory carries extra check bits (ECC) so it can **correct** single-bit errors on the
fly. A few corrected errors a day is background noise. Thousands a day means a DIMM is
failing, and a correctable storm is very often the warning before an **uncorrectable**
error, which crashes the host.

```mermaid
flowchart LR
    N["0 to 2 / day<br/>normal"]:::ok --> S["≥ 500 / day<br/>correctable storm"]:::warn --> U["uncorrectable<br/>host crash / fenced"]:::bad
    classDef ok fill:#14261a,stroke:#0aac23,color:#eef2f6
    classDef warn fill:#2b2410,stroke:#fbb315,color:#eef2f6
    classDef bad fill:#3a1414,stroke:#dc3c3d,color:#fff
```

## Before you touch anything

- Get the host drained. Memory swaps need the server powered down.
- Identify the **exact slot** from the memory error or machine-check log. Do not guess from
  the motherboard silkscreen alone; compare it with the vendor's slot map.

## Repair

1. Power down the host and wait a few minutes: DIMMs and heatsinks stay hot.
2. ESD strap on. Open the lid and locate the DIMM by slot label.
3. Open the latches, lift the DIMM straight out, and check the slot for dust or debris.
4. Seat the replacement evenly until both latches click.
5. Power on and check the BIOS sees the full memory size.

## Verify and close

- Run a memory test (e.g. an extended vendor diagnostic or memtest) before returning the
  host to service.
- The ECC counter stays at zero for that slot.

## Learn

If several DIMMs from the same batch fail, check vendor advisories against your
installed serials.

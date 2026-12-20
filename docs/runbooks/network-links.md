# Runbook: network links and optics

> 💬 **Rubaiya's note:** Clean, reseat, then replace. Most of the time the fix is a cleaner optic, which I find oddly satisfying.

**Fault codes:** `NIC_LINK_DOWN` (SEV2), `NIC_CRC_ERRORS` (SEV3), `NIC_LINK_FLAP` (SEV3),
`NIC_SPEED_MISMATCH` (SEV4), `RACK_TOR_DOWN` (SEV1)
**Hazards:** laser · ESD · **Checklist:** `rackpulse safety NIC_LINK_DOWN`

## Before you touch anything

- **Never look into an optic or a fibre end.** The light is invisible and it can still hurt you.
- Cap every unplugged fibre and optic straight away. Dust is the number one cause of CRC errors.
- Check whether this is one host or the whole rack. If many hosts dropped in the same second,
  it is the top-of-rack switch, not the servers.

## Diagnose: work up the layers, cheapest first

```mermaid
flowchart TD
    A["Link alarm"] --> R{"Many hosts in the<br/>rack down at once?"}
    R -- yes --> TOR["RACK_TOR_DOWN<br/>SEV1: check ToR power, console,<br/>uplinks; involve network eng"]
    R -- no --> B{"Link up?"}
    B -- no --> L["Check LEDs both ends<br/>→ clean + reseat<br/>→ known-good cable<br/>→ swap optic → swap NIC"]
    B -- yes --> C{"Flapping?"}
    C -- yes --> FL["Reseat both ends, check latch,<br/>swap cable, check firmware"]
    C -- no --> D{"CRC errors high?"}
    D -- yes --> CRC["Scope the end-face<br/>→ clean → re-inspect<br/>→ clear counters, watch 5 min"]
    D -- no --> E{"Speed below<br/>expected?"}
    E -- yes --> SP["Check optic part number and<br/>switch port config"]
    style TOR fill:#3a1414,stroke:#dc3c3d,color:#fff
```

## The inspect, clean, inspect habit

Fibre connectors are tiny: a single speck of dust on the core can wreck a 25G link.

1. **Inspect** the end-face with a fibre scope.
2. **Clean** with a one-click cleaner (or lint-free wipe and approved solvent).
3. **Inspect again.** Only plug in a clean connector.

## Verify and close

- Link up at the expected speed on both the host and the switch side.
- Error counters cleared and still at zero after five minutes of traffic.
- Rx optical power is healthy, around -1 to -3 dBm in this simulation.

## Learn

Repeat offenders usually come down to cable routing, pinch points in cable management
arms, mixed spares bins (10G and 25G optics look the same), or skipped cleaning.

## Slow failures: optic drift (`OPTIC_DOM_DRIFT`, SEV4)

Not every problem starts with errors. Optics report their own light levels (DOM, digital
optical monitoring). When rx power slides from about -2 dBm towards -7 dBm while CRC
errors are still zero, the link is fine today but the margin is going. Plan the fix for the
next visit: clean both ends, read the level again, and swap the optic if it stays low.

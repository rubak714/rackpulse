# Runbook: BMC not responding

> 💬 **Rubaiya's note:** The BMC is the server's quiet assistant. I learned you check it before you assume the whole box is dead.

**Fault code:** `BMC_UNRESPONSIVE` (SEV3)
**Hazards:** ESD · **Checklist:** `rackpulse safety BMC_UNRESPONSIVE`

## What it means

The server itself is fine and still serving customers. But its BMC (the small management
computer inside it) stopped answering, so we cannot see its sensors, read its logs or power
cycle it remotely. If a real fault happens now, nobody will know.

## Diagnose

```mermaid
flowchart TD
    A["BMC not answering"] --> B{"Is the host itself<br/>healthy and serving?"}
    B -- no --> H["Treat as a host outage first"]
    B -- yes --> C{"Management cable and<br/>switch port link up?"}
    C -- no --> L["Reseat or swap the<br/>management cable"]
    C -- yes --> R["Cold reset the BMC only<br/>(not the host)"]
    R --> D{"Answering now?"}
    D -- yes --> V["Check event log space,<br/>clear or rotate it"]
    D -- no --> P["Plan a drain and a full<br/>power cycle of the host"]
```

## Verify and close

- The BMC answers, sensors read normally, and the event log has free space.

## Learn

A full event log is a common reason a BMC hangs. Automatic log rotation prevents it.

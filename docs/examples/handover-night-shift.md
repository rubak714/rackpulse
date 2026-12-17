# Shift hand-over · DC01 · 2026-12-17 03:00

From: Outgoing shift

**In one line:** 8 open incidents, 1 SEV1, 4 breached, 1 at risk.

**Go first:** INC-DC01-0008 at rack B03. Treat as a facilities event: escalate to the cooling/mechanical team now.

## Rack-level events

- **rack B03**: Rack-wide high inlet temperature: cooling or containment problem (20 alarms folded in)

## Already breached

| Incident | Sev | Where | What | Time left | Status |
|---|---|---|---|---|---|
| INC-DC01-0001 | SEV2 | dc01-b02-u30/CPU1 | CPU running hot and throttling | -7h 07m | acknowledged |
| INC-DC01-0002 | SEV2 | dc01-a03-u38/PSU-A | PSU has no input power: suspect cord, PDU outlet or upstream feed | -5h 22m | acknowledged |
| INC-DC01-0004 | SEV2 | dc01-b04-u14/PSU-A | Power supply failed: server running on a single PSU | -2h 53m | acknowledged |
| INC-DC01-0006 | SEV2 | dc01-a04-u22/D2 | Disk failed: SMART fail and media errors, array running degraded | -38m | acknowledged |

## Will breach in the next 4h

| Incident | Sev | Where | What | Time left | Status |
|---|---|---|---|---|---|
| INC-DC01-0007 | SEV2 | dc01-a01-u34/PSU-A | PSU has no input power: suspect cord, PDU outlet or upstream feed | 24m | acknowledged |
| INC-DC01-0008 | SEV1 | rack B03 | Rack-wide high inlet temperature: cooling or containment problem | 57m | acknowledged |

## Waiting (on track)

| Incident | Sev | Where | What | Time left | Status |
|---|---|---|---|---|---|
| INC-DC01-0003 | SEV3 | dc01-a02-u34/BMC | BMC not responding: server runs fine, but we are blind to it | 16h 03m | acknowledged |
| INC-DC01-0005 | SEV4 | dc01-b04-u34/NIC0 | Optic light level drifting low: link still clean, but not for long | 67h 11m | acknowledged |

## Parts

- Every job that needs a part has one on the shelf.

## Be careful with

- **Hot aisles can exceed 40°C during a cooling event.** Limit time in the hot aisle and take breaks in the cold aisle.
- **Electrostatic discharge can silently damage components.** Wrist strap clipped to a bare-metal ground point and tested.
- **Heatsinks and DIMMs stay hot after power-down.** Let components cool for a few minutes before handling.
- **Live power inside the rack.** Identify which PDU feed powers what before touching any cord.

## Notes for the next shift

- _Spares used, parts on order, anything odd you noticed, near misses._


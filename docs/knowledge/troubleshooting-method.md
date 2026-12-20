# Troubleshooting method

> 💬 **Rubaiya's note:** Cheapest check first. I wish I had known this rule before every printer I ever fought.

Good troubleshooting is less about knowing every answer and more about having a method
that finds the answer reliably, even when you are tired.

## A repeatable loop

```mermaid
flowchart LR
    O["1 · Observe<br/>what exactly is wrong?<br/>since when?"] --> S["2 · Scope<br/>one part, one host,<br/>one rack, one hall?"]
    S --> H["3 · Hypothesise<br/>most likely cause<br/>first, cheapest check first"]
    H --> T["4 · Test<br/>change ONE thing"]
    T --> V{"5 · Verify<br/>fixed?"}
    V -- no --> H
    V -- yes --> D["6 · Document<br/>ticket, RCA, runbook"]
```

- **Scope first.** "One host" and "a whole rack" lead to completely different causes. This
  is the idea behind RackPulse's correlation pass.
- **Cheapest check first.** Reseat and clean before you replace. Replace the cable before the
  optic, the optic before the NIC, the NIC before the motherboard.
- **One change at a time.** Otherwise you will never know what fixed it.
- **Verify with data**, not with "looks fine". Counters cleared and still at zero, readings
  back to baseline.

## The five whys

Ask "why?" until you reach something a process change can fix. The first answer is
usually the symptom; the fifth is usually a gap in a checklist, a tool or a handover.
Stop when the answer is something you can own and change.

## The fishbone (Ishikawa) diagram

When a problem has many possible contributing causes, sort them onto six "bones":
**Equipment, Environment, Materials, Method, Measurement, People**. It stops the team
from fixating on the first cause it finds. `rackpulse rca` draws one for every incident.

## Numbers people will ask about

| Term | Meaning |
|---|---|
| **SLA** | Service level agreement: the promised response and resolve times |
| **MTTR** | Mean time to repair: how long, on average, from failure to fixed |
| **MTBF** | Mean time between failures: how long a part typically runs before failing |
| **RMA** | Return merchandise authorisation: sending a failed part back to the vendor |
| **Blast radius** | How many customers or systems are affected by one failure |

## Self-check

1. You swapped a cable and an optic at the same time and the link came back. What is wrong
   with that, and what will the RCA say?
2. Write five whys for "the hot aisle door was left open".
3. Why does severity matter more than lateness when ordering a queue?

# 08 · SLAs and triage

> 💬 **Rubaiya's note:** SLAs turned priorities into a clock. Now I cannot look at a to-do list without asking what breaches first.

## What I did not know

What an SLA is in daily work, and how you decide what to fix first when many things break.

## What I understand now

- An **SLA** is a promise about time. Each incident gets a **respond** deadline and a
  **resolve** deadline.
- **Severity** is about impact. A whole rack down hurts more customers than one slow disk.
- So the order is: severity first, then how close it is to breaching, then time left.
- An incident with less than 25% of its time left is **at risk**. Warning early is the
  whole point.

## Where it lives in the code

`sla.py` has the clock. `triage.py` has `priority_key`, which returns a tuple. Python
compares tuples from left to right, so severity always wins. I did not know that trick
before this project.

## How I checked it

`test_severity_beats_lateness` puts a very late SEV3 next to a fresh SEV1, and the SEV1
must come first.

## Still learning

How real teams balance planned work (like disk swaps) with emergencies during one shift.

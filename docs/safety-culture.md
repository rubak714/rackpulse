# Safety culture

> 💬 **Rubaiya's note:** Stop the job if it feels wrong. I want to be the new person who asks the question, not the one who guesses.

Fast repairs are great. Fast repairs that send someone home hurt are a failure, every time.
This page shows how safety is built into RackPulse and why I put it in the code, not only
in the docs.

## Three promises

1. **No ticks, no repair.** Every fault produces a checklist from its hazards, and
   `SafetyGate.require_cleared()` refuses to start a repair while any item is open. The
   code makes the safe path the only path.
2. **Anyone can stop work.** "Stop-work authority" is the fourth line of *every* checklist,
   on purpose. If it feels wrong, stop and escalate. Nobody will mind, and if they do, that
   is the thing to fix.
3. **Blameless learning.** Every RCA opens with a blameless note. We fix systems and
   processes, not people, because people who fear blame hide near misses, and near misses
   are the cheapest lessons there are.

## Hazards RackPulse knows about

```mermaid
mindmap
  root((Safe repair))
    Electrical
      Identify the feed first
      Never open a PSU or PDU
      Arc flash is facilities only
      LOTO by the electrical lead
    ESD
      Wrist strap tested
      Parts stay bagged
    Laser
      Never look into an optic
      Cap every fibre
      Scope, not eyes
    Heat
      Hot surfaces after power-down
      Heat stress in hot aisles
      Buddy system
    Mechanical
      Fans catch fingers and hair
      Two-person lifts
      Server lift above team limit
    Environment
      Floor tiles in place
      Aisle doors closed
      Know the EPO and exits
```

## The hierarchy of controls, in data hall terms

The best fix removes the hazard; PPE is the last line, not the first.

| Level | What it means here | Example |
|---|---|---|
| Eliminate | Remove the hazard | Hot-swap parts so the server never needs opening live |
| Substitute | Swap for something safer | DAC cables instead of optics for short runs (no laser) |
| Engineer | Build it in | Containment door alarms, retention clips on power cords |
| Administrative | Rules and training | Checklists, LOTO, two-person lift rule, this tool |
| PPE | Last line of defence | ESD strap, safety glasses, safety shoes, gloves |

## Near misses count

If something *almost* went wrong (a cable nearly snagged, a tile left open, a door
propped), write it up. Near misses cost nothing and teach as much as an incident.
The [hands-on lab log](hands-on-lab/README.md) has a section for exactly this.

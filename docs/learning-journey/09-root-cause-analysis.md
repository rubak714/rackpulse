# 09 · Root cause analysis

> 💬 **Rubaiya's note:** Blameless RCA was new to me, and it is the idea I liked most. Fix the process, not the person.

## What I did not know

I knew "five whys" as a phrase, but not how to use it so it ends at something useful.

## What I understand now

- **Five whys**: keep asking "why?" until the answer is something a process change can
  fix. The first answer is usually the symptom. The last one is usually a missing step in
  a checklist, a tool or a hand-over.
- **Fishbone (Ishikawa)**: put possible causes on six "bones" (Equipment, Environment,
  Materials, Method, Measurement, People) so the team does not stop at the first cause.
- **Blameless**: we fix systems, not people. People who are afraid of blame hide near misses.

## Where it lives in the code

Every fault in `faults.py` has exactly five whys, a fishbone and prevention actions. A test
fails the build if any are missing. `rca.py` turns them into a Markdown report with a
Mermaid diagram.

## How I checked it

I read the [example RCAs](../examples/) and tried writing my own five whys for things at
home before reading the answer in the catalogue.

## Still learning

Writing an RCA for a real event. Lab exercise 13 is exactly that.

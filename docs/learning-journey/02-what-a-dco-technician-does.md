# 02 · What a DCO technician does

## What I did not know

I thought data center work was mostly "replace broken parts". That is part of it, but it
is not the whole job.

## What I understand now

The job ad lists four things, and each one became a part of RackPulse:

| The job says | What it really means | Where it lives in RackPulse |
|---|---|---|
| Diagnose hardware and network problems, then repair | Find which part failed and prove it with evidence | `diagnostics.py`, runbooks |
| Troubleshoot within SLAs | Work on the right thing first, and in time | `sla.py`, `triage.py` |
| Root cause analysis of failures | Find out *why* so it does not happen again | `rca.py` |
| Safety culture | Never get hurt, never hurt someone else | `safety.py` |

It also includes rotating shifts, on-call, and lifting heavy equipment. That is why the
default scenario is a night shift, and why manual handling is in the safety checklists.

## How I checked it

I mapped every line of the job description to a module, and if a line had no module I
asked myself why. That is how the safety gate got added early and not at the end.

## Still learning

What a real shift hand-over looks like, and how teams track spare parts on site.

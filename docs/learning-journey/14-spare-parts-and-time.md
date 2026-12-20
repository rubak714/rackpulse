# 14 · Spare parts and time

> 💬 **Rubaiya's note:** Spares and time are where logistics meets engineering. I did not expect to enjoy inventory this much.

## What I did not know

That knowing what broke is only half the job. If the shelf has no spare, the fix waits,
however urgent it is.

## What I understand now

- Parts should go to the **most urgent job first**. In RackPulse the parts are reserved in
  triage order, so a SEV2 disk swap gets the last disk before a SEV3 one does.
- Some jobs need **no part at all**: a loose power cord, a dirty fibre, a BMC reset, or a
  facilities job like a hot aisle. Spotting that saves parts and time.
- If a part is missing, the honest answer is "order it and tell the next shift", which is
  why the hand-over report now has a parts section.
- Time keeps moving. The `replay` command moves the clock forward hour by hour and shows
  which SLAs go red if nobody acts. Seeing four breaches turn into six in one hour made the
  idea of SLAs feel much more real to me.

## Where it lives in the code

`spares.py` (`plan_parts`), the parts section in `handover.py`, and `triage.replay`.

## How I checked it

`test_most_urgent_job_gets_the_last_part` gives one disk to two jobs and checks the SEV2
wins. `test_replay_shows_breaches_as_the_clock_moves` checks that an incident goes red at
the right step.

## Still learning

How real sites track spares, reorder levels and RMA returns.

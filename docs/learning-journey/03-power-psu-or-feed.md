# 03 · Power: PSU or feed?

> 💬 **Rubaiya's note:** First time I understood why ten dead PSUs are usually one dead feed. Excited to see an A and B feed in person.

## What I did not know

I did not know servers have **two** power supplies, or that each one is fed from a
different power path (A and B). I also did not know what a PDU was.

## The question that changed how I think

"If a PSU reports 0 W output, is the PSU broken?"

My first answer was yes. The real answer is: **check if it has input power first.** A PSU
with no power coming in looks exactly like a dead PSU from the server's side.

## What I understand now

- One PSU with no input: check the cord, the clip, the PDU outlet.
- Every PSU on side B in one rack with no input at the same time: the PDU or its breaker
  failed. That is a SEV1 and a job for facilities, not a PSU swap.
- Never open a PSU or a PDU. Swap the whole unit, or call the electrical team.

## Where it lives in the code

In `diagnostics.py`, the `_psu` rule checks input voltage **before** it checks PSU status.
That order is the whole lesson in two `if` statements. Then `correlate_rack` folds many
input-loss alarms into one `RACK_PDU_FEED_LOST`.

## How I checked it

`rackpulse scan --scenario pdu-feed-b --check` shows one finding, not ten. And
`test_two_lonely_failures_do_not_blame_the_rack` checks that two random PSU problems are
not wrongly blamed on the rack.

## Still learning

How UPS systems and generators take over during a grid failure, in more detail.

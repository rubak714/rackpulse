# 07 · Memory and ECC

> 💬 **Rubaiya's note:** First time I learned what an ECC error really is. Cannot wait to see one onsite, and swap the DIMM safely.

## What I did not know

That server memory can fix its own small errors, and that this can still be a warning sign.

## What I understand now

- **ECC memory** stores extra bits so it can correct single-bit errors.
- A few corrected errors a day is normal background noise.
- Thousands a day means the memory stick (DIMM) is failing. A **correctable storm** often
  comes right before an **uncorrectable** error, and that crashes the server.
- Memory swaps need the server drained and powered off, and the slot has to be identified
  from the error log, not guessed.

## Where it lives in the code

The `_dimm` rule, the simulator's small background ECC noise in `_add_noise` (so healthy
memory is not always a perfect 0), and the memory runbook.

## How I checked it

`DIMM_CORRECTABLE_ECC` and `DIMM_UNCORRECTABLE_ECC` are both in the ground-truth tests.

## Still learning

Running a full memory test on real hardware (lab exercise 3).

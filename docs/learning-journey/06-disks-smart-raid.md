# 06 · Disks, SMART and RAID

> 💬 **Rubaiya's note:** First time I read SMART attributes properly. Next: read them on my own laptop and put the screenshot on the proof page.

## What I did not know

What SMART counters mean, and why a single failed disk is urgent even when nothing is down.

## What I understand now

- **Reallocated sectors**: bad spots the disk already replaced with spares. Rising means
  "replace me soon".
- **Pending sectors**: bad spots not fixed yet. Often worse news.
- **RAID** lets one disk fail without losing data. But after one failure the array is
  **degraded**. One more failure before the rebuild finishes and data is lost. That is why
  `DISK_FAILED` is a SEV2.
- Always check the serial number before you pull a disk. Pulling the wrong disk from a
  degraded array is the worst way to turn SEV2 into data loss.

## Where it lives in the code

The `_disk` rule and the thresholds `DISK_REALLOCATED_WARN` and `DISK_PENDING_WARN` at the
top of `diagnostics.py`.

## How I checked it

The parametrised test `test_every_component_fault_is_diagnosed_from_telemetry_alone`, and
reading the disk runbook flowchart.

## Still learning

Reading real `smartctl -a` output (lab exercise 4) and building a software RAID 1 and
pulling a disk on purpose (lab exercise 6).

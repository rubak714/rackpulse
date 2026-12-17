# 🔧 Hands-on lab log

Code teaches you the *logic* of troubleshooting. Your hands teach you everything else: how a
DIMM latch feels when it clicks, how stiff a fresh drive caddy is, how easy it is to grab
the wrong cable.

This folder is where I log **real practice that I actually did**, on real hardware, with
the date, the steps, photos and what I learned. Nothing goes in here that did not happen.

## How it works

1. Pick an exercise from the list below (or invent one).
2. Copy [`TEMPLATE.md`](TEMPLATE.md) to `entries/YYYY-MM-DD-short-name.md`.
3. Do the job, **safely**, taking photos as you go (into `photos/`).
4. Fill in the entry honestly, including what went wrong. Those are the best parts.
5. Tick it off in the progress table, and add a dated screenshot to the
   [proof page](proof.md).

## Practice exercises

Cheap or free ways to build real hardware experience. An old desktop PC, a laptop and a
basic toolkit cover most of them.

| # | Exercise | Skills it builds | Maps to RackPulse | Done |
|---|---|---|---|---|
| 1 | Open a desktop PC, identify every component, put it back together | Component identification, ESD habits | `models.py` | ☐ |
| 2 | Remove and reseat RAM; boot with one stick, then both | DIMM handling, POST, slot layout | `DIMM_*` | ☐ |
| 3 | Run a full memory test (e.g. MemTest86 or memtest86+) | Memory diagnostics, patience | `DIMM_CORRECTABLE_ECC` | ☐ |
| 4 | Read SMART data with `smartctl -a` (or CrystalDiskInfo on Windows) | Disk health interpretation | `DISK_*` | ☐ |
| 5 | Swap a disk and reinstall or clone an OS onto it | Disk replacement, boot order | `DISK_FAILED` | ☐ |
| 6 | Build a software RAID 1 (e.g. `mdadm` on Linux), pull a disk, rebuild | Redundancy, degraded arrays, rebuilds | `DISK_FAILED` | ☐ |
| 7 | Crimp an RJ45 cable and test it with a cable tester | Pinouts (T568B), physical layer | `NIC_*` | ☐ |
| 8 | Check link speed and error counters with `ethtool` / `ip -s link` | NIC diagnostics | `NIC_CRC_ERRORS`, `NIC_SPEED_MISMATCH` | ☐ |
| 9 | Clean and replace a CPU cooler's thermal paste; compare temps before/after | Thermal management, torque pattern | `CPU_THERMAL_THROTTLE` | ☐ |
| 10 | Replace a case fan; watch temps and fan speeds in the BIOS or `sensors` | Cooling, airflow direction | `FAN_FAILED` | ☐ |
| 11 | Test a PSU with a PSU tester or multimeter (never open it) | Power safety, voltage rails | `PSU_*` | ☐ |
| 12 | Set up a small home network: router, switch, two devices, static IPs | Layers 1 to 3, addressing | `RACK_TOR_DOWN` | ☐ |
| 13 | Write a five-whys RCA for something that broke at home | Root cause thinking | `rca.py` | ☐ |

> **Safety first, even at home.** Unplug and discharge before opening anything, use an ESD
> strap or touch a grounded metal part, never open a power supply, and keep a clear,
> well-lit workspace. If something feels unsafe, stop.

## Progress

| Date | Exercise | Entry |
|---|---|---|
| | *Your first entry goes here* | |

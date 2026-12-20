# Server hardware

> 💬 **Rubaiya's note:** I knew the theory of these parts. Seeing how they fail in a data center was the new part.

## The anatomy of a rack server

A rack server is a PC that has been redesigned for one thing: running 24/7 in a room
full of identical machines, where any broken part can be swapped quickly.

| Part | What it does | How it fails | What you see |
|---|---|---|---|
| **CPU** | Runs the code | Overheating, rarely outright failure | High temperature, throttling, machine-check errors (MCE) |
| **DIMMs (memory)** | Working memory, with ECC | Failing cells | Correctable ECC counts rising, then uncorrectable errors and crashes |
| **Disks (HDD/SSD)** | Persistent storage | Media wear, mechanical failure, SSD wear-out | SMART reallocated/pending sectors, media errors, drive drops from the array |
| **PSUs (×2)** | Convert AC to DC, redundant | Capacitor ageing, fan failure, or no input | PSU status fault, zero output, or zero input voltage |
| **Fans** | Push air front to back | Bearings wear out, dust | 0 rpm, other fans ramping up |
| **NIC + optic/DAC** | Network connection | Dirty or damaged optics, bad cables, port faults | Link down, CRC errors, flapping, wrong speed |
| **Motherboard** | Connects everything | Rarer; often the last thing to suspect | Fails POST, components missing |
| **BMC** | Small management computer inside the server | Hangs, needs a reset | Out-of-band management unreachable while host is fine |

### FRUs: field-replaceable units

A **FRU** is any part designed to be swapped on site: disks, PSUs, fans, DIMMs, NICs,
optics, sometimes whole motherboards. Many are **hot-swappable** (disks, PSUs, fans), so you
can replace them with the server still running. Others (DIMMs, CPUs) need the server
drained and powered down first.

## The BMC: the server's own medic

The **Baseboard Management Controller** is a tiny separate computer on the motherboard with
its own network port. It keeps running even when the main server is off, and it lets
you read sensors, see the **System Event Log (SEL)**, power-cycle the server and open a
remote console. Standards you will hear about: **IPMI** (older) and **Redfish** (modern, REST).
RackPulse's telemetry is a simplified version of what a BMC reports.

## SMART

**Self-Monitoring, Analysis and Reporting Technology** is built into disks. Key counters:

- **Reallocated sectors**: bad areas the drive has already swapped for spares. A rising
  count is an early warning.
- **Pending sectors**: areas the drive could not read and has not fixed yet. Often worse news.
- **Media errors / uncorrectable errors**: reads that failed outright.
- **Overall health**: PASSED or FAILED. When this says FAILED, believe it.

On Linux you can read SMART with `smartctl -a /dev/sdX` (from `smartmontools`).

## RAID and redundancy

**RAID** combines disks so one can fail without losing data. RAID 1 mirrors two disks;
RAID 5 and 6 spread parity across several disks (RAID 6 survives two failures); RAID 10
mirrors and stripes. Large cloud fleets often use **erasure coding** across many servers
instead, but the principle is the same: when one disk fails, the set is **degraded**, and
a second failure before the rebuild finishes is what loses data. That is why
`DISK_FAILED` is a SEV2 even though nothing is down yet.

## ECC memory

**Error-correcting code** memory stores extra bits so it can fix single-bit errors and
detect double-bit errors. Corrected errors are logged but harmless; a fast-growing count
means a DIMM is dying. An uncorrectable error usually triggers a **machine check** and
the OS stops the host to protect data.

## POST and the boot sequence

When a server powers on it runs **POST** (power-on self-test): CPU, memory, then devices.
A server that fails POST often shows beep codes, LED codes or messages in the BMC event
log, which tell you which part to check first.

## Self-check

1. A server's PSU-B shows zero output, but its input voltage is 0 V too. Is the PSU broken?
2. Why is a single failed disk a SEV2 when every customer is still being served?
3. What is the difference between reallocated and pending sectors?
4. Why should a correctable ECC storm lead to action, if every error is being corrected?
5. Which parts can you hot-swap, and which need the host drained first?

# RackPulse by the numbers

> 💬 **Rubaiya's note:** I asked for numbers I could defend, so every one here comes from a command you can run yourself.

Every number on this page comes from one command. You can run it yourself and get
the same counts:

```bash
rackpulse benchmark --seeds 50 --markdown out/results.md
```

The table below is that file, pasted in as it came out.

That runs all 5 practice scenarios with seeds 0 to 49: **250 simulated shifts** on a
hall of 8 racks, 80 servers and 1,440 monitored parts each. Every shift is scored
against the simulator's ground truth, the list of parts it really broke.

## Results

| Scenario | Runs | Faults injected | Raw alarms | Incidents opened | Noise cut | Precision | Recall | Right job first | Median scan |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `quiet-shift` | 50 | 150 | 150 | 150 | 0% | 100% | 100% | 50/50 | 0.2 ms |
| `night-shift` | 50 | 400 | 1050 | 400 | 62% | 100% | 100% | 50/50 | 0.2 ms |
| `pdu-feed-b` | 50 | 50 | 500 | 50 | 90% | 100% | 100% | 50/50 | 0.2 ms |
| `hot-aisle` | 50 | 50 | 1000 | 50 | 95% | 100% | 100% | 50/50 | 0.2 ms |
| `tor-down` | 50 | 50 | 500 | 50 | 90% | 100% | 100% | 50/50 | 0.2 ms |
| **All** | **250** | **700** | **3200** | **700** | **78%** | **100%** | **100%** | **250/250** | **0.2 ms** |

_Measured with Python 3.13.18 on x86_64. Counts are exact and the same on every machine; scan times depend on the computer._

## What each column means

| Column | Plain meaning |
|---|---|
| Raw alarms | Component alarms the hall throws before anyone thinks. One dead PDU feed makes every server in the rack shout. |
| Incidents opened | Tickets RackPulse actually opens after folding rack-wide events into one root cause. |
| Noise cut | `1 - incidents / raw alarms`. How much shouting a technician does not have to read. |
| Precision | Of the incidents opened, how many were real faults. |
| Recall | Of the real faults, how many got an incident. |
| Right job first | Shifts where the top of the queue is the most severe fault that was really injected. |
| Median scan | Time to diagnose the whole hall once, on the machine that ran it. |

## How to read this honestly

* **100% is a consistency check, not a real-world accuracy claim.** The simulator and
  the rules were written together, so the rules should catch what the simulator
  breaks. The useful part is that the benchmark would show it immediately if a change
  broke a rule, and the test suite fails if precision or recall ever drop.
* **The noise cut is the interesting number.** On rack-wide events (a lost PDU feed, a
  dead top-of-rack switch, a hot aisle) about 9 or 10 out of 10 alarms are symptoms of
  one cause. On a quiet shift there is nothing to fold, so the cut is 0%, and that is
  the correct answer.
* **Real hardware is messier.** Sensors lie, faults overlap and logs go missing. The
  `rackpulse check smart` and `rackpulse check nic` commands run the same rules on real
  `smartctl` and `ethtool` output, and that is where I want to test them next.
* **Scan time depends on the computer.** The counts above are exact on every machine.

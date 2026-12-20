# Runbooks

> 💬 **Rubaiya's note:** Runbooks I wrote while learning. I fully expect a real technician to improve every one of them.

Runbooks are what you reach for when an alarm goes off and your brain is still waking up.
Each one follows the same shape so you never have to hunt for the bit you need:

1. **Before you touch anything**: safety, and how to make sure it is the right box.
2. **Diagnose**: a flowchart from symptom to cause, cheapest check first.
3. **Repair**: the physical steps.
4. **Verify and close**: how you *know* it is fixed.
5. **Learn**: what goes into the RCA.

| Runbook | Fault codes | Typical severity |
|---|---|---|
| [Disks and storage](disk-replacement.md) | `DISK_PREDICTIVE_FAIL`, `DISK_FAILED` | SEV3, SEV2 |
| [Power: PSUs, cords and feeds](power.md) | `PSU_FAILED`, `PSU_INPUT_LOST`, `RACK_PDU_FEED_LOST` | SEV2, SEV1 |
| [Network links and optics](network-links.md) | `NIC_*`, `OPTIC_DOM_DRIFT`, `RACK_TOR_DOWN` | SEV4 to SEV1 |
| [Memory (ECC)](memory-ecc.md) | `DIMM_CORRECTABLE_ECC`, `DIMM_UNCORRECTABLE_ECC` | SEV3, SEV2 |
| [Thermal: fans, CPUs and cooling](thermal.md) | `FAN_FAILED`, `CPU_THERMAL_THROTTLE`, `RACK_HOT_AISLE` | SEV3 to SEV1 |
| [BMC not responding](bmc.md) | `BMC_UNRESPONSIVE` | SEV3 |

> **Golden rule:** one change at a time, and test after each one. If you swap the cable,
> the optic and the NIC all at once and it works, you have fixed it but you have learned nothing,
> and the RCA will say "unknown".

Every runbook pairs with a safety checklist you can print:

```bash
rackpulse safety DISK_FAILED --markdown out/checklists/disk.md
```

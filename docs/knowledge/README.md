# Knowledge base: the concepts behind RackPulse

> 💬 **Rubaiya's note:** My notebook, cleaned up. Written so the version of me from a month ago could follow it.

Writing a diagnostics engine forces you to understand *why* hardware fails, not just that
it does. These notes collect the concepts I needed to build each part of RackPulse, written
as study notes so anyone (including future me before an interview) can learn from them.

| Topic | What is inside |
|---|---|
| [Server hardware](server-hardware.md) | Anatomy of a server, FRUs, BMC/IPMI, SMART, RAID, ECC memory, POST |
| [Networking for the data hall](networking.md) | OSI layers for technicians, ToR/leaf-spine, optics vs. DAC, CRC errors, fibre care |
| [Power and cooling](power-and-cooling.md) | A/B feeds, PDUs, UPS, N+1, hot/cold aisle containment, inlet vs. CPU temperature |
| [Troubleshooting method](troubleshooting-method.md) | A repeatable method, the five whys, fishbones, MTTR/MTBF, SLAs |

Each page ends with **self-check questions**. If you can answer them out loud without
looking, you really know the material.

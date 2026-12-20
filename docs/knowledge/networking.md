# Networking for the data hall

> 💬 **Rubaiya's note:** My M.Sc. was in networks, so optics and link errors felt like meeting old friends in work clothes.

## The OSI model, the way a technician uses it

You do not need to recite all seven layers. You need to know where to start looking,
which is almost always **at the bottom**.

| Layer | Name | In the data hall | Typical check |
|---|---|---|---|
| 1 | Physical | Cables, optics, DACs, light levels, LEDs | Is the link light on? Rx power? Clean end-face? |
| 2 | Data link | Ethernet frames, MAC addresses, VLANs, CRC | CRC/FCS error counters, flaps |
| 3 | Network | IP addresses, routing | Can it ping its gateway? |
| 4+ | Transport and up | TCP, applications | Usually someone else's problem at 3am |

Most physical repairs in a data center live in layers 1 and 2.

## How a rack is wired

```mermaid
flowchart TB
    S1["Spine switches"] --- L1["Leaf / aggregation"]
    S1 --- L2["Leaf / aggregation"]
    L1 --- T1["ToR switch · rack A01"]
    L1 --- T2["ToR switch · rack A02"]
    L2 --- T1
    L2 --- T2
    T1 --- H1["server"] & H2["server"] & H3["server"]
    T2 --- H4["server"] & H5["server"]
```

Every server plugs into the **top-of-rack (ToR)** switch in its own rack. The ToR has
several **uplinks** to the layer above. In a **leaf-spine** design every leaf connects to
every spine, so there are many equal paths and losing one link is not an outage. Losing the
ToR itself, though, cuts off every server in the rack at once. That pattern (every host
down in the same second) is how RackPulse spots `RACK_TOR_DOWN`.

## Optics, DACs and fibre

- **Optical transceivers** (SFP28 for 25G, QSFP28 for 100G, and so on) turn electrical
  signals into laser light carried over fibre. They are used for longer runs.
- **DACs** (direct attach copper) are fixed copper cables with the connectors built in.
  They are cheap and have no laser, but they are short.
- **Rx power** is the light level the receiver sees, measured in dBm. Lower (more
  negative) means weaker. Around -40 dBm means no light at all.

## CRC errors

Every Ethernet frame carries a **CRC** (cyclic redundancy check). If the frame arrives
corrupted, the CRC does not match and the frame is dropped and counted. A climbing CRC
counter almost always means a **physical** problem: a dirty connector, a damaged cable,
or a failing optic. Combine it with low rx power and you can be fairly sure it is dirt or
damage on the fibre.

## Link flapping

A link that keeps going down and up is **flapping**. Each flap can disrupt traffic and
routing. Common causes: a loose connector or latch, a damaged cable, a marginal optic, or
occasionally a firmware bug.

## Speed and duplex

Both ends must agree on speed. A 25G port with a 10G optic plugged in will either stay
down or come up at 10G, and that is `NIC_SPEED_MISMATCH`. Check the optic part number
before you check anything clever.

## Useful commands (Linux)

| Command | Shows you |
|---|---|
| `ip link` / `ip -s link` | Link state and error counters |
| `ethtool eth0` | Negotiated speed, duplex, link detected |
| `ethtool -S eth0` | Detailed NIC statistics, including CRC errors |
| `ethtool -m eth0` | Optic diagnostics (DOM): temperature, Tx/Rx power |
| `ping`, `traceroute` / `mtr` | Reachability and path |

## Self-check

1. Ten servers in one rack all lost link at 02:14:07. Where do you go first, and why?
2. CRC errors are rising and rx power is -10 dBm. What are your first three steps?
3. Why is it safer to clean a fibre connector *every* time, even a brand new one?
4. What is the difference between an optic and a DAC, and when would you pick each?

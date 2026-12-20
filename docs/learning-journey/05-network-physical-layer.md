# 05 · The network physical layer

> 💬 **Rubaiya's note:** I knew the OSI model from university. Here layer 1 finally got its own chapter, with dirty optics included.

## What I did not know

What a CRC error is, what an optic is, and why people keep saying "clean the fibre".

## What I understand now

- Every server plugs into the **top-of-rack (ToR) switch** in its rack.
- An **optic** turns electrical signals into laser light for fibre. A **DAC** is a short
  copper cable with the connectors built in.
- A **CRC error** means a frame arrived broken. It is almost always physical: dirt, a
  damaged cable, or a bad optic.
- Low **rx power** (how much light arrives) plus CRC errors usually means a dirty or
  damaged fibre.
- If every server in a rack loses its link at the same second, it is the ToR switch.
- **Inspect, clean, inspect.** And never look into an optic. The laser is invisible.

## Where it lives in the code

The `_nic` rule in `diagnostics.py` checks link state, flaps, CRC errors and speed in that
order. When rx power is also low, the confidence goes up. That is my favourite small
detail.

## How I checked it

`test_low_rx_power_raises_crc_confidence` and the network runbook flowchart.

## Still learning

Hands-on: crimping and testing a cable is exercise 7 in my
[lab log](../hands-on-lab/README.md). I also want to learn to read `ethtool -m` optic data.

# Power and cooling

> 💬 **Rubaiya's note:** My B.Sc. in Electrical and Electronic Engineering finally meets a server room. A and B feeds made instant sense.

## Power: why everything comes in pairs

```mermaid
flowchart LR
    G["Grid"] --> UA["UPS A"] --> PA["PDU A"] --> PSA["PSU-A"]
    G --> UB["UPS B"] --> PB["PDU B"] --> PSB["PSU-B"]
    GEN["Generators"] -.-> UA & UB
    PSA --> SRV(["Server"])
    PSB --> SRV
    style PA fill:#24384d,stroke:#5b8ac2,color:#eef2f6
    style PB fill:#3d2a1a,stroke:#ff9900,color:#eef2f6
```

- Each server has two PSUs, each fed from a **different path (A and B)**: separate
  PDUs, separate breakers, ideally separate UPS systems. Lose one path and the server
  keeps running on the other.
- A **PDU** (power distribution unit) is the power strip in the rack. Smart PDUs report
  load per outlet or per phase, which is how you spot an overloaded feed before its
  breaker trips.
- A **UPS** bridges the seconds between a grid failure and the generators starting.
- **N+1** means you have one more unit than you need, so one can fail. **2N** means a full
  duplicate path.

**The key lesson:** if a single PSU loses input, check the cord and outlet. If *every* PSU
on the same side of a rack loses input at once, the feed is the problem, and that is a
facilities and electrical job, not a PSU swap.

## Cooling: following the air

![Hall airflow](../assets/hall-airflow.svg)

- Servers pull cool air in at the **front** and push hot air out of the **back**.
- Racks are lined up so fronts face fronts (**cold aisle**) and backs face backs
  (**hot aisle**).
- **Containment** (doors and roofs on one of the aisles) stops hot and cold air mixing.
- **Blanking panels** fill empty U spaces so hot air cannot sneak back through the rack.
- Cooling units (**CRAH/CRAC**) push cold air, often through a raised floor, and take hot
  air back.

### Inlet temperature versus component temperature

**Inlet temperature** is the temperature of the air going *into* a server. The ASHRAE
guidelines recommend roughly 18 to 27°C for most IT equipment. If inlet temperature is high,
the CPUs and disks will run hot regardless of how healthy they are, and fixing them is
pointless until the air is fixed. RackPulse checks the rack's median inlet temperature
before it blames any CPU.

## Self-check

1. Every PSU-B in rack B02 shows 0 V input. Which team do you call, and what do you *not* do?
2. What does a missing blanking panel do to airflow, and which fault can it lead to?
3. Explain N+1 versus 2N to a friend who is not technical.
4. A CPU is at 97°C. What is the first reading you check, and why?

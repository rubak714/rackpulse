# 04 · Cooling and airflow

> 💬 **Rubaiya's note:** Hot aisle, cold aisle, and why a missing blanking panel matters. I now look at every server photo for gaps.

## What I did not know

I did not know about hot aisles and cold aisles, or that **inlet temperature** is a
separate reading from CPU temperature.

## The question that changed how I think

"A CPU is at 97°C. Should I replace the thermal paste?"

Maybe. But first check the air going **into** the server. If the inlet is hot, every server
in that rack will look sick, and new paste fixes nothing.

## What I understand now

- Servers pull cold air in at the front and push hot air out at the back.
- Racks face each other so fronts share a cold aisle and backs share a hot aisle.
- Containment doors and blanking panels stop hot air from coming back around.
- A door left open or a missing blanking panel can heat up a whole rack.

## Where it lives in the code

`correlate_rack` checks the rack's median inlet temperature. At 30°C or more it reports
`RACK_HOT_AISLE` and folds all the CPU throttling alarms into it. The diagram in
`docs/assets/hall-airflow.svg` shows the air path.

## How I checked it

`rackpulse scan --scenario hot-aisle --check` and `rackpulse safety RACK_HOT_AISLE`, which
also taught me about heat stress for the people working in a hot aisle.

## Still learning

How the cooling units (CRAH/CRAC) are controlled, and what free cooling means.

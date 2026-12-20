# 10 · Safety culture

> 💬 **Rubaiya's note:** I have not worked on a live data center floor yet. When I do, safety is the first habit I want people to see in me.

## What I did not know

Most of the real hazards: arc flash, invisible laser light from optics, heat stress in hot
aisles, and how much static electricity can damage parts without any sign.

## What I understand now

- **ESD**: wear a tested wrist strap, keep parts in their bags until you install them.
- **Electrical**: find out which feed powers what before touching any cord. Never open a
  PSU or PDU.
- **Arc flash**: only qualified electrical staff near breakers and PDUs. **LOTO**
  (lockout/tagout) before any electrical work.
- **Laser**: never look into an optic or fibre end.
- **Heat, fans, lifting**: breaks in the cold aisle, hair and lanyards away from fans,
  two-person lifts for heavy equipment.
- **Stop-work authority**: anyone can stop a job that feels unsafe.
- The **hierarchy of controls**: remove the hazard first, PPE is the last line.

## Where it lives in the code

`safety.py`. The gate raises an error if any item is not ticked. I like that safety is
something the code *refuses* to skip, not only a nice paragraph.

## How I checked it

`test_repair_is_blocked_until_every_item_is_ticked` and
`test_stop_work_authority_is_always_on_the_list`.

## Still learning

Formal training. Reading about safety is not the same as being trained on site, and I know
that.

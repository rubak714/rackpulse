# Hands-on proof

> 💬 **Rubaiya's note:** Empty for now, and honest about it. Every row I fill in will be dated and done by me.

This page is for **evidence of practice I did myself, on my own devices.** It starts
empty on purpose. A row only gets filled in after I have actually done the exercise.

## Rules I follow for this page

1. Only real work goes here. No stock photos, no screenshots from the internet.
2. Every entry has a date, a screenshot or photo from my own device, and a link to the
   full lab entry.
3. Mistakes are kept in. A failed first try, plus what I learned, is worth more than a
   perfect story.
4. Anything that could identify my home or my private data is cropped out.

## Evidence

| # | Exercise | Date | Proof (screenshot / photo) | Lab entry |
|---|---|---|---|---|
| 1 | Open a PC and name every component | *not done yet* | | |
| 2 | Remove and reseat RAM, check POST | *not done yet* | | |
| 3 | Full memory test (memtest86+ or MemTest86) | *not done yet* | | |
| 4 | Read SMART data (`smartctl -a` or CrystalDiskInfo) | *not done yet* | | |
| 5 | Swap a disk and install an OS on it | *not done yet* | | |
| 6 | Software RAID 1: build, pull a disk, rebuild | *not done yet* | | |
| 7 | Crimp an RJ45 cable and test it | *not done yet* | | |
| 8 | Link speed and error counters (`ethtool`, `ip -s link`) | *not done yet* | | |
| 9 | New thermal paste, temps before and after | *not done yet* | | |
| 10 | Replace a case fan, check speeds | *not done yet* | | |
| 11 | Test a PSU with a tester or multimeter | *not done yet* | | |
| 12 | Small home network with static IPs | *not done yet* | | |
| 13 | Five-whys RCA for something that broke at home | *not done yet* | | |

## How to add a screenshot

1. Save the image in `docs/hands-on-lab/photos/`, named like `2026-12-20-smartctl.png`.
2. In the table, replace *not done yet* with the date and add
   `![smartctl output](photos/2026-12-20-smartctl.png)` in the proof column.
3. Link the full entry from `entries/`.
4. Commit it yourself: `git commit -m "Lab 04: read SMART data on my laptop"`.

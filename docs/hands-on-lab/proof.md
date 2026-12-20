# Planned hands-on practice: progress

> 💬 **Rubaiya's note:** Every row says *next* for now, and that is the honest truth. Each one gets a date only when I have really done it.

This is my **roadmap of hands-on practice**, and the place where proof goes once a row is
done. Today every row is *next*: I have not done these on real hardware yet.

🙋 **I am looking for volunteer chances to practise these**, for example at a repair café,
a school or charity IT day, or helping someone refurbish old PCs. If you know one, please
tell me.

## Rules I follow for this page

1. Only real work goes here. No stock photos, no screenshots from the internet.
2. Every entry has a date, a screenshot or photo from my own device, and a link to the
   full lab entry.
3. Mistakes are kept in. A failed first try, plus what I learned, is worth more than a
   perfect story.
4. Anything that could identify my home or my private data is cropped out.

## Roadmap and evidence

| # | Exercise | Date | Proof (screenshot / photo) | Lab entry |
|---|---|---|---|---|
| 1 | Open a PC and name every component | *next* | | |
| 2 | Remove and reseat RAM, check POST | *next* | | |
| 3 | Full memory test (memtest86+ or MemTest86) | *next* | | |
| 4 | Read SMART data (`smartctl -a` or CrystalDiskInfo) | *next* | | |
| 5 | Swap a disk and install an OS on it | *next* | | |
| 6 | Software RAID 1: build, pull a disk, rebuild | *next* | | |
| 7 | Crimp an RJ45 cable and test it | *next* | | |
| 8 | Link speed and error counters (`ethtool`, `ip -s link`) | *next* | | |
| 9 | New thermal paste, temps before and after | *next* | | |
| 10 | Replace a case fan, check speeds | *next* | | |
| 11 | Test a PSU with a tester or multimeter | *next* | | |
| 12 | Small home network with static IPs | *next* | | |
| 13 | Five-whys RCA for something that broke at home | *next* | | |

## How to add a screenshot

1. Save the image in `docs/hands-on-lab/photos/`, named like `2026-12-20-smartctl.png`.
2. In the table, replace *next* with the date (YYYY-MM-DD) and add
   `![smartctl output](photos/2026-12-20-smartctl.png)` in the proof column.
3. Link the full entry from `entries/`.
4. Commit it yourself: `git commit -m "Lab 04: read SMART data on my laptop"`.

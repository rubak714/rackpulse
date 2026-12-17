# My learning journey

I want to be open about how this project was made, because I think that is the most
useful thing I can share.

When I started RackPulse, I did not have hands-on experience in a data center. I knew some
IT basics, but a lot of data center words (PDU feeds, ToR switches, ECC
storms, SMART counters, LOTO) were new to me or only half clear.

I built this project together with **Claude**, an AI assistant, as my pair programmer and
teacher. My way of working was simple:

1. Ask the question I did not know the answer to, even if it felt like a basic question.
2. Get an explanation, then ask "why?" again until it made sense to me.
3. Put the idea into code, and look at the code until I could explain every line.
4. Check it: run the tests, run the CLI, break something on purpose and see what happens.
5. Write down what I learned, here, in my own words.

These pages are that record. Each one says what I did not know, what I understand now,
how I checked it, and what I still want to learn.

| # | Topic | The question that started it |
|---|---|---|
| 01 | [How I worked with Claude](01-how-i-worked-with-claude.md) | How do I use AI to learn, and not only to copy? |
| 02 | [What a DCO technician does](02-what-a-dco-technician-does.md) | What does this job really look like day to day? |
| 03 | [Power: PSU or feed?](03-power-psu-or-feed.md) | If a PSU shows 0 W, is the PSU broken? |
| 04 | [Cooling and airflow](04-cooling-and-airflow.md) | Why would a hot CPU not be the CPU's fault? |
| 05 | [The network physical layer](05-network-physical-layer.md) | What is a CRC error, and why is dirt the first suspect? |
| 06 | [Disks, SMART and RAID](06-disks-smart-raid.md) | Why is one dead disk a SEV2 if nothing is down? |
| 07 | [Memory and ECC](07-memory-and-ecc.md) | If ECC fixes the error, why worry? |
| 08 | [SLAs and triage](08-slas-and-triage.md) | How do you choose what to fix first? |
| 09 | [Root cause analysis](09-root-cause-analysis.md) | How do you find the real reason, not only the symptom? |
| 10 | [Safety culture](10-safety-culture.md) | What can actually hurt you in a data hall? |
| 11 | [Python and testing](11-python-and-testing.md) | How do I know my code is right? |
| 12 | [Git and GitHub](12-git-and-github.md) | What makes a repository look professional? |
| 13 | [What I still need to learn](13-what-i-still-need-to-learn.md) | What can a simulator not teach me? |

## Videos I study with

I keep a list of the videos I use to refresh each topic, with a column for what I took from
each one: [What I watched and learned](what-i-watched-and-learned.md). It is study, not
experience.

# 🤔 What would I do if...?

> 💬 **Rubaiya's note:** Interviewers love a "what would you do if" question. So I wrote my
> answers down before anyone asked. Think of your own answer first, then open mine.

These are honest answers from someone who has not worked a data center shift yet. They
come from what I learned while building RackPulse, from my engineering degree, and from a
lot of reading. They follow three rules: **safety first, ask when unsure, write it down.**

---

### 1. 🚨 It is 3am, a SEV1 fires, and I am the only one awake on my team.

<details>
<summary>My answer</summary>

First, I acknowledge it so the clock knows a human is on it. Then I check whether it is one
box or a whole rack, because ten alarms in one rack are usually one cause. I follow the
runbook, and if the runbook says escalate, I escalate right away. Waking someone at 3am is
not a failure. Waking them at 7am because I waited is.

</details>

### 2. ☕ Someone puts a coffee cup on top of a running server.

<details>
<summary>My answer</summary>

I ask them kindly to move it, and I move it myself if they have walked away. Liquids and
live hardware are not friends. No drama, no lecture, just a smile and "let us keep the
coffee in the break room, the servers are already running hot enough".

</details>

### 3. 🔀 Two alarms go off at the same time. Which one do I take?

<details>
<summary>My answer</summary>

Severity first, then the one closest to breaking its SLA. A dead rack beats a tired fan,
even if the fan alarm came first. If both are urgent, I tell my lead right away instead of
silently picking one. This is exactly what `rackpulse triage` practises.

</details>

### 4. ⏩ A senior colleague says "skip the safety checklist, it is a quick swap".

<details>
<summary>My answer</summary>

I say politely that I would like to do the checklist anyway, because it only takes a
minute. If they still push, I stop and ask our lead. I would rather be the new person who
asked one question too many than the person who got hurt. Every good safety culture
I read about says anyone can stop a job.

</details>

### 5. 🙊 I am asked a technical question and I do not know the answer.

<details>
<summary>My answer</summary>

I say "I do not know yet", then tell them how I would find out: the runbook, the vendor
documentation, or a colleague who knows. A confident wrong answer on a data center floor
is much more expensive than an honest "let me check".

</details>

### 6. 😬 I made a mistake. I pulled the wrong cable.

<details>
<summary>My answer</summary>

I put it back if that is safe, and I tell my lead straight away, even if nothing seems
broken. Then I write down what happened so we can fix the process, for example by
labelling ports better. Blameless RCA is about the system, not the person, but it only
works if people speak up fast.

</details>

### 7. 🔁 I swapped a disk, and the alarm is still there.

<details>
<summary>My answer</summary>

I do not swap another one straight away. I check that I swapped the right bay, that the
new disk is seated, and whether the array is rebuilding. If it still looks wrong, I look
one level up: the controller, the backplane, or the cable. The cheapest check comes first,
and guessing gets expensive.

</details>

### 8. 🔥 The whole aisle is getting hot.

<details>
<summary>My answer</summary>

That is not a server problem, it is a room problem. I do not start swapping fans. I tell the
facilities or cooling team right away, check for obvious things like an open door or a
missing blanking panel, and watch which servers get close to shutting down. One cause,
one ticket.

</details>

### 9. 🧘 It is a quiet shift and nothing is broken.

<details>
<summary>My answer</summary>

I enjoy it for exactly five minutes. Then I check my spare parts, tidy my workspace, read a
runbook I have not studied yet, and ask a colleague to show me something new. A quiet shift
is the best time to prepare for a loud one.

</details>

### 10. 💬 "Why should we hire you without hands-on experience?"

<details>
<summary>My answer</summary>

Because I am honest about where I stand and serious about closing the gap. I have an
electrical engineering degree, I have already learned the logic of the job, and I care a lot
about safety and doing things properly. I will not pretend to know something I do not. I
will ask, write it down, and not need to ask twice.

</details>

---

*Have a better answer? I would genuinely love to hear it. Open an issue and teach me.*

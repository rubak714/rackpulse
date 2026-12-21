# How this was built (the honest version)

> 💬 **Rubaiya's note:** I would rather be honest about how this was made than impressive about it. Ask me anything about it in an interview.

I would rather you hear this from me than guess it.

## Who did what

**Claude (an AI assistant by Anthropic) wrote most of the code, tests and documentation.**
That includes the Python modules, the test suite, the CI setup, the diagrams and the first
drafts of every doc page.

**What I did:**

- **Chose the goal.** I picked a Data Center Operations role as my target and
  decided the project had to show its core skills: hardware and network diagnosis, working
  within SLAs, root cause analysis, and safety culture.
- **Directed the work.** I set the requirements: original diagrams, GitHub best
  practices, a human tone, small real commits, and a private teaching guide for myself.
- **Set the honesty rules.** I asked for an open record of who did what, no fake
  experience claims, and a place to prove my real hands-on practice.
- **Set up and own the repository.** I created it, connected it, and I am responsible for
  everything in it.
- **Am learning every part of it.** I am working through a private, theory-to-code guide
  so I can explain any file, and I record what I learn in the
  [learning journey](learning-journey/README.md).

## Who decided what

The same table as in my other projects, so you can see which choices were mine.

| Decision | Whose | The reason behind it |
|---|---|---|
| Build for a data center operations role | **Me** | It is the job I want to grow into |
| Say openly that Claude wrote the code, close to the top of the README | **Me** | You should not have to guess |
| Never claim hands-on repair experience I do not have | **Me** | In this job people must be able to believe what I say |
| Plain words, my own tone, original diagrams | **Me** | It should sound like a person and not like a brochure |
| Two separate projects, one for servers and one for facilities | **Me** | They are two different jobs in the same building |
| Simulate the hall, with a seed for every shift | Claude | The same broken hall can be opened again, so results can be checked |
| Look at the whole rack before blaming single parts | Claude | Ten power supplies that fail together usually share one cause |
| Sort by severity first, then by time left | Claude | A dead rack hurts more than a late small job |
| Block a repair until the safety list is ticked | Claude | A checklist that can be skipped will be skipped |

## What I am doing next (and will mark here when done)

- [ ] Work through the [hands-on lab exercises](hands-on-lab/README.md) on my own PC and
      add [screenshot proof](hands-on-lab/proof.md) with dates
- [ ] Add my own fault mode to RackPulse, written and committed by me
- [ ] Be able to explain every module out loud without notes
- [ ] Study for a hardware certification (for example CompTIA A+)

When something on this list is done, I will tick it and link the commit or the lab entry.

## Why I am telling you this

Using AI is a normal part of building software now. What I want to show is not that I typed
every line. It is that I know what good looks like, I can direct the work towards it, I
check the results, and I learn fast. And I will not claim something I have not done.

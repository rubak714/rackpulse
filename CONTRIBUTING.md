# Contributing to RackPulse

> 💬 **Rubaiya's note:** I would love a second pair of eyes on any rule here, especially from someone who has done the job for real.

First of all: thank you. Whether you are fixing a typo, adding a fault you met at 3am,
or rethinking how triage works, you are very welcome here.

## Getting set up (about two minutes)

```bash
git clone https://github.com/rubak714/rackpulse.git
cd rackpulse
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
pytest
```

If everything is green, you are ready to go.

## How we work

- **One idea per pull request.** Small changes get reviewed quickly and merged with joy.
- **Tests come with the change.** If you add a fault, the existing parametrised tests will
  already check that it is fully documented. Run `pytest` and they will tell you what is missing.
- **Keep it dependency-free.** RackPulse should install on any laptop with plain Python.
  Dev tools (pytest, ruff) are fine; runtime dependencies need a really good reason.
- **Lint and format before you push:**

  ```bash
  ruff check src tests
  ruff format src tests
  ```

## Adding a new fault mode

This is the most valuable contribution of all, especially if it comes from real experience.

1. Add a `FaultMode` to `src/rackpulse/faults.py` with symptoms, repair steps, hazards,
   five whys, a fishbone and prevention actions.
2. If it is a component fault, add or extend a rule in `src/rackpulse/diagnostics.py` so the
   engine can spot it **from telemetry alone**. It must never read the catalogue to cheat.
3. Give it a weight in `COMPONENT_FAULT_WEIGHTS` so it shows up in random scenarios.
4. Run `rackpulse scan --check` with a few seeds. Precision and recall should stay at 100%.

## Writing style

Docs and messages here are written for people, by people. Be warm, be clear, explain the
*why*. Imagine you are onboarding a new colleague on their first night shift: no jargon
without an explanation, no blame, lots of encouragement.

## Commit messages

Use the imperative mood ("Add hot-aisle scenario", not "Added..."), keep the subject under
about 70 characters, and use the body to explain *why* the change was needed.

## Code of conduct

Please read our [Code of Conduct](CODE_OF_CONDUCT.md). In short: be kind, assume good
intent, and remember there is a human on the other side of every review.

# 11 · Python and testing

> 💬 **Rubaiya's note:** I learned that a test is a promise to future me. Future me is grateful.

## What I did not know

How to structure a Python project properly, and how tests can prove that the logic is right.

## What I understand now

- **Dataclasses** for simple data objects, **enums** for fixed lists of values.
- A **seed** makes random numbers repeatable, so the same broken hall can be replayed.
- **pytest**: every function that starts with `test_` runs, and `assert` must be true.
- **Parametrised tests** run one test for many inputs. One test checks all 17 faults.
- **Ground truth**: because the simulator remembers what it broke, I can measure the
  engine with precision and recall instead of just hoping.
- **ruff** for lint and formatting, so the style is the same everywhere.

## How I checked it

I changed a threshold on purpose and watched the tests fail, then put it back. That showed
me the tests really protect the logic.

## Still learning

Type checking with mypy, and writing tests *before* the code more often.

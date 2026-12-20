# Code written by Claude (AI). Idea and direction: Rubaiya. Each function has a plain-English line.
"""Tiny terminal styling helpers. No dependencies, respects NO_COLOR."""

# Rubaiya's note: Colours in the terminal, and a plain mode for anyone who cannot or does not want
# to rely on colour. Accessibility counts in the hall too.

from __future__ import annotations

import os
import sys

_CODES = {
    "bold": "1",
    "dim": "2",
    "red": "31",
    "green": "32",
    "yellow": "33",
    "blue": "34",
    "magenta": "35",
    "cyan": "36",
    "orange": "38;5;208",
}

SEVERITY_STYLE = {"SEV1": "red", "SEV2": "orange", "SEV3": "yellow", "SEV4": "blue"}
STATE_STYLE = {"breached": "red", "at-risk": "orange", "on-track": "green", "met": "green"}
HEALTH_STYLE = {"ok": "green", "degraded": "yellow", "failed": "red"}


class Style:
    """Adds terminal colours, or leaves text plain when colours are off."""

    def __init__(self, enabled: bool | None = None) -> None:
        """Decide whether to use colour, honouring NO_COLOR and FORCE_COLOR."""
        if enabled is None:
            if "NO_COLOR" in os.environ:
                enabled = False
            elif os.environ.get("FORCE_COLOR"):
                enabled = True  # handy for CI logs and screenshots
            else:
                enabled = sys.stdout.isatty()
        self.enabled = enabled

    def __call__(self, text: str, *styles: str) -> str:
        """Wrap text in colour codes, if colour is on."""
        if not self.enabled or not styles:
            return text
        codes = ";".join(_CODES[s] for s in styles)
        return f"\033[{codes}m{text}\033[0m"

    def severity(self, sev: str) -> str:
        """Colour a severity label."""
        return self(sev, "bold", SEVERITY_STYLE.get(sev, "bold"))

    def state(self, state: str) -> str:
        """Colour an SLA state."""
        return self(state, STATE_STYLE.get(state, "dim"))

    def health(self, health: str) -> str:
        """Colour a health label."""
        return self(health, HEALTH_STYLE.get(health, "dim"))


def bar(fraction: float, width: int = 12) -> str:
    """A little progress bar for 'how much SLA time is left'."""
    fraction = min(max(fraction, 0.0), 1.0)
    filled = round(fraction * width)
    return "█" * filled + "░" * (width - filled)

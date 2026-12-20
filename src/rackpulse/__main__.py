# Code written by Claude (AI). Idea and direction: Rubaiya.
"""Allow `python -m rackpulse`."""

# Rubaiya's note: Three lines, and it lets `python -m rackpulse` work. My favourite kind of file:
# small and it does not argue.

import sys

from rackpulse.cli import main

sys.exit(main())

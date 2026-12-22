"""Shared rendering helpers for the statusline segments.

Kept apart from usage_credits_lib so the segments that render a meter don't have to
pull in the usage endpoint: context-segment.py reads its figure straight off stdin.
"""

BAR_WIDTH = 5    # cells per bar -- several bars share the statusline, so keep them narrow
BAR_FULL = "█"
BAR_EMPTY = "░"

AMBER = "\033[38;5;214m"
RED = "\033[38;5;196m"
RESET = "\033[0m"


def bar(pct):
    """Fixed-width meter. Any non-zero usage lights at least one cell, so 1% isn't rendered as 0."""
    pct = max(0.0, min(100.0, float(pct)))
    filled = int(pct / 100 * BAR_WIDTH + 0.5)  # half-up; round() would send 50% to 2/5
    if pct > 0:
        filled = max(1, filled)
    return BAR_FULL * filled + BAR_EMPTY * (BAR_WIDTH - filled)


def colourise(text, pct, amber_at, red_at):
    """Amber from amber_at, red from red_at. Uncoloured below that, so the bar stays quiet."""
    if pct >= red_at:
        return RED + text + RESET
    if pct >= amber_at:
        return AMBER + text + RESET
    return text

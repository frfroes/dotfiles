#!/usr/bin/env python3
"""Print a compact statusline segment: "5h ██░░░ 39% ↻13:50 · wk ██░░░ 32% ↻Sun 22:59".

Reads the same /api/oauth/usage payload as usage-credits-segment.py and shares its cache,
so both segments together cost at most one network call per OK_TTL.

Prints nothing at all on any failure, so statusline.sh can splice it in unconditionally.
"""

import json
import sys
import time
from datetime import datetime

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from usage_credits_lib import CACHE, fetch, write_cache  # noqa: E402

OK_TTL = 600     # seconds to trust a cached response
FAIL_TTL = 600   # stay quiet this long after a failure instead of retrying every render
BAR_WIDTH = 5    # cells per bar -- three bars share the statusline, so keep them narrow
BAR_FULL = "\u2588"
BAR_EMPTY = "\u2591"

AMBER_AT = 80    # percent at which a limit starts warning
RED_AT = 100     # percent at which it is spent
AMBER = "\033[38;5;214m"
RED = "\033[38;5;196m"
RESET = "\033[0m"


def colourise(text, pct):
    """Amber from AMBER_AT, red at RED_AT. Uncoloured below that, so the bar stays quiet."""
    if pct >= RED_AT:
        return RED + text + RESET
    if pct >= AMBER_AT:
        return AMBER + text + RESET
    return text


def bar(pct):
    """Fixed-width meter. Any non-zero usage lights at least one cell, so 1% isn't rendered as 0."""
    pct = max(0.0, min(100.0, float(pct)))
    filled = int(pct / 100 * BAR_WIDTH + 0.5)  # half-up; round() would send 50% to 2/5
    if pct > 0:
        filled = max(1, filled)
    return BAR_FULL * filled + BAR_EMPTY * (BAR_WIDTH - filled)


def recently_failed():
    """True if the last attempt failed recently -- avoids a subprocess + timeout per render."""
    try:
        with open(CACHE) as fh:
            entry = json.load(fh)
    except Exception:
        return False
    return bool(entry.get("failed")) and time.time() - entry.get("at", 0) < FAIL_TTL


def reset_at(iso):
    """Reset time in the user's local zone -- "13:50" if it lands today, else "Sun 22:59".

    The API reports UTC; a bare UTC clock time would read an hour wrong in BST, so convert.
    Returns None when the field is absent or unparseable, and the caller drops the stamp.
    """
    if not iso:
        return None
    try:
        when = datetime.fromisoformat(iso.replace("Z", "+00:00")).astimezone()
    except Exception:
        return None
    if when.date() == datetime.now().astimezone().date():
        return when.strftime("%H:%M")
    return when.strftime("%a %H:%M")


def label(limit):
    """Short display label for a limit row, or None if we don't render this kind."""
    kind = limit.get("kind")
    if kind == "session":
        return "5h"
    if kind == "weekly_all":
        return "wk"
    if kind == "weekly_scoped":
        # Scoped weekly limits are per-model (e.g. Fable); name the model rather than hardcode it.
        model = ((limit.get("scope") or {}).get("model") or {}).get("display_name")
        return "{} wk".format(model) if model else None
    return None


def format_segment(data):
    parts = []
    for limit in (data or {}).get("limits") or []:
        name = label(limit)
        pct = limit.get("percent")
        if name and isinstance(pct, (int, float)):
            shown = round(pct)  # colour off the displayed figure, so 100% always reads red
            item = "{} {} {}%".format(name, bar(pct), shown)
            resets = reset_at(limit.get("resets_at"))
            if resets:
                item += " \u21bb" + resets
            parts.append(colourise(item, shown))
    return " · ".join(parts)


def main():
    if recently_failed():
        return
    try:
        data = fetch(cache_ttl=OK_TTL)
    except Exception:
        write_cache({"failed": True})
        return
    sys.stdout.write(format_segment(data))


if __name__ == "__main__":
    main()

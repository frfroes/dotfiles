#!/usr/bin/env python3
"""Print a compact statusline segment: "credits $209.83/$370.00 (57%)".

Prints nothing at all on any failure, so statusline.sh can splice it in unconditionally.
Caches hard, because the statusline re-renders far more often than the balance changes.
"""

import json
import sys
import time

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from usage_credits_lib import CACHE, credits_state, fetch, money, write_cache  # noqa: E402

OK_TTL = 600     # seconds to trust a cached response
FAIL_TTL = 600   # stay quiet this long after a failure instead of retrying every render


def recently_failed():
    """True if the last attempt failed recently -- avoids a subprocess + timeout per render."""
    try:
        with open(CACHE) as fh:
            entry = json.load(fh)
    except Exception:
        return False
    return bool(entry.get("failed")) and time.time() - entry.get("at", 0) < FAIL_TTL


def format_segment(state):
    currency = state.get("currency")
    if state["kind"] == "off":
        return "credits off"
    if state["kind"] == "uncapped":
        return "credits {}".format(money(state["used"], currency))
    return "credits {}/{} ({}%)".format(money(state["used"], currency),
                                        money(state["limit"], currency), state["pct"])


def main():
    if recently_failed():
        return
    try:
        state = credits_state(fetch(cache_ttl=OK_TTL))
    except Exception:
        write_cache({"failed": True})
        return
    if state:
        sys.stdout.write(format_segment(state))


if __name__ == "__main__":
    main()

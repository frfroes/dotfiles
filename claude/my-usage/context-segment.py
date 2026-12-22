#!/usr/bin/env python3
"""Print a compact statusline segment: "ctx ███░░ 62%".

Reads the statusline JSON on stdin and reports context_window.used_percentage, which
Claude Code already sizes against the current model's window -- so a 1M session and a
200k one are both measured against their own ceiling rather than a fixed token count.

Amber at 75% leaves room to finish the thought and hand off to a fresh session; red at
90% is the act-now line, ahead of the ~96% where auto-compaction takes the choice away.

Prints nothing at all on any failure, so statusline.sh can splice it in unconditionally.
"""

import json
import sys

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from statusline_render import bar, colourise  # noqa: E402

AMBER_AT = 75
RED_AT = 90


def format_segment(data):
    pct = ((data or {}).get("context_window") or {}).get("used_percentage")
    if not isinstance(pct, (int, float)) or not 0 <= pct <= 100:
        return ""
    shown = round(pct)  # colour off the displayed figure, so 90% always reads red
    return colourise("ctx {} {}%".format(bar(pct), shown), shown, AMBER_AT, RED_AT)


def main():
    try:
        data = json.load(sys.stdin)
    except Exception:
        return
    sys.stdout.write(format_segment(data))


if __name__ == "__main__":
    main()

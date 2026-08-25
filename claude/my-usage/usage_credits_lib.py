"""Shared access to Claude's subscription usage endpoint.

Claude Code already fetches GET /api/oauth/usage to render /usage, but the panel drops the
"Usage credits" row unless subscriptionType is "pro" or "max", so it never appears on Team
plans. These helpers call the same endpoint and format the payload ourselves.

Used by usage-credits-segment.py (statusline) and usage-credits-report.py (/my-usage-credits).
"""

import json
import os
import subprocess
import time
import urllib.request

ENDPOINT = "https://api.anthropic.com/api/oauth/usage"
CACHE = os.path.expanduser("~/.claude/.usage-credits-cache.json")
NET_TIMEOUT = 5

CURRENCY_SYMBOLS = {
    "USD": "$", "EUR": "€", "GBP": "£", "JPY": "¥",
    "BRL": "R$", "CAD": "CA$", "AUD": "A$", "NZD": "NZ$", "SGD": "S$",
}
ZERO_DECIMAL = {"JPY", "KRW", "VND"}


def read_token():
    """OAuth access token, from the plaintext credentials file or the macOS keychain."""
    path = os.path.expanduser("~/.claude/.credentials.json")
    if os.path.exists(path):
        with open(path) as fh:
            return json.load(fh).get("claudeAiOauth", {}).get("accessToken")

    proc = subprocess.run(
        ["security", "find-generic-password",
         "-a", os.environ.get("USER", ""), "-w", "-s", "Claude Code-credentials"],
        capture_output=True, text=True, timeout=5,
    )
    if proc.returncode != 0 or not proc.stdout.strip():
        return None
    return json.loads(proc.stdout).get("claudeAiOauth", {}).get("accessToken")


def fetch(cache_ttl=0):
    """Usage payload. With cache_ttl > 0, reuse a recent cached response instead of refetching."""
    if cache_ttl > 0:
        try:
            with open(CACHE) as fh:
                entry = json.load(fh)
            # Ignore failure markers here; only a cached payload counts as a hit.
            if entry.get("data") is not None and time.time() - entry.get("at", 0) < cache_ttl:
                return entry["data"]
        except Exception:
            pass

    token = read_token()
    if not token:
        raise RuntimeError(
            "no OAuth token found -- expected ~/.claude/.credentials.json or keychain item "
            "'Claude Code-credentials'. Are you logged in with /login (not an API key)?"
        )

    req = urllib.request.Request(ENDPOINT, headers={
        "Authorization": "Bearer " + token,
        "anthropic-beta": "oauth-2025-04-20",
        "Content-Type": "application/json",
    })
    with urllib.request.urlopen(req, timeout=NET_TIMEOUT) as resp:
        data = json.load(resp)

    write_cache({"data": data})
    return data


def write_cache(entry):
    entry["at"] = time.time()
    tmp = CACHE + ".tmp"
    try:
        with open(tmp, "w") as fh:
            json.dump(entry, fh)
        os.replace(tmp, CACHE)
    except Exception:
        pass


def money(minor_units, currency):
    """The API reports credits in minor units -- 20983 is $209.83."""
    code = (currency or "USD").upper()
    symbol = CURRENCY_SYMBOLS.get(code, code + " ")
    if code in ZERO_DECIMAL:
        return "{}{:,}".format(symbol, round(minor_units))
    return "{}{:,.2f}".format(symbol, minor_units / 100)


def credits_state(data):
    """Structured credits state, or None when the payload carries no credits data.

    Returns one of:
      {"kind": "off",      "reason": str|None}
      {"kind": "uncapped", "used": minor, "currency": str|None}
      {"kind": "capped",   "used": minor, "limit": minor, "pct": int, "currency": str|None}

    Callers format it themselves -- the statusline and the report want different shapes.
    """
    extra = (data or {}).get("extra_usage")
    if not extra:
        return None
    if not extra.get("is_enabled"):
        return {"kind": "off", "reason": extra.get("disabled_reason")}

    used, limit = extra.get("used_credits"), extra.get("monthly_limit")
    currency = extra.get("currency")
    if not isinstance(used, (int, float)):
        return None
    if limit is None:
        return {"kind": "uncapped", "used": used, "currency": currency}
    return {"kind": "capped", "used": used, "limit": limit, "currency": currency,
            "pct": round(100 * used / limit) if limit else 0}

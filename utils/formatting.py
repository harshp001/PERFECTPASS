"""Number and duration formatting that stays safe for astronomically large values."""

from __future__ import annotations

import math

MINUTE = 60.0
HOUR = 3600.0
DAY = 86400.0
YEAR = 365.25 * DAY

LOG10_YEAR = math.log10(YEAR)


def log10_of(value) -> float:
    """log10 for ints/floats of any size. Values <= 0 give -inf."""
    if value is None or value <= 0:
        return float("-inf")
    if isinstance(value, int):
        return math.log10(value)  # works for arbitrarily large ints
    if value == float("inf"):
        return float("inf")
    return math.log10(value)


def safe_seconds(guesses, rate: float) -> tuple[float, float]:
    """Return (seconds, log10_seconds) for ``guesses / rate`` without overflow."""
    if rate <= 0:
        raise ValueError("rate must be positive")
    log_s = log10_of(guesses) - math.log10(rate)
    if log_s > 300:
        return float("inf"), log_s
    if log_s == float("-inf"):
        return 0.0, log_s
    return 10 ** log_s, log_s


def format_guesses(guesses) -> str:
    """Human friendly guess count, e.g. ``1.2 x 10^9`` (plain digits when small)."""
    if guesses is None or guesses <= 0:
        return "0"
    if guesses < 1_000_000:
        return f"{int(round(float(guesses))):,}"
    exp = int(math.floor(log10_of(guesses)))
    mantissa = 10 ** (log10_of(guesses) - exp)
    return f"{mantissa:.1f} x 10^{exp}"


def format_duration(log10_seconds: float) -> str:
    """Format a duration given as log10(seconds)."""
    if log10_seconds == float("-inf") or log10_seconds < -3:
        return "instantly"
    if log10_seconds < 0:
        return "less than a second"
    seconds = 10 ** log10_seconds if log10_seconds < 300 else float("inf")
    if seconds < MINUTE:
        return f"{seconds:.0f} second(s)"
    if seconds < HOUR:
        return f"{seconds / MINUTE:.0f} minute(s)"
    if seconds < DAY:
        return f"{seconds / HOUR:.0f} hour(s)"
    if seconds < 365.25 * DAY * 1.0:
        return f"{seconds / DAY:.0f} day(s)"
    log_years = log10_seconds - LOG10_YEAR
    if log_years < 3:
        return f"{10 ** log_years:,.0f} year(s)"
    if log_years < 6:
        return f"{10 ** log_years / 1000:,.0f} thousand years"
    if log_years < 9:
        return f"{10 ** log_years / 1e6:,.0f} million years"
    if log_years < 12:
        return f"{10 ** log_years / 1e9:,.0f} billion years"
    if log_years < 15:
        return f"{10 ** log_years / 1e12:,.0f} trillion years"
    return f"about 10^{int(log_years)} years"


def format_rate(rate: float) -> str:
    if rate >= 1e12:
        return f"{rate / 1e12:g} trillion/s"
    if rate >= 1e9:
        return f"{rate / 1e9:g} billion/s"
    if rate >= 1e6:
        return f"{rate / 1e6:g} million/s"
    if rate >= 1e3:
        return f"{rate / 1e3:g} thousand/s"
    return f"{rate:g}/s"


def strength_bar(score: int, width: int = 10) -> str:
    """Text bar for a 0-4 score."""
    score = max(0, min(4, int(score)))
    filled = round(width * (score + 1) / 5)
    return "#" * filled + "-" * (width - filled)

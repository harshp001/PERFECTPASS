"""Cracking-time estimation.

All numbers are ILLUSTRATIVE. Real attackers differ enormously in hardware,
the hash algorithm used by the target, rate limiting and knowledge about the
victim. Nothing here proves a password is (or is not) crackable.

Primary basis: the pattern-aware "estimated guesses" figure (zxcvbn when
installed). Secondary: an exhaustive-search estimate from the character pool.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from utils.formatting import format_duration, format_guesses, format_rate, log10_of, safe_seconds


@dataclass(frozen=True)
class Scenario:
    key: str
    label: str
    rate: float  # guesses per second
    kind: str    # 'online' | 'offline'


# Scenarios used by the analyzer report (mirror zxcvbn's own four models).
ANALYZER_SCENARIOS = (
    Scenario("online_throttled", "Online, rate-limited (100 per hour)", 100 / 3600, "online"),
    Scenario("online_unthrottled", "Online, no limit (10 per second)", 10.0, "online"),
    Scenario("offline_slow", "Offline, slow hash (10,000 per second)", 1e4, "offline"),
    Scenario("offline_fast", "Offline, fast hash (10 billion per second)", 1e10, "offline"),
)

# Attacker-speed examples for the dedicated estimator screen.
SPEED_SCENARIOS = (
    Scenario("s1k", "1,000 guesses/s (throttled online)", 1e3, "online"),
    Scenario("s1m", "1 million guesses/s (fast online / weak hardware)", 1e6, "offline"),
    Scenario("s1b", "1 billion guesses/s (single GPU, fast hash)", 1e9, "offline"),
    Scenario("s100b", "100 billion guesses/s (large GPU cluster)", 1e11, "offline"),
)

EXPLANATIONS = {
    "Online guessing": "Trying passwords against a live login page. Usually slow because of "
                       "rate limits, lockouts and CAPTCHAs.",
    "Offline hash cracking": "Attacking a stolen database of password hashes on the attacker's "
                             "own hardware. No rate limits; speed depends on the hash algorithm "
                             "(fast hashes such as MD5/SHA-1 are far weaker than bcrypt/Argon2).",
    "Dictionary attack": "Trying likely passwords first: common passwords, words, names, dates "
                         "and common tweaks (P@ssw0rd). This is why predictable passwords fall quickly.",
    "Brute-force attack": "Trying every possible combination of characters. Only practical for short "
                          "passwords; long random passwords make this infeasible with today's hardware.",
}

UNCERTAINTY_NOTE = (
    "These are estimates under stated assumptions, not predictions. Attacker hardware, "
    "the website's hashing method, leaked data and knowledge about you can change results "
    "by orders of magnitude. No password is 'impossible' to crack - only more or less "
    "expensive to crack."
)


def pool_size(password: str) -> int:
    """Character pool used for exhaustive-search estimates (see entropy_analyzer)."""
    from modules.entropy_analyzer import estimate_pool_size
    return estimate_pool_size(password)


def exhaustive_log10_space(password: str) -> float:
    """log10 of pool_size ** length (the full brute-force search space)."""
    if not password:
        return 0.0
    return len(password) * math.log10(pool_size(password))


def time_for_guesses(guesses, rate: float) -> dict:
    seconds, log_s = safe_seconds(guesses, rate)
    return {
        "rate": rate,
        "rate_label": format_rate(rate),
        "seconds": seconds,
        "log10_seconds": log_s,
        "display": format_duration(log_s),
    }


def estimate(guesses, guesses_log10: float | None = None, password: str | None = None,
             rates: tuple[Scenario, ...] | list[Scenario] = SPEED_SCENARIOS) -> dict:
    """Full estimate.

    ``guesses`` - pattern-aware estimate (int/float; may be astronomically large).
    ``password`` - optional; only used to compute the pool/length based exhaustive
    estimate. It is never stored or returned.
    """
    if guesses is None or guesses < 1:
        guesses = 1
    log_g = guesses_log10 if guesses_log10 is not None else log10_of(guesses)

    rows = []
    for sc in rates:
        t = time_for_guesses(guesses, sc.rate)
        # Expected time to *first success* if the attacker tries passwords in
        # likelihood order is ~ guesses / rate (this is what the table shows).
        rows.append({"scenario": sc, **t})

    result = {
        "guesses": guesses,
        "guesses_log10": log_g,
        "guesses_display": format_guesses(guesses),
        "assumption": "Attacker tries likely passwords first (patterns, words, common "
                      "substitutions); time = estimated guesses / guesses per second.",
        "rows": rows,
        "exhaustive": None,
        "notes": UNCERTAINTY_NOTE,
    }

    if password:
        log_space = exhaustive_log10_space(password)
        pool = pool_size(password)
        ex_rows = []
        for sc in rates:
            # Average case for pure brute force = half the search space.
            log_s = log_space - math.log10(2) - math.log10(sc.rate)
            ex_rows.append({
                "scenario": sc,
                "log10_seconds": log_s,
                "display": format_duration(log_s),
            })
        result["exhaustive"] = {
            "pool": pool,
            "length": len(password),
            "log10_space": log_space,
            "space_display": format_guesses(int(10 ** log_space)) if log_space < 300 else f"about 10^{int(log_space)}",
            "rows": ex_rows,
            "note": "Pure brute force over the full character pool (average case = half the space). "
                    "For human-chosen passwords this is usually far SLOWER than a pattern-aware attack, "
                    "so the pattern-aware figure above is the more realistic one.",
        }
    return result

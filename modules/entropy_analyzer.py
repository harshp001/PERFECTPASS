"""Theoretical (character-set) entropy.

Formula:   entropy_bits = length * log2(pool_size)

The pool is estimated from the character classes present:
    lowercase 26, uppercase 26, digits 10, ASCII symbols 33, other (non-ASCII) 100*

* The "other" pool is an assumption: Unicode is huge but real users pick from
  small subsets, so a fixed estimate is used.

IMPORTANT: this is the entropy of a *uniformly random* password drawn from that
pool. Human-chosen passwords are not random, so their real strength is usually
far lower. Pattern-aware tools (zxcvbn) account for this; this module does not.
"""

from __future__ import annotations

import math
import string

POOL_LOWER = 26
POOL_UPPER = 26
POOL_DIGITS = 10
POOL_SYMBOLS = 33   # printable ASCII punctuation + space
POOL_OTHER = 100

_ASCII_SYMBOLS = set(string.punctuation + " ")


def classify(password: str) -> dict[str, int]:
    counts = {"lower": 0, "upper": 0, "digits": 0, "symbols": 0, "other": 0}
    for ch in password:
        if ch.isascii():
            if ch.islower():
                counts["lower"] += 1
            elif ch.isupper():
                counts["upper"] += 1
            elif ch.isdigit():
                counts["digits"] += 1
            elif ch in _ASCII_SYMBOLS:
                counts["symbols"] += 1
            else:
                counts["other"] += 1
        else:
            counts["other"] += 1
    return counts


def estimate_pool_size(password: str) -> int:
    counts = classify(password)
    pool = 0
    if counts["lower"]:
        pool += POOL_LOWER
    if counts["upper"]:
        pool += POOL_UPPER
    if counts["digits"]:
        pool += POOL_DIGITS
    if counts["symbols"]:
        pool += POOL_SYMBOLS
    if counts["other"]:
        pool += POOL_OTHER
    return pool


def entropy_bits(password: str) -> float:
    """Theoretical entropy in bits for a random password of this shape."""
    if not password:
        return 0.0
    pool = estimate_pool_size(password)
    return len(password) * math.log2(pool) if pool > 1 else 0.0


def entropy_label(bits: float) -> str:
    if bits < 28:
        return "Very low"
    if bits < 36:
        return "Low"
    if bits < 60:
        return "Moderate"
    if bits < 80:
        return "High"
    return "Very high"


def analyze_entropy(password: str) -> dict:
    """Return entropy details. The password itself is not included in the result."""
    counts = classify(password)
    pool = estimate_pool_size(password)
    bits = entropy_bits(password)
    return {
        "length": len(password),
        "counts": counts,
        "pool_size": pool,
        "bits": bits,
        "bits_per_char": math.log2(pool) if pool > 1 else 0.0,
        "label": entropy_label(bits),
        "classes_present": sum(1 for k, v in counts.items() if v),
    }


EXPLANATION = (
    "Entropy measures unpredictability in bits: every extra bit doubles the number of "
    "guesses needed. Theoretical entropy = length x log2(character pool size). It assumes "
    "every character was chosen uniformly at random. Real people rarely do that - words, "
    "names, dates, keyboard walks and common substitutions make passwords far easier to "
    "guess than this number suggests. Treat it as an upper bound for the password's shape, "
    "and use the pattern-aware (zxcvbn) estimate for the realistic picture."
)

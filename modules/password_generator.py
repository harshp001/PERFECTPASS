"""Cryptographically secure password generation.

Uses ONLY the ``secrets`` module (OS CSPRNG). The ``random`` module is never
used. Generated passwords are returned to the caller and never stored.
"""

from __future__ import annotations

import secrets
import string
from dataclasses import dataclass

from config import MAX_PASSWORD_LENGTH, MIN_PASSWORD_LENGTH
from utils.validation import ValidationError, validate_count, validate_length

LOWER = string.ascii_lowercase
UPPER = string.ascii_uppercase
DIGITS = string.digits
SYMBOLS = "!@#$%^&*()-_=+[]{};:,.<>?/~"
AMBIGUOUS = set("Il1O0o|")


@dataclass
class GeneratorSettings:
    length: int = 20
    use_upper: bool = True
    use_lower: bool = True
    use_digits: bool = True
    use_symbols: bool = True
    exclude_ambiguous: bool = False


def _pools(settings: GeneratorSettings) -> list[str]:
    pools = []
    for enabled, chars in (
        (settings.use_lower, LOWER),
        (settings.use_upper, UPPER),
        (settings.use_digits, DIGITS),
        (settings.use_symbols, SYMBOLS),
    ):
        if not enabled:
            continue
        if settings.exclude_ambiguous:
            chars = "".join(c for c in chars if c not in AMBIGUOUS)
        if chars:
            pools.append(chars)
    return pools


def validate_settings(settings: GeneratorSettings) -> list[str]:
    """Return the usable character pools or raise ValidationError."""
    validate_length(settings.length)
    pools = _pools(settings)
    if not pools:
        raise ValidationError("Select at least one character type (lowercase, uppercase, digits or symbols).")
    if settings.length < len(pools):
        raise ValidationError(
            f"Length {settings.length} is too short to include all {len(pools)} selected character types."
        )
    return pools


def _shuffle(items: list[str]) -> None:
    """Fisher-Yates shuffle driven by secrets.randbelow."""
    for i in range(len(items) - 1, 0, -1):
        j = secrets.randbelow(i + 1)
        items[i], items[j] = items[j], items[i]


def generate_password(settings: GeneratorSettings) -> str:
    pools = validate_settings(settings)
    combined = "".join(pools)
    chars = [secrets.choice(pool) for pool in pools]  # at least one of each selected type
    chars += [secrets.choice(combined) for _ in range(settings.length - len(chars))]
    _shuffle(chars)
    return "".join(chars)


def generate_many(settings: GeneratorSettings, count: int) -> list[str]:
    validate_count(count)
    validate_settings(settings)
    return [generate_password(settings) for _ in range(count)]


def pool_size(settings: GeneratorSettings) -> int:
    return len("".join(validate_settings(settings)))


def theoretical_bits(settings: GeneratorSettings) -> float:
    import math
    return settings.length * math.log2(pool_size(settings))


__all__ = [
    "GeneratorSettings", "generate_password", "generate_many", "validate_settings",
    "theoretical_bits", "pool_size", "MIN_PASSWORD_LENGTH", "MAX_PASSWORD_LENGTH",
    "LOWER", "UPPER", "DIGITS", "SYMBOLS", "AMBIGUOUS",
]

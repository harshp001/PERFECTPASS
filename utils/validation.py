"""Input validation helpers. Error messages are written for beginners."""

from __future__ import annotations

from config import MAX_BATCH, MAX_PASSWORD_LENGTH, MAX_WORDS, MIN_PASSWORD_LENGTH, MIN_WORDS


class ValidationError(ValueError):
    """User-facing validation failure."""


def parse_int(text: str, minimum: int, maximum: int, name: str = "value") -> int:
    text = (text or "").strip()
    try:
        number = int(text)
    except ValueError:
        raise ValidationError(f"Please enter {name} as a whole number (for example 16).") from None
    if number < minimum or number > maximum:
        raise ValidationError(f"{name.capitalize()} must be between {minimum} and {maximum}.")
    return number


def validate_length(length: int) -> int:
    if isinstance(length, bool) or not isinstance(length, int):
        raise ValidationError("Password length must be a whole number.")
    if length < MIN_PASSWORD_LENGTH or length > MAX_PASSWORD_LENGTH:
        raise ValidationError(
            f"Password length must be between {MIN_PASSWORD_LENGTH} and {MAX_PASSWORD_LENGTH}."
        )
    return length


def validate_count(count: int) -> int:
    if isinstance(count, bool) or not isinstance(count, int) or not 1 <= count <= MAX_BATCH:
        raise ValidationError(f"You can generate between 1 and {MAX_BATCH} passwords at once.")
    return count


def validate_word_count(words: int) -> int:
    if isinstance(words, bool) or not isinstance(words, int) or not MIN_WORDS <= words <= MAX_WORDS:
        raise ValidationError(f"Word count must be between {MIN_WORDS} and {MAX_WORDS}.")
    return words


def validate_rate(text: str) -> float:
    """Parse a guesses-per-second value such as ``1e9`` or ``5000000``."""
    text = (text or "").strip().replace(",", "").replace("_", "")
    try:
        rate = float(text)
    except ValueError:
        raise ValidationError("Enter a number such as 1000000 or 1e9.") from None
    if not (rate > 0) or rate == float("inf") or rate != rate:
        raise ValidationError("The guessing rate must be a positive, finite number.")
    if rate > 1e18:
        raise ValidationError("That rate is unrealistically large. Use 1e18 or less.")
    return rate


def validate_separator(sep: str) -> str:
    if len(sep) > 3:
        raise ValidationError("A separator can be at most 3 characters.")
    if any(ch.isspace() and ch != " " for ch in sep) or any(not ch.isprintable() for ch in sep):
        raise ValidationError("The separator may only contain visible characters or a space.")
    return sep

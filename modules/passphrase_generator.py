"""Secure passphrase generation from a bundled wordlist.

Words are chosen with ``secrets.randbelow`` (OS CSPRNG). The bundled list is
small (see data/wordlist/WORDLIST_LICENSE.md), so the entropy per word is
shown honestly and more words are recommended accordingly.
"""

from __future__ import annotations

import math
import secrets
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from config import MAX_BATCH, WORDLIST_PATH
from utils.validation import ValidationError, validate_count, validate_separator, validate_word_count

MIN_WORDLIST_SIZE = 256


class WordlistError(Exception):
    """The wordlist is missing or unusable."""


@dataclass
class PassphraseSettings:
    words: int = 6
    separator: str = "-"
    capitalize: bool = False
    add_number: bool = False


@lru_cache(maxsize=4)
def _load(path_str: str) -> tuple[str, ...]:
    try:
        with open(path_str, "r", encoding="utf-8") as fh:
            words = [w.strip() for w in fh if w.strip() and not w.startswith("#")]
    except OSError as exc:
        raise WordlistError(
            "The wordlist file could not be read. Re-extract PERFECTPASS or restore "
            "data/wordlist/perfectpass-wordlist.txt."
        ) from exc
    unique = tuple(dict.fromkeys(words))
    if len(unique) < MIN_WORDLIST_SIZE:
        raise WordlistError(f"The wordlist is too small ({len(unique)} words; need {MIN_WORDLIST_SIZE}+).")
    return unique


def load_wordlist(path: Path | str | None = None) -> tuple[str, ...]:
    return _load(str(path or WORDLIST_PATH))


def entropy_bits(settings: PassphraseSettings, wordlist_size: int) -> float:
    bits = settings.words * math.log2(wordlist_size)
    if settings.add_number:
        bits += math.log2(100)  # a random 2-digit number
    return bits


def generate_passphrase(settings: PassphraseSettings, wordlist: tuple[str, ...] | None = None) -> str:
    validate_word_count(settings.words)
    validate_separator(settings.separator)
    wl = wordlist if wordlist is not None else load_wordlist()
    if len(wl) < MIN_WORDLIST_SIZE:
        raise WordlistError("The wordlist is too small to generate a secure passphrase.")
    chosen = [wl[secrets.randbelow(len(wl))] for _ in range(settings.words)]
    if settings.capitalize:
        chosen = [w.capitalize() for w in chosen]
    if settings.add_number:
        # attach a random 2-digit number to one randomly chosen word
        idx = secrets.randbelow(len(chosen))
        chosen[idx] = f"{chosen[idx]}{secrets.randbelow(100):02d}"
    return settings.separator.join(chosen)


def generate_many(settings: PassphraseSettings, count: int, wordlist=None) -> list[str]:
    validate_count(count)
    return [generate_passphrase(settings, wordlist) for _ in range(count)]


__all__ = [
    "PassphraseSettings", "generate_passphrase", "generate_many", "entropy_bits",
    "load_wordlist", "WordlistError", "ValidationError", "MAX_BATCH",
]

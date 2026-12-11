"""Shared pattern helpers (sequences, keyboard walks, leet, dictionaries).

Used by both the weakness detector and the built-in fallback estimator.
Nothing here stores or logs passwords.
"""

from __future__ import annotations

import re
from functools import lru_cache

from config import COMMON_PASSWORDS_PATH

KEYBOARD_ROWS = (
    "1234567890",
    "qwertyuiop",
    "asdfghjkl",
    "zxcvbnm",
    "qazwsxedcrfvtgbyhnujmikolp",
)

LEET_MAP = {
    "@": "a", "4": "a", "8": "b", "3": "e", "6": "g", "1": "l",
    "!": "i", "|": "l", "0": "o", "$": "s", "5": "s", "7": "t", "+": "t", "2": "z",
}

# A small set of very common base words used to flag "dictionary word" use.
COMMON_WORDS = frozenset("""
password pass love hello welcome admin login master dragon monkey shadow sunshine
princess football baseball soccer secret summer winter spring autumn flower cookie
chocolate banana cheese killer freedom whatever computer internet google
letmein qwerty abc user test guest default access matrix hunter ranger
mustang charlie michael jessica jennifer ashley daniel thomas jordan buster
tiger batman superman family friend angel star money lucky happy magic
""".split())

_YEAR_FULL = re.compile(r"(19|20)\d{2}")
_DATE_RE = re.compile(
    r"(?<!\d)(0?[1-9]|[12]\d|3[01])[-/.](0?[1-9]|1[0-2])[-/.](\d{2}|\d{4})(?!\d)"   # d-m-y with separators
    r"|(?<!\d)(0[1-9]|[12]\d|3[01])(0[1-9]|1[0-2])(19|20)\d{2}(?!\d)"                # ddmmyyyy
)


@lru_cache(maxsize=1)
def common_passwords() -> frozenset[str]:
    try:
        with open(COMMON_PASSWORDS_PATH, "r", encoding="utf-8") as fh:
            return frozenset(line.strip().lower() for line in fh if line.strip())
    except OSError:
        return frozenset()


@lru_cache(maxsize=1)
def common_password_rank() -> dict[str, int]:
    """Rank (1-based) in the bundled list; earlier means more common."""
    try:
        with open(COMMON_PASSWORDS_PATH, "r", encoding="utf-8") as fh:
            words = [line.strip().lower() for line in fh if line.strip()]
    except OSError:
        words = []
    return {w: i + 1 for i, w in reversed(list(enumerate(words)))}


def unleet(text: str) -> str:
    return "".join(LEET_MAP.get(ch, ch) for ch in text.lower())


def has_leet(text: str) -> bool:
    """True when substituting look-alike symbols reveals a different, plain-letter text."""
    lowered = text.lower()
    return any(ch in LEET_MAP for ch in lowered) and any(c.isalpha() for c in lowered) and unleet(text) != lowered


def find_sequences(text: str, min_len: int = 3) -> list[str]:
    """Return kinds of straight sequences found ('ascending'/'descending'), as labels.

    Runs are based on consecutive character codes (abc, 123, cba, 321) with
    case ignored. Matched text is not returned, only counts/labels.
    """
    found = []
    lowered = text.lower()
    for direction, step in (("ascending", 1), ("descending", -1)):
        run = 1
        for i in range(1, len(lowered)):
            if ord(lowered[i]) - ord(lowered[i - 1]) == step and lowered[i].isalnum() and lowered[i - 1].isalnum():
                run += 1
                if run == min_len:
                    found.append(direction)
            else:
                run = 1
    return found


def find_numeric_sequence(text: str, min_len: int = 3) -> bool:
    run_up = run_down = 1
    for i in range(1, len(text)):
        a, b = text[i - 1], text[i]
        if a.isdigit() and b.isdigit():
            run_up = run_up + 1 if int(b) - int(a) == 1 else 1
            run_down = run_down + 1 if int(a) - int(b) == 1 else 1
            if run_up >= min_len or run_down >= min_len:
                return True
        else:
            run_up = run_down = 1
    return False


def find_alpha_sequence(text: str, min_len: int = 3) -> bool:
    lowered = text.lower()
    run_up = run_down = 1
    for i in range(1, len(lowered)):
        a, b = lowered[i - 1], lowered[i]
        if a.isalpha() and b.isalpha() and a.isascii() and b.isascii():
            run_up = run_up + 1 if ord(b) - ord(a) == 1 else 1
            run_down = run_down + 1 if ord(a) - ord(b) == 1 else 1
            if run_up >= min_len or run_down >= min_len:
                return True
        else:
            run_up = run_down = 1
    return False


def find_keyboard_walk(text: str, min_len: int = 4) -> bool:
    lowered = text.lower()
    if len(lowered) < min_len:
        return False
    for row in KEYBOARD_ROWS:
        for candidate in (row, row[::-1]):
            for i in range(len(candidate) - min_len + 1):
                if candidate[i:i + min_len] in lowered:
                    return True
    return False


def longest_repeat_run(text: str) -> int:
    best = run = 1 if text else 0
    for i in range(1, len(text)):
        run = run + 1 if text[i] == text[i - 1] else 1
        best = max(best, run)
    return best


def repeated_block(text: str) -> bool:
    """True if the whole text is one short block repeated (e.g. abcabc, xyzxyz)."""
    n = len(text)
    for size in range(1, n // 2 + 1):
        if n % size == 0 and text[:size] * (n // size) == text:
            return True
    return False


def has_date_like(text: str) -> bool:
    """Year-like (19xx/20xx) at the edge of a digit run, or a dd/mm/yy(yy) style date."""
    if _DATE_RE.search(text):
        return True
    for run in re.findall(r"\d+", text):
        if len(run) >= 4 and (_YEAR_FULL.fullmatch(run[:4]) or _YEAR_FULL.fullmatch(run[-4:])):
            return True
    return False


def contains_common_word(text: str) -> bool:
    plain = unleet(text)
    plain_letters = re.sub(r"[^a-z]", "", plain)
    return any(len(w) >= 4 and w in plain_letters for w in COMMON_WORDS)

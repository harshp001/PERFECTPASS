"""Rule-based weakness detection.

Returns warnings that NEVER contain the password or fragments of it.
Nothing is logged or stored.
"""

from __future__ import annotations

from dataclasses import dataclass

from modules import patterns as pt

CRITICAL = "critical"
WARNING = "warning"
INFO = "info"


@dataclass(frozen=True)
class Weakness:
    code: str
    severity: str
    message: str


def detect(password: str) -> list[Weakness]:
    found: list[Weakness] = []
    add = lambda code, sev, msg: found.append(Weakness(code, sev, msg))  # noqa: E731

    if not password:
        add("empty", CRITICAL, "No password was entered.")
        return found

    n = len(password)
    lowered = password.lower()

    if n < 8:
        add("very_short", CRITICAL, f"Very short ({n} characters). Short passwords are guessed quickly.")
    elif n < 12:
        add("short", WARNING, f"Fairly short ({n} characters). 12+ is a better minimum; 16+ is better still.")

    if lowered in pt.common_passwords() or pt.unleet(password) in pt.common_passwords():
        add("common_password", CRITICAL, "This matches a very commonly used password.")

    run = pt.longest_repeat_run(password)
    if run >= 3:
        add("repeated_chars", WARNING, f"Same character repeated {run} times in a row.")
    if n >= 4 and pt.repeated_block(password):
        add("repeated_pattern", CRITICAL, "The whole password is a short block repeated over and over.")

    if pt.find_numeric_sequence(password):
        add("numeric_sequence", WARNING, "Contains a predictable number sequence (like 123 or 987).")
    if pt.find_alpha_sequence(password):
        add("alpha_sequence", WARNING, "Contains an alphabetical sequence (like abc or xyz).")
    if pt.find_keyboard_walk(password):
        add("keyboard_pattern", WARNING, "Contains a keyboard pattern (like qwer or asdf).")

    if pt.has_leet(password) and pt.unleet(password) != lowered and (
        pt.unleet(password) in pt.common_passwords() or pt.contains_common_word(password)
    ):
        add("predictable_substitution", WARNING,
            "Uses predictable look-alike substitutions (like @ for a, 0 for o). Attackers try these automatically.")

    if pt.contains_common_word(password):
        add("common_word", WARNING, "Contains a very common word or name.")

    if pt.has_date_like(password):
        add("date_pattern", WARNING, "Looks like it contains a year or date, which are easy to guess.")

    if n >= 6 and password.isdigit():
        add("digits_only", CRITICAL, "Only digits - a very small search space.")
    elif n >= 6 and password.isalpha() and (password.islower() or password.isupper()):
        add("single_case_letters", WARNING, "Only letters of one case - limited variety.")

    # repeated words: any chunk of >=3 letters occurring twice
    letters = "".join(ch for ch in lowered if ch.isalpha())
    if len(letters) >= 8:
        for size in range(3, len(letters) // 2 + 1):
            chunks = [letters[i:i + size] for i in range(len(letters) - size + 1)]
            if len(chunks) != len(set(chunks)) and size >= 4:
                add("repeated_words", INFO, "Parts of the password repeat (the same word or chunk appears twice).")
                break

    return found


def severity_rank(sev: str) -> int:
    return {CRITICAL: 0, WARNING: 1, INFO: 2}.get(sev, 3)


def sorted_weaknesses(items: list[Weakness]) -> list[Weakness]:
    return sorted(items, key=lambda w: severity_rank(w.severity))

"""Beginner-friendly improvement suggestions driven by detected weaknesses.

Suggestions never repeat or quote the password.
"""

from __future__ import annotations

from modules.weakness_detector import Weakness

_BY_CODE = {
    "empty": "Enter a password to analyse.",
    "very_short": "Make it much longer. Aim for at least 12 characters - 16 or more is better.",
    "short": "Add more length. Each extra character makes guessing much harder.",
    "common_password": "Don't use a password many people use. Pick something unique, or let a generator create it.",
    "repeated_chars": "Avoid repeating the same character several times in a row.",
    "repeated_pattern": "Don't repeat one short block over and over; it adds almost no strength.",
    "numeric_sequence": "Avoid number sequences like 123 or 987. Use random digits instead.",
    "alpha_sequence": "Avoid alphabet sequences like abc or xyz.",
    "keyboard_pattern": "Avoid keyboard patterns like qwerty or asdf - attackers try them first.",
    "predictable_substitution": "Swapping letters for look-alike symbols (a to @, o to 0) is well known to attackers and adds little.",
    "common_word": "Avoid common words and names, even with small changes.",
    "date_pattern": "Avoid birthdays, years and other dates - they are easy to guess.",
    "digits_only": "Add letters and symbols, or better, use a long random passphrase.",
    "single_case_letters": "Add variety - but remember length and randomness help more than variety.",
    "repeated_words": "Avoid repeating the same word or chunk within the password.",
}

_GENERAL = [
    "Avoid personal information (names, pets, birthdays, places) - attackers try it first.",
    "Prefer a randomly generated password (menu option 6) stored in a reputable password manager.",
    "Or use a random passphrase of 5+ words (menu option 7) - long, but easier to remember.",
    "Use a different password for every account.",
    "Turn on two-factor authentication wherever it is offered.",
]


def suggest(weaknesses: list[Weakness], score: int | None = None,
            engine_suggestions: list[str] | None = None) -> list[str]:
    out: list[str] = []
    for w in weaknesses:
        text = _BY_CODE.get(w.code)
        if text and text not in out:
            out.append(text)
    for text in engine_suggestions or []:
        if text and text not in out:
            out.append(text)
    if score is not None and score >= 4 and not weaknesses:
        out.append("This looks good. Make sure it is unique to this one account.")
        out.append(_GENERAL[3])
        out.append(_GENERAL[4])
        return out
    out.extend(g for g in _GENERAL if g not in out)
    return out

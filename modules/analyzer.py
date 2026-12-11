"""Password strength analysis.

Primary engine: zxcvbn (pattern-aware). If zxcvbn is not installed or fails,
a simplified built-in estimator is used and the result says so
(``engine == "builtin"``). The built-in estimator is far less thorough than
zxcvbn (small dictionaries only) and is intended as a safety net.

Results never contain the password.
"""

from __future__ import annotations

import math
import unicodedata

from modules import patterns as pt
from modules.crack_estimator import ANALYZER_SCENARIOS, estimate
from modules.entropy_analyzer import classify, estimate_pool_size
from modules.weakness_detector import CRITICAL, detect, sorted_weaknesses

try:  # pragma: no cover - depends on environment
    import zxcvbn as _zxcvbn_module
    _HAVE_ZXCVBN = True
except Exception:  # ImportError or broken install
    _zxcvbn_module = None
    _HAVE_ZXCVBN = False

SCORE_LABELS = {0: "Very Weak", 1: "Weak", 2: "Fair", 3: "Strong", 4: "Very Strong"}
ZXCVBN_MAX_LENGTH = 72  # zxcvbn gets slow on very long input; analysis uses the first 72 chars
ENGINE_ZXCVBN = "zxcvbn"
ENGINE_BUILTIN = "builtin"

DISCLAIMER = (
    "Strength scores are approximations from a model of how attackers guess, "
    "not scientific guarantees."
)


def zxcvbn_available() -> bool:
    return _HAVE_ZXCVBN


def score_from_guesses(guesses_log10: float) -> int:
    """Same thresholds zxcvbn uses (guesses < 1e3+5, 1e6+5, 1e8+5, 1e10+5)."""
    g = 10 ** guesses_log10 if guesses_log10 < 300 else float("inf")
    if g < 1e3 + 5:
        return 0
    if g < 1e6 + 5:
        return 1
    if g < 1e8 + 5:
        return 2
    if g < 1e10 + 5:
        return 3
    return 4


def _int_from_log10(x: float) -> int:
    if x < 15:
        return max(1, int(round(10 ** x)))
    exp = int(math.floor(x))
    mantissa = 10 ** (x - exp)
    return int(round(mantissa * 1e6)) * 10 ** (exp - 6)


# --------------------------------------------------------------------------
# Built-in fallback estimator (minimum-cost segmentation).
# --------------------------------------------------------------------------

def _strip_accents(text: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFKD", text) if not unicodedata.combining(c))


def _char_cardinality(ch: str) -> int:
    if ch.isascii():
        if ch.islower() or ch.isupper():
            return 26
        if ch.isdigit():
            return 10
        return 33
    return 100


def _is_seq(s: str) -> bool:
    if len(s) < 3:
        return False
    diffs = {ord(s[i]) - ord(s[i - 1]) for i in range(1, len(s))}
    return diffs in ({1}, {-1}) and all(c.isalnum() and c.isascii() for c in s)


def _in_keyboard(s: str) -> bool:
    if len(s) < 4:
        return False
    low = s.lower()
    return any(low in row or low in row[::-1] for row in pt.KEYBOARD_ROWS)


def builtin_guesses_log10(password: str) -> float:
    n = len(password)
    if n == 0:
        return 0.0
    ranks = pt.common_password_rank()
    inf = float("inf")
    best = [inf] * (n + 1)
    best[0] = 0.0
    seg_penalty = math.log10(2)
    log_pool = math.log10(max(2, estimate_pool_size(password)))
    for i in range(1, n + 1):
        for j in range(i):
            if best[j] == inf:
                continue
            s = password[j:i]
            cost = (i - j) * log_pool
            low = s.lower()
            plain = _strip_accents(pt.unleet(s))
            leet_n = sum(1 for c in s if c in pt.LEET_MAP and not c.isalpha())
            if leet_n * 3 > len(s):  # mostly symbols/digits: not credible leetspeak
                plain = low
            extra = 0.0
            if s != low:
                flips = sum(1 for k in range(1, len(s)) if s[k].isupper() != s[k - 1].isupper())
                extra += math.log10(2) * (1 + flips)
            if plain != low:
                extra += math.log10(2) * (1 + sum(1 for c in s if c in pt.LEET_MAP))
            rank = ranks.get(low) or ranks.get(plain)
            if rank:
                cost = min(cost, math.log10(rank + 1) + extra)
            elif len(plain) >= 4 and plain.isalpha() and plain.isascii():
                # Letters that read like text (possibly with look-alike symbols): the
                # built-in estimator has no big dictionary, so conservatively assume
                # natural-language-like text (~2 bits per character).
                cost = min(cost, len(s) * 0.602 + extra)
            if _is_seq(s):
                cost = min(cost, math.log10(26 * 2 * len(s)))
            if len(s) >= 3 and len(set(s)) == 1:
                cost = min(cost, math.log10(_char_cardinality(s[0])) + math.log10(len(s)))
            if _in_keyboard(s):
                cost = min(cost, math.log10(40 * 4 * len(s)))
            if len(s) == 4 and s.isdigit() and 1900 <= int(s) <= 2099:
                cost = min(cost, math.log10(120))
            total = best[j] + cost + (seg_penalty if j > 0 else 0)
            if total < best[i]:
                best[i] = total
    return max(best[n], 0.0)


# --------------------------------------------------------------------------

def _run_zxcvbn(text: str):
    res = _zxcvbn_module.zxcvbn(text)
    guesses = res.get("guesses", 1)
    log10 = res.get("guesses_log10")
    if log10 is None:
        log10 = math.log10(guesses) if guesses and guesses > 0 else 0.0
    pattern_names = sorted({m.get("pattern", "") for m in res.get("sequence", []) if m.get("pattern")})
    fb = res.get("feedback", {}) or {}
    return {
        "score": int(res.get("score", 0)),
        "guesses": guesses,
        "guesses_log10": float(log10),
        "patterns": pattern_names,
        "feedback_warning": fb.get("warning") or "",
        "feedback_suggestions": [s for s in (fb.get("suggestions") or []) if s],
    }


def analyze(password: str) -> dict:
    """Analyze ``password`` and return a result dict WITHOUT the password in it."""
    n = len(password)
    counts = classify(password)
    classes = sum(1 for v in counts.values() if v)
    weaknesses = sorted_weaknesses(detect(password))

    truncated = n > ZXCVBN_MAX_LENGTH
    sample = password[:ZXCVBN_MAX_LENGTH]

    engine = ENGINE_BUILTIN
    zres = None
    if n and _HAVE_ZXCVBN:
        try:
            zres = _run_zxcvbn(sample)
            engine = ENGINE_ZXCVBN
        except Exception:  # never include exception args: they may contain the password
            zres = None
    if zres is None:
        if n == 0:
            log10 = 0.0
        else:
            log10 = builtin_guesses_log10(sample)
        score = score_from_guesses(log10)
        if score == 4 and n < 12:
            score = 3  # conservative: the built-in estimator cannot award "Very Strong" to short passwords
        if n < 8:
            score = min(score, 1)  # ...nor better than "Weak" below 8 characters
        zres = {
            "score": score,
            "guesses": _int_from_log10(log10),
            "guesses_log10": log10,
            "patterns": [],
            "feedback_warning": "",
            "feedback_suggestions": [],
        }
    if n == 0:
        zres.update(score=0, guesses=1, guesses_log10=0.0)

    guesses = zres["guesses"]
    est = estimate(guesses, zres["guesses_log10"], rates=ANALYZER_SCENARIOS)

    positives = []
    if n >= 16:
        positives.append(f"Good length ({n} characters).")
    elif n >= 12:
        positives.append(f"Decent length ({n} characters).")
    if classes >= 3:
        positives.append(f"Mixes {classes} kinds of characters (this helps a little, but length and randomness matter more).")
    if n and not any(w.severity == CRITICAL for w in weaknesses) and not weaknesses:
        positives.append("None of PERFECTPASS's common weak-pattern checks matched.")
    if zres["score"] >= 3:
        positives.append("Hard to guess even for pattern-aware attackers (by this model).")
    if truncated:
        positives.append(f"Only the first {ZXCVBN_MAX_LENGTH} characters were analysed (very long input).")

    return {
        "length": n,
        "counts": counts,
        "unique_chars": len(set(password)),
        "variety": classes,
        "score": zres["score"],
        "label": SCORE_LABELS[zres["score"]],
        "engine": engine,
        "guesses": guesses,
        "guesses_log10": zres["guesses_log10"],
        "estimate": est,
        "patterns": zres["patterns"],
        "feedback_warning": zres["feedback_warning"],
        "feedback_suggestions": zres["feedback_suggestions"],
        "weaknesses": weaknesses,
        "positives": positives,
        "truncated": truncated,
        "disclaimer": DISCLAIMER,
    }

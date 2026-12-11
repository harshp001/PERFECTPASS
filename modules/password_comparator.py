"""Compare two passwords locally. Results contain no password text."""

from __future__ import annotations

from modules.analyzer import analyze
from modules.entropy_analyzer import entropy_bits
from modules.recommendations import suggest


def _verdict(log_a: float, log_b: float) -> str:
    diff = log_a - log_b
    if abs(diff) < 0.3:  # within ~2x
        return "tie"
    return "A" if diff > 0 else "B"


def compare(pw_a: str, pw_b: str) -> dict:
    a, b = analyze(pw_a), analyze(pw_b)
    winner = _verdict(a["guesses_log10"], b["guesses_log10"])
    diff = abs(a["guesses_log10"] - b["guesses_log10"])

    if winner == "tie":
        summary = "Both passwords have similar estimated resistance."
        ratio_text = None
    else:
        stronger = "A" if winner == "A" else "B"
        ratio_text = (
            f"Password {stronger} is estimated to need about 10^{diff:.1f} times more guesses."
            if diff >= 1 else f"Password {stronger} is estimated to need roughly {10 ** diff:.1f}x more guesses."
        )
        summary = f"Password {stronger} is estimated to be stronger."

    codes_a = {w.code for w in a["weaknesses"]}
    codes_b = {w.code for w in b["weaknesses"]}
    recs = []
    weaker = a if winner == "B" else b if winner == "A" else None
    if weaker is not None:
        label = "A" if weaker is a else "B"
        recs.append(f"Consider replacing password {label} with a longer, randomly generated one.")
        recs.extend(suggest(weaker["weaknesses"], weaker["score"], weaker["feedback_suggestions"])[:3])
    else:
        recs.extend(suggest(a["weaknesses"] or b["weaknesses"], min(a["score"], b["score"]))[:4])
    if pw_a == pw_b:
        recs.insert(0, "Both entries are identical.")

    return {
        "a": a, "b": b,
        "winner": winner,
        "summary": summary,
        "ratio_text": ratio_text,
        "length": (a["length"], b["length"]),
        "entropy_bits": (entropy_bits(pw_a), entropy_bits(pw_b)),
        "weakness_counts": (len(codes_a), len(codes_b)),
        "only_a": sorted(codes_a - codes_b),
        "only_b": sorted(codes_b - codes_a),
        "recommendations": recs,
    }

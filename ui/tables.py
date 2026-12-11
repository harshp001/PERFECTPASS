"""Table builders (kept to two or three columns so they fit narrow screens)."""

from __future__ import annotations

from ui import styles
from utils.formatting import format_guesses, strength_bar

_KV_COLUMNS = [("Item", {"style": "cyan", "no_wrap": False}), ("Value", {"style": "white"})]


def kv_table(title: str, rows: list[tuple[str, str]]):
    tbl = styles.make_table(title, _KV_COLUMNS)
    for key, value in rows:
        tbl.add_row(key, value)
    return tbl


def strength_line(score: int, label: str) -> str:
    style = styles.SCORE_STYLES.get(score, "white")
    return f"[{style}]{strength_bar(score)}  {score}/4  {label}[/{style}]"


def crack_time_table(estimate: dict, title: str = "Estimated time to guess"):
    tbl = styles.make_table(title, [("Attacker scenario", {"style": "white"}),
                                    ("Time", {"style": "bold", "justify": "right"})])
    for row in estimate["rows"]:
        tbl.add_row(row["scenario"].label, row["display"])
    return tbl


def exhaustive_table(exhaustive: dict):
    tbl = styles.make_table("Full brute-force search (average case)", [
        ("Attacker speed", {"style": "white"}), ("Time", {"style": "bold", "justify": "right"})])
    for row in exhaustive["rows"]:
        tbl.add_row(row["scenario"].label, row["display"])
    return tbl


def characters_table(analysis: dict):
    counts = analysis["counts"]
    return kv_table("Character makeup", [
        ("Length", str(analysis["length"])),
        ("Lowercase", str(counts["lower"])),
        ("Uppercase", str(counts["upper"])),
        ("Digits", str(counts["digits"])),
        ("Symbols", str(counts["symbols"])),
        ("Other (non-ASCII)", str(counts["other"])),
        ("Unique characters", str(analysis["unique_chars"])),
    ])


def guesses_text(analysis: dict) -> str:
    return format_guesses(analysis["guesses"])

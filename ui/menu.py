"""Main menu definition and rendering."""

from __future__ import annotations

from ui import styles

MENU_ITEMS: list[tuple[str, str]] = [
    ("1", "Password Strength Analyzer"),
    ("2", "Advanced Password Security Audit"),
    ("3", "Brute-Force Resistance Estimator"),
    ("4", "Password Weakness Detector"),
    ("5", "Password Improvement Suggestions"),
    ("6", "Secure Password Generator"),
    ("7", "Secure Passphrase Generator"),
    ("8", "Password Breach Checker"),
    ("9", "Compare Two Passwords"),
    ("10", "Password Entropy Analyzer"),
    ("11", "Security Knowledge Center"),
    ("12", "Application Settings"),
    ("13", "About PERFECTPASS"),
    ("0", "Exit"),
]

VALID_CHOICES = {key for key, _ in MENU_ITEMS}


def show_menu() -> None:
    c = styles.console
    tbl = styles.make_table("Main Menu", [("#", {"style": "bold cyan", "justify": "right", "no_wrap": True}),
                                          ("Option", {"style": "white"})])
    for key, label in MENU_ITEMS:
        tbl.add_row(f"\\[{key}]" if styles.HAVE_RICH else f"[{key}]", label)
    c.print(tbl)


def normalize_choice(text: str) -> str:
    return (text or "").strip().strip("[]")

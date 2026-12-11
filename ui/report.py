"""Report rendering. Nothing here ever receives or prints the password itself."""

from __future__ import annotations

from modules import crack_estimator
from modules.analyzer import ENGINE_BUILTIN, ENGINE_ZXCVBN
from modules.entropy_analyzer import EXPLANATION as ENTROPY_EXPLANATION
from ui import styles, tables
from ui.styles import esc
from utils.formatting import format_guesses

SEVERITY_ICON = {"critical": "[bold red]CRITICAL[/bold red]", "warning": "[yellow]WARNING [/yellow]", "info": "[cyan]NOTE    [/cyan]"}


def _p(*args, **kwargs):
    styles.console.print(*args, **kwargs)


def show_engine(analysis: dict) -> None:
    if analysis["engine"] == ENGINE_ZXCVBN:
        _p("[grey62]Engine: zxcvbn (pattern-aware)[/grey62]")
    else:
        _p("[yellow]Engine: simplified built-in estimator (zxcvbn unavailable) - less accurate.[/yellow]")


def show_weaknesses(weaknesses) -> None:
    if not weaknesses:
        _p("[green]No common weakness patterns detected.[/green]")
        return
    _p("[bold]Detected weaknesses[/bold]")
    for w in weaknesses:
        _p(f"  {SEVERITY_ICON.get(w.severity, '')} {esc(w.message)}")


def show_positives(positives: list[str]) -> None:
    if positives:
        _p("[bold]Positive characteristics[/bold]")
        for text in positives:
            _p(f"  [green]+[/green] {esc(text)}")


def show_suggestions(suggestions: list[str]) -> None:
    _p("[bold]Suggestions[/bold]")
    for i, text in enumerate(suggestions, 1):
        _p(f"  {i}. {esc(text)}")


def show_analysis(a: dict, detailed: bool = False) -> None:
    _p(styles.make_panel(tables.strength_line(a["score"], a["label"]), title="Strength", style="cyan"))
    show_engine(a)
    _p(f"Estimated guesses: [bold]{format_guesses(a['guesses'])}[/bold]")
    if a["feedback_warning"]:
        _p(f"[yellow]Engine warning:[/yellow] {esc(a['feedback_warning'])}")
    if a["patterns"]:
        _p("Patterns found: " + esc(", ".join(a["patterns"])))
    _p(tables.crack_time_table(a["estimate"]))
    _p(tables.characters_table(a))
    show_weaknesses(a["weaknesses"])
    show_positives(a["positives"])
    _p(f"[grey62]{esc(a['disclaimer'])}[/grey62]")


def show_crack_estimate(est: dict, extra_rate: float | None = None) -> None:
    _p(styles.make_panel(
        f"Estimated guesses (pattern-aware): [bold]{est['guesses_display']}[/bold]\n"
        f"[grey62]{esc(est['assumption'])}[/grey62]", title="Guess estimate", style="cyan"))
    _p(tables.crack_time_table(est))
    if est.get("exhaustive"):
        ex = est["exhaustive"]
        _p(f"Character pool: {ex['pool']}  |  Length: {ex['length']}  |  "
           f"Full search space: {ex['space_display']} combinations")
        _p(tables.exhaustive_table(ex))
        _p(f"[grey62]{esc(ex['note'])}[/grey62]")
    _p(f"[yellow]{esc(est['notes'])}[/yellow]")


def show_attack_explanations() -> None:
    _p("[bold]Attack types explained[/bold]")
    for name, text in crack_estimator.EXPLANATIONS.items():
        _p(f"[cyan]{esc(name)}[/cyan]: {esc(text)}")


def show_entropy(info: dict, analysis: dict | None = None) -> None:
    rows = [
        ("Length", str(info["length"])),
        ("Character pool size", str(info["pool_size"])),
        ("Bits per character", f"{info['bits_per_char']:.2f}"),
        ("Theoretical entropy", f"{info['bits']:.1f} bits ({info['label']})"),
    ]
    if analysis is not None:
        rows.append(("Pattern-aware guesses", f"{format_guesses(analysis['guesses'])} "
                                              f"(~{analysis['guesses_log10'] * 3.3219:.1f} bits)"))
        rows.append(("Pattern-aware score", f"{analysis['score']}/4 {analysis['label']}"))
    _p(tables.kv_table("Entropy analysis", rows))
    if analysis is not None and analysis["guesses_log10"] * 3.3219 + 10 < info["bits"]:
        _p("[yellow]The pattern-aware estimate is much lower than the theoretical entropy: this password "
           "has predictable structure, so its real strength is lower than its 'shape' suggests.[/yellow]")
    _p(f"[grey62]{esc(ENTROPY_EXPLANATION)}[/grey62]")


def show_comparison(cmp: dict) -> None:
    a, b = cmp["a"], cmp["b"]
    tbl = styles.make_table("Comparison", [("", {"style": "cyan"}), ("A", {"justify": "right"}), ("B", {"justify": "right"})])
    tbl.add_row("Strength", f"{a['score']}/4 {a['label']}", f"{b['score']}/4 {b['label']}")
    tbl.add_row("Est. guesses", format_guesses(a["guesses"]), format_guesses(b["guesses"]))
    tbl.add_row("Length", str(cmp["length"][0]), str(cmp["length"][1]))
    tbl.add_row("Theoretical bits", f"{cmp['entropy_bits'][0]:.0f}", f"{cmp['entropy_bits'][1]:.0f}")
    tbl.add_row("Weaknesses found", str(cmp["weakness_counts"][0]), str(cmp["weakness_counts"][1]))
    fast_a = a["estimate"]["rows"][-1]["display"]
    fast_b = b["estimate"]["rows"][-1]["display"]
    tbl.add_row("Offline fast hash", fast_a, fast_b)
    _p(tbl)
    style = "green" if cmp["winner"] != "tie" else "yellow"
    _p(f"[{style}]{esc(cmp['summary'])}[/{style}]")
    if cmp["ratio_text"]:
        _p(esc(cmp["ratio_text"]))
    if cmp["only_a"]:
        _p("Weaknesses only in A: " + esc(", ".join(cmp["only_a"])))
    if cmp["only_b"]:
        _p("Weaknesses only in B: " + esc(", ".join(cmp["only_b"])))
    show_suggestions(cmp["recommendations"])
    _p(f"[grey62]{esc(a['disclaimer'])}[/grey62]")


def show_breach_result(result) -> None:
    from modules.breach_checker import NOT_FOUND_NOTE, format_count
    if result.found:
        _p(styles.make_panel(
            f"[bold red]Found in known breaches {format_count(result.count)} time(s).[/bold red]\n"
            "Do not use this password anywhere. Change it if you already do.", title="Breach check", style="red"))
    else:
        _p(styles.make_panel(
            "[green]Not found in the Pwned Passwords dataset.[/green]\n" + esc(NOT_FOUND_NOTE),
            title="Breach check", style="green"))


def show_about() -> None:
    from config import APP_FULL_NAME, APP_VERSION
    _p(styles.make_panel(
        f"[bold cyan]{esc(APP_FULL_NAME)}[/bold cyan]\nVersion {APP_VERSION}\n\n"
        "A local-first password analysis and generation toolkit for Android (Termux) and Linux.\n\n"
        "Privacy: passwords are read with hidden input, analysed in memory, and never written to disk "
        "or logged. Only the optional breach check uses the network, and it sends only the first 5 "
        "characters of a SHA-1 hash.\n\n"
        "Limits: strength figures are estimates. Python cannot guarantee that every copy of a password is "
        "erased from memory, and clipboard contents may be readable by other apps.\n\n"
        "Licence: MIT. Wordlist: see data/wordlist/WORDLIST_LICENSE.md.", title="About", style="cyan"))

"""Interactive prompts. Passwords are only read through utils.security.read_password."""

from __future__ import annotations

from ui import styles
from utils import security
from utils.security import PasswordInputError
from utils.validation import ValidationError, parse_int


def _input(prompt: str) -> str:
    styles.console.print(prompt, end="")
    return input()


def ask_text(prompt: str, default: str = "") -> str:
    suffix = f" [{default}]" if default != "" else ""
    answer = _input(f"[cyan]{styles.esc(prompt)}{styles.esc(suffix)}:[/cyan] ").strip()
    return answer if answer != "" else default


def ask_int(prompt: str, default: int, minimum: int, maximum: int) -> int:
    while True:
        raw = ask_text(f"{prompt} ({minimum}-{maximum})", str(default))
        try:
            return parse_int(raw, minimum, maximum, "a number")
        except ValidationError as exc:
            styles.console.print(f"[red]{exc}[/red]")


def ask_yes_no(prompt: str, default: bool = True) -> bool:
    hint = "Y/n" if default else "y/N"
    while True:
        raw = _input(f"[cyan]{styles.esc(prompt)} ({hint}):[/cyan] ").strip().lower()
        if raw == "":
            return default
        if raw in ("y", "yes"):
            return True
        if raw in ("n", "no"):
            return False
        styles.console.print("[red]Please answer y or n.[/red]")


def pause() -> None:
    _input("[grey62]Press Enter to return to the menu...[/grey62]")


def ask_password(label: str = "Password", allow_empty: bool = False) -> str | None:
    """Hidden password prompt. Returns None (with a friendly message) when unusable."""
    styles.console.print("[grey62]Typing is hidden. Nothing is saved or logged.[/grey62]")
    try:
        return security.read_password(f"{label} (hidden): ", allow_empty=allow_empty)
    except PasswordInputError as exc:
        styles.console.print(f"[yellow]{styles.esc(str(exc))}[/yellow]")
        return None

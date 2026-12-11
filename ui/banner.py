"""Startup banner (kept narrow for phone terminals)."""

from __future__ import annotations

from config import APP_NAME, APP_VERSION
from ui import styles


def show_banner() -> None:
    c = styles.console
    title = f"[bold cyan]P E R F E C T   P A S S[/bold cyan]"
    body = (
        f"{title}\n"
        "[white]Advanced Password Intelligence Toolkit[/white]\n"
        f"[grey62]v{APP_VERSION}  |  100% local analysis  |  no passwords stored[/grey62]"
    )
    c.print(styles.make_panel(body, title=APP_NAME, style="cyan"))


def show_engine_notice(zxcvbn_ok: bool, rich_ok: bool) -> None:
    c = styles.console
    if not zxcvbn_ok:
        c.print("[yellow]Notice:[/yellow] zxcvbn is not installed. A simplified built-in estimator "
                "is being used, which is less accurate. Run the install script to enable zxcvbn.")
    if not rich_ok:
        c.print("[yellow]Notice:[/yellow] 'rich' is not installed, so a plain-text interface is shown.")

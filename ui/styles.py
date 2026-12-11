"""Theme, console factory and Rich / fallback selection."""

from __future__ import annotations

try:  # pragma: no cover - depends on environment
    from rich import box
    from rich.console import Console
    from rich.panel import Panel
    from rich.table import Table
    HAVE_RICH = True
except Exception:  # rich missing: use plain-text stand-ins
    from ui._fallback import Console, Panel, Table
    box = None
    HAVE_RICH = False

# Colour scheme
BRAND = "bold cyan"
GOOD = "bold green"
WARN = "yellow"
BAD = "bold red"
TEXT = "white"
MUTED = "grey62"

SCORE_STYLES = {0: "bold red", 1: "red", 2: "yellow", 3: "green", 4: "bold green"}
SEVERITY_STYLES = {"critical": "bold red", "warning": "yellow", "info": "cyan"}

console = Console(highlight=False)


def configure(color: bool = True, ascii_only: bool = False) -> None:
    """(Re)create the shared console from settings."""
    global console, _ASCII
    _ASCII = ascii_only
    console = Console(highlight=False, no_color=not color) if HAVE_RICH else Console()


_ASCII = False


def table_box():
    if not HAVE_RICH:
        return None
    return box.ASCII if _ASCII else box.ROUNDED


def panel_box():
    if not HAVE_RICH:
        return None
    return box.ASCII if _ASCII else box.ROUNDED


def make_panel(content, title: str | None = None, style: str = "cyan"):
    if HAVE_RICH:
        return Panel(content, title=title, border_style=style, box=panel_box(), padding=(0, 1))
    return Panel(content, title=title)


def make_table(title: str | None = None, columns: list[tuple[str, dict]] | None = None, header: bool = True):
    if HAVE_RICH:
        tbl = Table(title=title, box=table_box(), show_header=header, header_style="bold cyan",
                    title_style="bold cyan", pad_edge=False, expand=False)
    else:
        tbl = Table(title=title, show_header=header)
    for name, opts in columns or []:
        if HAVE_RICH:
            tbl.add_column(name, **opts)
        else:
            tbl.add_column(name)
    return tbl


def esc(text: str) -> str:
    """Escape ``[`` so literal text is never treated as markup."""
    return str(text).replace("[", "\\[")

"""Minimal plain-text stand-ins for the parts of Rich that PERFECTPASS uses.

Used only when the ``rich`` package is not installed, so the application still
runs (without colour). Install the requirements to get the full interface.
"""

from __future__ import annotations

import re
import shutil
import sys
import textwrap
from contextlib import contextmanager

_TAG_RE = re.compile(r"\[/?[a-zA-Z#@][^\[\]]*\]")


def strip_markup(text: str) -> str:
    text = str(text).replace("\\[", "\x00")  # protect escaped brackets
    text = _TAG_RE.sub("", text)
    return text.replace("\x00", "[")


class Console:
    def __init__(self, *args, **kwargs):
        self._fixed_width = kwargs.get("width")

    @property
    def width(self) -> int:
        if self._fixed_width:
            return self._fixed_width
        return max(30, min(shutil.get_terminal_size((80, 24)).columns, 100))

    def print(self, *objects, **kwargs):
        end = kwargs.get("end", "\n")
        if not objects:
            sys.stdout.write("\n")
            return
        parts = []
        for obj in objects:
            if hasattr(obj, "render_plain"):
                parts.append(obj.render_plain(self.width))
            else:
                parts.append(strip_markup(obj))
        sys.stdout.write(" ".join(parts) + end)
        sys.stdout.flush()

    def rule(self, title: str = "", **kwargs):
        title = strip_markup(title)
        line = "-" * self.width
        if title:
            pad = f" {title} "
            line = (pad.center(self.width, "-"))[: self.width]
        sys.stdout.write(line + "\n")

    def clear(self):
        sys.stdout.write("\n")

    @contextmanager
    def status(self, message: str, **kwargs):
        sys.stdout.write(strip_markup(message) + "\n")
        sys.stdout.flush()
        yield


class Panel:
    def __init__(self, renderable, title=None, subtitle=None, border_style=None, **kwargs):
        self.renderable = renderable
        self.title = title

    def render_plain(self, width: int) -> str:
        inner = max(10, width - 4)
        body = strip_markup(self.renderable) if not hasattr(self.renderable, "render_plain") \
            else self.renderable.render_plain(inner)
        lines = []
        for para in body.split("\n"):
            lines.extend(textwrap.wrap(para, inner) or [""])
        title = f" {strip_markup(self.title)} " if self.title else ""
        top = "+" + title.center(width - 2, "-")[: width - 2] + "+"
        out = [top]
        out += ["| " + ln.ljust(inner) + " |" for ln in lines]
        out.append("+" + "-" * (width - 2) + "+")
        return "\n".join(out)


class Table:
    def __init__(self, title=None, show_header=True, **kwargs):
        self.title = title
        self.show_header = show_header
        self.columns: list[str] = []
        self.rows: list[list[str]] = []

    def add_column(self, header="", **kwargs):
        self.columns.append(strip_markup(header))

    def add_row(self, *cells):
        self.rows.append([strip_markup(c) for c in cells])

    def render_plain(self, width: int) -> str:
        out = []
        if self.title:
            out.append(strip_markup(self.title))
        ncols = len(self.columns)
        widths = [len(h) for h in self.columns]
        for row in self.rows:
            for i, cell in enumerate(row):
                widths[i] = max(widths[i], max((len(x) for x in cell.split("\n")), default=0))
        if ncols and sum(widths) + 3 * (ncols - 1) <= width:
            if self.show_header and any(self.columns):
                out.append("   ".join(h.ljust(widths[i]) for i, h in enumerate(self.columns)).rstrip())
                out.append("-" * min(width, sum(widths) + 3 * (ncols - 1)))
            for row in self.rows:
                out.append("   ".join(c.ljust(widths[i]) for i, c in enumerate(row)).rstrip())
        else:  # too wide for this terminal: stack each row
            for row in self.rows:
                for i, cell in enumerate(row):
                    label = self.columns[i] if i < ncols and self.columns[i] else ""
                    prefix = f"{label}: " if label else ""
                    out.extend(textwrap.wrap(prefix + cell, width) or [""])
                out.append("")
        return "\n".join(out)

"""Best-effort clipboard support.

Clipboard contents can be read by other apps and clipboard managers, so the UI
always warns the user. The text is passed to helper programs on stdin (never on
the command line, where it could show up in process listings).
"""

from __future__ import annotations

import shutil
import subprocess

CLIPBOARD_WARNING = (
    "Clipboard warning: other apps or clipboard managers may be able to read "
    "copied text. Paste it where you need it, then clear the clipboard."
)

# (program, args) candidates in order of preference.
_COPY_COMMANDS = (
    ("termux-clipboard-set", []),
    ("wl-copy", []),
    ("xclip", ["-selection", "clipboard"]),
    ("xsel", ["--clipboard", "--input"]),
    ("pbcopy", []),
)


def _find_command():
    for program, args in _COPY_COMMANDS:
        if shutil.which(program):
            return program, args
    return None


def clipboard_available() -> bool:
    return _find_command() is not None


def copy_text(text: str) -> tuple[bool, str]:
    """Copy ``text``. Returns (success, message). Never raises, never echoes ``text``."""
    found = _find_command()
    if found is None:
        return False, (
            "No clipboard tool found. On Termux install 'termux-api' "
            "(pkg install termux-api) and the Termux:API app."
        )
    program, args = found
    try:
        result = subprocess.run(
            [program, *args], input=text.encode("utf-8"), timeout=5,
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False,
        )
    except (OSError, subprocess.SubprocessError):
        return False, "The clipboard tool could not be started."
    if result.returncode != 0:
        return False, "The clipboard tool reported an error."
    return True, "Copied to clipboard."


def clear_clipboard() -> tuple[bool, str]:
    ok, msg = copy_text("")
    return ok, "Clipboard cleared." if ok else msg

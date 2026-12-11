"""Password input helpers.

Python strings are immutable, so a password can never be reliably wiped from
memory (especially on Android). We therefore only minimise exposure: hidden
input, no logging, no persistence, and error messages that never echo input.
"""

from __future__ import annotations

import getpass


class PasswordInputError(Exception):
    """Raised for unusable password input. The message never contains the password."""


def read_password(prompt: str = "Password (hidden): ", allow_empty: bool = False) -> str:
    """Read a password without echoing it to the terminal."""
    try:
        value = getpass.getpass(prompt)
    except (EOFError, getpass.GetPassWarning) as exc:  # pragma: no cover - env specific
        raise PasswordInputError("Hidden input is not available in this terminal.") from exc
    if not value and not allow_empty:
        raise PasswordInputError("No password entered.")
    return value


def safe_error(exc: BaseException) -> str:
    """Describe an exception without leaking its arguments (which may hold secrets)."""
    return type(exc).__name__

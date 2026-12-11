"""PERFECTPASS configuration.

Only NON-SENSITIVE preferences are stored (never passwords, hashes or keys).
Settings live in a small JSON file:

    $PERFECTPASS_CONFIG_DIR/settings.json   (if the variable is set)
    ~/.config/perfectpass/settings.json     (default)
"""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

APP_NAME = "PERFECTPASS"
APP_FULL_NAME = "PERFECTPASS - Advanced Password Intelligence Toolkit"
APP_VERSION = "1.0.0"

BASE_DIR = Path(__file__).resolve().parent
WORDLIST_PATH = BASE_DIR / "data" / "wordlist" / "perfectpass-wordlist.txt"
COMMON_PASSWORDS_PATH = BASE_DIR / "data" / "common_passwords.txt"

# Password generator limits
MIN_PASSWORD_LENGTH = 8
MAX_PASSWORD_LENGTH = 128
MAX_BATCH = 20

# Passphrase limits
MIN_WORDS = 3
MAX_WORDS = 12

# Breach checker network behaviour
HIBP_RANGE_URL = "https://api.pwnedpasswords.com/range/"
NETWORK_TIMEOUT_SECONDS = 8
NETWORK_MAX_RETRIES = 2

DEFAULT_SETTINGS: dict[str, Any] = {
    "online_breach_check": True,       # allow the optional online breach check
    "confirm_before_online": True,     # ask before each online check
    "online_check_acknowledged": False,  # user has read the privacy explanation
    "generator_length": 20,
    "generator_upper": True,
    "generator_lower": True,
    "generator_digits": True,
    "generator_symbols": True,
    "generator_exclude_ambiguous": False,
    "passphrase_words": 6,
    "color": True,                     # coloured output
    "ascii_only": False,               # plain ASCII borders (older terminals)
}

_BOOL_KEYS = {
    "online_breach_check", "confirm_before_online", "online_check_acknowledged",
    "generator_upper", "generator_lower", "generator_digits",
    "generator_symbols", "generator_exclude_ambiguous", "color", "ascii_only",
}
_INT_RANGES = {
    "generator_length": (MIN_PASSWORD_LENGTH, MAX_PASSWORD_LENGTH),
    "passphrase_words": (MIN_WORDS, MAX_WORDS),
}


def config_dir() -> Path:
    override = os.environ.get("PERFECTPASS_CONFIG_DIR")
    if override:
        return Path(override).expanduser()
    return Path.home() / ".config" / "perfectpass"


def settings_path() -> Path:
    return config_dir() / "settings.json"


def sanitize_settings(raw: Any) -> dict[str, Any]:
    """Merge ``raw`` onto the defaults, dropping unknown keys / bad values."""
    result = dict(DEFAULT_SETTINGS)
    if not isinstance(raw, dict):
        return result
    for key, default in DEFAULT_SETTINGS.items():
        if key not in raw:
            continue
        value = raw[key]
        if key in _BOOL_KEYS:
            if isinstance(value, bool):
                result[key] = value
        elif key in _INT_RANGES:
            lo, hi = _INT_RANGES[key]
            if isinstance(value, int) and not isinstance(value, bool) and lo <= value <= hi:
                result[key] = value
    return result


def load_settings(path: Path | None = None) -> dict[str, Any]:
    """Load settings; any problem (missing/corrupt file) yields defaults."""
    path = path or settings_path()
    try:
        with open(path, "r", encoding="utf-8") as fh:
            return sanitize_settings(json.load(fh))
    except (OSError, ValueError):
        return dict(DEFAULT_SETTINGS)


def save_settings(settings: dict[str, Any], path: Path | None = None) -> bool:
    """Save settings. Returns False (never raises) if the file can't be written."""
    path = path or settings_path()
    clean = sanitize_settings(settings)
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(".tmp")
        with open(tmp, "w", encoding="utf-8") as fh:
            json.dump(clean, fh, indent=2, sort_keys=True)
        os.replace(tmp, path)
        return True
    except OSError:
        return False

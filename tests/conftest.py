"""Shared test setup. Tests use only obviously dummy passwords."""

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


@pytest.fixture(autouse=True)
def isolated_config(tmp_path, monkeypatch):
    """Never touch the real user's settings directory during tests."""
    monkeypatch.setenv("PERFECTPASS_CONFIG_DIR", str(tmp_path / "cfg"))
    yield

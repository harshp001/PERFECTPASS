"""End-to-end menu navigation with scripted input.

Checks every menu option runs, that exiting works, and that none of the
(dummy) passwords typed ever appear in the program's output or on disk.
"""

import getpass
import builtins
import os
from pathlib import Path

import pytest

import config
import main
from modules import breach_checker

DUMMY_PASSWORDS = ["Dummy-Alpha-Pass-7391", "Dummy-Bravo-Pass-5184", "Dummy-Charlie-Pass-2260"]


@pytest.fixture
def run_app(monkeypatch, capsys):
    def _run(answers, passwords):
        answers = iter(answers)
        pws = iter(passwords)
        monkeypatch.setattr(builtins, "input", lambda *a: next(answers))
        monkeypatch.setattr(getpass, "getpass", lambda prompt="": next(pws))
        # Never touch the real network in tests
        monkeypatch.setattr(breach_checker, "default_fetcher",
                            lambda prefix, timeout: (_ for _ in ()).throw(OSError("offline in tests")))
        rc = main.main([])
        return rc, capsys.readouterr().out
    return _run


def test_exit_immediately(run_app):
    rc, out = run_app(["0"], [])
    assert rc == 0
    assert "Main Menu" in out and "Goodbye" in out


def test_invalid_menu_choice_then_exit(run_app):
    rc, out = run_app(["abc", "99", "0"], [])
    assert rc == 0
    assert out.count("not a menu option") == 2


def test_every_option_runs_and_no_password_is_echoed(run_app, tmp_path):
    answers = [
        "1", "",                                   # analyzer + pause
        "2", "n", "",                              # audit, decline breach check, pause
        "3", "2e9", "",                            # estimator with custom rate
        "4", "",                                   # weakness detector
        "5", "",                                   # suggestions
        "6", "16", "y", "y", "y", "y", "n", "2", "", "",       # generator (2 passwords), no actions, pause
        "7", "5", "-", "n", "n", "1", "", "",      # passphrase, pause
        "8", "n", "",                              # breach checker: decline consent
        "9", "",                                   # compare
        "10", "",                                  # entropy
        "11", "1", "", "0",                        # knowledge centre
        "12", "0",                                 # settings (back)
        "13", "",                                  # about
        "0",
    ]
    # password prompts: options 1-5 (5), 8 (1), 9 (2), 10 (1)
    passwords = [DUMMY_PASSWORDS[0]] * 6 + [DUMMY_PASSWORDS[1], DUMMY_PASSWORDS[2]] + [DUMMY_PASSWORDS[0]]
    rc, out = run_app(answers, passwords)
    assert rc == 0
    for pw in DUMMY_PASSWORDS:
        assert pw not in out
    # no password written anywhere under the config dir or project data
    cfg = Path(os.environ["PERFECTPASS_CONFIG_DIR"])
    if cfg.exists():
        for f in cfg.rglob("*"):
            if f.is_file():
                text = f.read_text()
                assert all(pw not in text for pw in DUMMY_PASSWORDS)
    assert "Strength" in out and "Entropy analysis" in out and "Comparison" in out


def test_breach_check_offline_is_friendly(run_app):
    # consent: acknowledge + agree; the fake fetcher raises OSError => offline message
    rc, out = run_app(["8", "y", "", "0"], [DUMMY_PASSWORDS[0]])
    assert rc == 0
    assert "Breach check failed" in out
    assert DUMMY_PASSWORDS[0] not in out


def test_breach_check_declined_sends_nothing(run_app, monkeypatch):
    sent = []
    monkeypatch.setattr(breach_checker, "check_password", lambda *a, **k: sent.append(1))
    rc, out = run_app(["8", "n", "", "0"], [DUMMY_PASSWORDS[0]])
    assert rc == 0 and not sent and "cancelled" in out.lower()


def test_breach_check_disabled_in_settings(run_app):
    s = dict(config.DEFAULT_SETTINGS, online_breach_check=False)
    config.save_settings(s)
    rc, out = run_app(["8", "", "0"], [])
    assert rc == 0 and "disabled" in out.lower()


def test_settings_toggle_persists(run_app):
    rc, out = run_app(["12", "1", "0", "0"], [])
    assert rc == 0
    assert config.load_settings()["online_breach_check"] is False


def test_ctrl_c_inside_feature_returns_to_menu(monkeypatch, capsys):
    answers = iter(["1", "0"])
    monkeypatch.setattr(builtins, "input", lambda *a: next(answers))

    def interrupt(prompt=""):
        raise KeyboardInterrupt
    monkeypatch.setattr(getpass, "getpass", interrupt)
    assert main.main([]) == 0
    assert "Cancelled" in capsys.readouterr().out


def test_ctrl_c_at_menu_exits_cleanly(monkeypatch, capsys):
    def interrupt(*a):
        raise KeyboardInterrupt
    monkeypatch.setattr(builtins, "input", interrupt)
    assert main.main([]) == 0


def test_empty_password_is_handled(run_app):
    rc, out = run_app(["1", "", "0"], [""])
    assert rc == 0 and "No password entered" in out


def test_version_flag(capsys):
    assert main.main(["--version"]) == 0
    assert "1.0.0" in capsys.readouterr().out


def test_password_input_goes_through_getpass():
    src = Path(main.__file__).parent.joinpath("utils", "security.py").read_text()
    assert "getpass.getpass" in src


def test_exception_handler_does_not_leak(monkeypatch, capsys):
    from modules import analyzer

    def explode(pw):
        raise RuntimeError("LEAK-" + pw)
    monkeypatch.setattr(analyzer, "analyze", explode)
    answers = iter(["1", "", "0"])
    monkeypatch.setattr(builtins, "input", lambda *a: next(answers))
    monkeypatch.setattr(getpass, "getpass", lambda prompt="": "dummy-secret-xyz")
    assert main.main([]) == 0
    out = capsys.readouterr().out
    assert "LEAK-" not in out and "dummy-secret-xyz" not in out
    assert "RuntimeError" in out

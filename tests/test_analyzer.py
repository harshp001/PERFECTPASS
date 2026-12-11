import secrets
import string

import pytest

from modules import analyzer
from modules.analyzer import analyze, score_from_guesses


def _random_password(n=24):
    alphabet = string.ascii_letters + string.digits + "!@#$%^&*"
    return "".join(secrets.choice(alphabet) for _ in range(n))


def test_empty_password_is_very_weak_and_safe():
    r = analyze("")
    assert r["score"] == 0
    assert r["length"] == 0
    assert any(w.code == "empty" for w in r["weaknesses"])


def test_very_short_password_is_weak():
    r = analyze("aB3$")
    assert r["score"] <= 2
    assert any(w.code == "very_short" for w in r["weaknesses"])


def test_common_password_scores_low():
    r = analyze("password")
    assert r["score"] <= 1
    assert any(w.code == "common_password" for w in r["weaknesses"])


def test_repeated_characters_flagged_and_weak():
    r = analyze("aaaaaaaaaaaa")
    assert r["score"] <= 1
    assert any(w.code == "repeated_chars" for w in r["weaknesses"])


def test_sequential_pattern_flagged():
    r = analyze("abcd1234")
    codes = {w.code for w in r["weaknesses"]}
    assert "numeric_sequence" in codes and "alpha_sequence" in codes
    assert r["score"] <= 1


def test_keyboard_pattern_flagged():
    r = analyze("qwertyuiop")
    assert any(w.code == "keyboard_pattern" for w in r["weaknesses"])
    assert r["score"] <= 1


def test_complexity_alone_does_not_make_it_strong():
    # all four character classes but a very predictable structure
    r = analyze("Password1!")
    assert r["score"] <= 2


def test_strong_random_password_scores_high():
    r = analyze(_random_password(24))
    assert r["score"] >= 3


def test_long_password_is_handled_and_marked_truncated():
    r = analyze(_random_password(300))
    assert r["truncated"] is True
    assert r["score"] >= 3


def test_unicode_input_does_not_crash():
    r = analyze("пароль-密码-🔒-ñandú")
    assert r["length"] == len("пароль-密码-🔒-ñandú")
    assert r["counts"]["other"] > 0
    assert 0 <= r["score"] <= 4


def test_result_never_contains_the_password():
    pw = "Dummy-Unique-Value-2468"
    r = analyze(pw)
    assert pw not in repr(r)
    assert pw.lower() not in repr(r).lower()


def test_scores_are_native_zxcvbn_labels():
    assert analyzer.SCORE_LABELS == {0: "Very Weak", 1: "Weak", 2: "Fair", 3: "Strong", 4: "Very Strong"}


@pytest.mark.parametrize("log10,expected", [(0, 0), (2.9, 0), (4, 1), (7, 2), (9, 3), (11, 4), (500, 4)])
def test_score_thresholds(log10, expected):
    assert score_from_guesses(log10) == expected


def test_crack_times_present_for_four_scenarios():
    r = analyze("some-dummy-phrase-123")
    assert len(r["estimate"]["rows"]) == 4


def test_zxcvbn_engine_used_when_installed():
    pytest.importorskip("zxcvbn")
    r = analyze("correct-horse-dummy-battery")
    assert r["engine"] == "zxcvbn"


def test_builtin_engine_reported_when_zxcvbn_missing(monkeypatch):
    monkeypatch.setattr(analyzer, "_HAVE_ZXCVBN", False)
    r = analyze("some-dummy-phrase-123")
    assert r["engine"] == "builtin"


def test_zxcvbn_failure_falls_back_without_leaking(monkeypatch):
    def boom(_):
        raise RuntimeError("secret-value-should-not-leak")
    monkeypatch.setattr(analyzer, "_HAVE_ZXCVBN", True)
    monkeypatch.setattr(analyzer, "_run_zxcvbn", boom)
    r = analyze("dummy-input-abc")
    assert r["engine"] == "builtin"
    assert "secret-value-should-not-leak" not in repr(r)


def test_zxcvbn_adapter_maps_documented_result_shape(monkeypatch):
    """Adapter test with a stub that mimics zxcvbn's documented result dictionary.

    (The real engine is covered by test_zxcvbn_engine_used_when_installed when
    zxcvbn is available.)
    """
    from types import SimpleNamespace

    def fake(pw):
        return {
            "score": 3, "guesses": 123456789, "guesses_log10": 8.09,
            "feedback": {"warning": "Dummy warning.", "suggestions": ["Dummy suggestion."]},
            "sequence": [{"pattern": "dictionary", "token": pw[:3]}, {"pattern": "bruteforce", "token": pw[3:]}],
        }
    monkeypatch.setattr(analyzer, "_HAVE_ZXCVBN", True)
    monkeypatch.setattr(analyzer, "_zxcvbn_module", SimpleNamespace(zxcvbn=fake))
    r = analyze("dummy-adapter-input")
    assert r["engine"] == "zxcvbn" and r["score"] == 3 and r["label"] == "Strong"
    assert r["guesses"] == 123456789
    assert r["patterns"] == ["bruteforce", "dictionary"]
    assert r["feedback_warning"] == "Dummy warning."
    assert "dummy-adapter-input" not in repr(r)

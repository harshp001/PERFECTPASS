import pytest

from modules.recommendations import suggest
from modules.weakness_detector import detect


def codes(pw):
    return {w.code for w in detect(pw)}


@pytest.mark.parametrize("pw,expected", [
    ("", "empty"),
    ("ab1", "very_short"),
    ("zzzzqk", "repeated_chars"),
    ("xx123456xx", "numeric_sequence"),
    ("xxabcdxx", "alpha_sequence"),
    ("zqwertyzq", "keyboard_pattern"),
    ("password", "common_password"),
    ("abcabcabc", "repeated_pattern"),
    ("19841984x", "date_pattern"),
    ("12345678", "digits_only"),
])
def test_detects_expected_weakness(pw, expected):
    assert expected in codes(pw)


def test_leet_substitution_detected():
    assert "predictable_substitution" in codes("p@ssw0rd")


def test_random_looking_string_has_no_critical_findings():
    found = detect("v8#Lq2!zN5$wT9&k")
    assert not [w for w in found if w.severity == "critical"]


def test_messages_never_contain_password():
    pw = "Unique-Dummy-qwerty-123"
    for w in detect(pw):
        assert pw not in w.message
        assert "qwerty" not in w.message.lower().replace("qwerty or asdf", "")


def test_unicode_does_not_crash():
    detect("пароль密码🔒")


def test_recommendations_follow_detected_weaknesses():
    tips = suggest(detect("qwerty123"), 0)
    joined = " ".join(tips).lower()
    assert "keyboard" in joined
    assert "longer" in joined or "length" in joined


def test_recommendations_for_strong_clean_password_are_short():
    tips = suggest([], 4)
    assert tips and len(tips) <= 4

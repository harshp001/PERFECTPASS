import pytest

from utils.validation import (ValidationError, parse_int, validate_count, validate_length,
                              validate_rate, validate_separator, validate_word_count)


def test_parse_int_ok_and_errors():
    assert parse_int(" 12 ", 1, 20) == 12
    for bad in ("abc", "", "1.5", "99", "0", None):
        with pytest.raises(ValidationError):
            parse_int(bad, 1, 20)


def test_error_messages_are_beginner_friendly():
    with pytest.raises(ValidationError) as exc:
        parse_int("abc", 1, 20, "a number")
    assert "whole number" in str(exc.value)


def test_validate_length_bounds():
    assert validate_length(8) == 8 and validate_length(128) == 128
    for bad in (7, 129, True, "9"):
        with pytest.raises(ValidationError):
            validate_length(bad)


def test_validate_count_and_words():
    assert validate_count(1) == 1 and validate_word_count(3) == 3
    with pytest.raises(ValidationError):
        validate_count(0)
    with pytest.raises(ValidationError):
        validate_word_count(2)


@pytest.mark.parametrize("text,value", [("1000", 1000.0), ("1e9", 1e9), ("1,000,000", 1e6)])
def test_validate_rate_ok(text, value):
    assert validate_rate(text) == value


@pytest.mark.parametrize("text", ["", "abc", "0", "-5", "inf", "nan", "1e30"])
def test_validate_rate_rejects(text):
    with pytest.raises(ValidationError):
        validate_rate(text)


def test_validate_separator():
    assert validate_separator("-") == "-"
    assert validate_separator("") == ""
    assert validate_separator(" ") == " "
    for bad in ("abcd", "\n", "\t"):
        with pytest.raises(ValidationError):
            validate_separator(bad)

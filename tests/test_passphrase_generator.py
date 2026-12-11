import math

import pytest

from modules import passphrase_generator as pp
from utils.validation import ValidationError


@pytest.fixture(scope="module")
def wl():
    return pp.load_wordlist()


def test_wordlist_is_usable(wl):
    assert len(wl) >= 256
    assert len(set(wl)) == len(wl)
    assert all(w.isalpha() and w == w.lower() for w in wl)


def test_word_count_and_separator(wl):
    phrase = pp.generate_passphrase(pp.PassphraseSettings(words=5, separator="."), wl)
    parts = phrase.split(".")
    assert len(parts) == 5
    assert all(p in wl for p in parts)


def test_capitalize(wl):
    phrase = pp.generate_passphrase(pp.PassphraseSettings(words=4, separator="-", capitalize=True), wl)
    assert all(p[0].isupper() for p in phrase.split("-"))


def test_add_number_adds_two_digits(wl):
    for _ in range(30):
        phrase = pp.generate_passphrase(pp.PassphraseSettings(words=4, separator="-", add_number=True), wl)
        digits = [c for c in phrase if c.isdigit()]
        assert len(digits) == 2


def test_empty_separator_allowed(wl):
    phrase = pp.generate_passphrase(pp.PassphraseSettings(words=3, separator=""), wl)
    assert phrase.isalpha()


@pytest.mark.parametrize("words", [0, 1, 2, 13, 100, -1])
def test_invalid_word_counts(words, wl):
    with pytest.raises(ValidationError):
        pp.generate_passphrase(pp.PassphraseSettings(words=words), wl)


def test_invalid_separator(wl):
    with pytest.raises(ValidationError):
        pp.generate_passphrase(pp.PassphraseSettings(separator="toolong"), wl)
    with pytest.raises(ValidationError):
        pp.generate_passphrase(pp.PassphraseSettings(separator="\t"), wl)


def test_tiny_wordlist_rejected():
    with pytest.raises(pp.WordlistError):
        pp.generate_passphrase(pp.PassphraseSettings(), ("a", "b", "c"))


def test_missing_wordlist_gives_clear_error(tmp_path):
    with pytest.raises(pp.WordlistError):
        pp.load_wordlist(tmp_path / "nope.txt")


def test_entropy_estimate(wl):
    bits = pp.entropy_bits(pp.PassphraseSettings(words=6), len(wl))
    assert math.isclose(bits, 6 * math.log2(len(wl)))
    with_num = pp.entropy_bits(pp.PassphraseSettings(words=6, add_number=True), len(wl))
    assert with_num > bits


def test_generation_varies(wl):
    phrases = {pp.generate_passphrase(pp.PassphraseSettings(words=6), wl) for _ in range(30)}
    assert len(phrases) == 30


def test_uses_secrets_not_random():
    import inspect
    src = inspect.getsource(pp)
    assert "import random" not in src and "secrets" in src

import math

from modules.entropy_analyzer import (analyze_entropy, entropy_bits, entropy_label,
                                      estimate_pool_size)


def test_empty_password_zero_entropy():
    assert entropy_bits("") == 0.0
    assert estimate_pool_size("") == 0


def test_pool_sizes():
    assert estimate_pool_size("abc") == 26
    assert estimate_pool_size("abcDEF") == 52
    assert estimate_pool_size("abc123") == 36
    assert estimate_pool_size("abC1!") == 26 + 26 + 10 + 33
    assert estimate_pool_size("ñ") == 100


def test_entropy_formula():
    assert math.isclose(entropy_bits("abcdefgh"), 8 * math.log2(26))
    assert math.isclose(entropy_bits("1234"), 4 * math.log2(10))


def test_longer_means_more_entropy():
    assert entropy_bits("abcdefghij") > entropy_bits("abcdefgh")


def test_labels():
    assert entropy_label(10) == "Very low"
    assert entropy_label(30) == "Low"
    assert entropy_label(50) == "Moderate"
    assert entropy_label(70) == "High"
    assert entropy_label(120) == "Very high"


def test_analysis_has_no_password_text():
    pw = "DummyValue99"
    info = analyze_entropy(pw)
    assert pw not in repr(info)
    assert info["length"] == len(pw)
    assert info["classes_present"] == 3


def test_unicode_counts_as_other():
    info = analyze_entropy("пароль")
    assert info["counts"]["other"] == 6
    assert info["pool_size"] == 100


def test_predictable_password_has_high_theoretical_but_low_real_strength():
    from modules.analyzer import analyze
    pw = "Password1!"
    assert entropy_bits(pw) > 55            # looks decent on paper
    assert analyze(pw)["score"] <= 2        # pattern-aware view disagrees

import math

from modules.crack_estimator import SPEED_SCENARIOS, estimate, time_for_guesses
from utils.formatting import format_duration, format_guesses, safe_seconds


def test_estimate_has_four_speed_scenarios():
    est = estimate(10 ** 9)
    assert len(est["rows"]) == len(SPEED_SCENARIOS) == 4


def test_time_scales_with_rate():
    slow = time_for_guesses(10 ** 12, 1e3)["seconds"]
    fast = time_for_guesses(10 ** 12, 1e9)["seconds"]
    assert math.isclose(slow / fast, 1e6, rel_tol=1e-6)


def test_extreme_guess_counts_do_not_overflow():
    huge = 10 ** 1000  # far beyond float range
    est = estimate(huge)
    assert est["guesses_log10"] > 999
    for row in est["rows"]:
        assert "years" in row["display"]


def test_float_infinity_guesses_handled():
    sec, log_s = safe_seconds(float("inf"), 1e9)
    assert sec == float("inf") and log_s == float("inf")


def test_tiny_and_invalid_guesses_are_clamped():
    est = estimate(0)
    assert est["guesses"] == 1
    assert est["rows"][0]["display"] in ("instantly", "less than a second")


def test_exhaustive_estimate_included_without_exposing_password():
    pw = "dummyPass123"
    est = estimate(1000, password=pw)
    assert est["exhaustive"]["length"] == len(pw)
    assert est["exhaustive"]["pool"] == 62
    assert pw not in repr(est)


def test_notes_never_claim_impossible():
    est = estimate(10 ** 50)
    assert "No password is 'impossible'" in est["notes"]


def test_format_duration_ranges():
    assert format_duration(float("-inf")) == "instantly"
    assert "second" in format_duration(1)
    assert "year" in format_duration(math.log10(3.2e9 * 5))
    assert format_duration(500).startswith("about 10^")


def test_format_guesses():
    assert format_guesses(1234) == "1,234"
    assert format_guesses(10 ** 12).endswith("x 10^12")
    assert format_guesses(10 ** 500).endswith("x 10^500")

import hashlib
import socket
import urllib.error

import pytest

from modules import breach_checker as bc

DUMMY = "dummy-breach-test-value"


def _sha(pw):
    return hashlib.sha1(pw.encode()).hexdigest().upper()


def test_hash_is_split_5_and_35():
    prefix, suffix = bc.split_hash(DUMMY)
    assert len(prefix) == 5 and len(suffix) == 35
    assert prefix + suffix == _sha(DUMMY)


def test_known_sha1_vector():
    # SHA-1("abc") test vector - not a real password in use
    assert bc.sha1_hex("abc") == "A9993E364706816ABA3E25717850C26C9CD0D89D"


def test_only_prefix_is_sent():
    sent = []

    def fetch(prefix, timeout):
        sent.append(prefix)
        return ""
    bc.check_password(DUMMY, fetcher=fetch)
    assert sent == [_sha(DUMMY)[:5]]
    assert all(len(s) == 5 for s in sent)


def test_found_with_count():
    suffix = _sha(DUMMY)[5:]
    body = f"0018A45C4D1DEF81644B54AB7F969B88D65:3\r\n{suffix}:42\r\nFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFF:1"
    res = bc.check_password(DUMMY, fetcher=lambda p, t: body)
    assert res.found and res.count == 42


def test_not_found():
    res = bc.check_password(DUMMY, fetcher=lambda p, t: "0018A45C4D1DEF81644B54AB7F969B88D65:3")
    assert not res.found and res.count == 0


def test_padded_zero_count_entries_are_not_matches():
    suffix = _sha(DUMMY)[5:]
    res = bc.check_password(DUMMY, fetcher=lambda p, t: f"{suffix}:0")
    assert not res.found


def test_case_insensitive_suffix_match():
    suffix = _sha(DUMMY)[5:].lower()
    assert bc.check_password(DUMMY, fetcher=lambda p, t: f"{suffix}:7").found


def test_timeout_is_retried_then_reported():
    calls = []

    def fetch(prefix, timeout):
        calls.append(timeout)
        raise socket.timeout("timed out")
    with pytest.raises(bc.TimeoutError_):
        bc.check_password(DUMMY, fetcher=fetch, retries=2, timeout=3, sleep=lambda s: None)
    assert len(calls) == 3 and calls[0] == 3


def test_offline_error_message_has_no_secrets():
    def fetch(prefix, timeout):
        raise urllib.error.URLError(OSError("Network is unreachable"))
    with pytest.raises(bc.OfflineError) as exc:
        bc.check_password(DUMMY, fetcher=fetch, retries=1, sleep=lambda s: None)
    text = str(exc.value)
    assert DUMMY not in text and _sha(DUMMY)[:5] not in text


def test_retry_then_success():
    state = {"n": 0}

    def fetch(prefix, timeout):
        state["n"] += 1
        if state["n"] < 2:
            raise urllib.error.URLError(OSError("temporary"))
        return ""
    assert not bc.check_password(DUMMY, fetcher=fetch, retries=2, sleep=lambda s: None).found
    assert state["n"] == 2


def test_http_429_is_retriable_and_404_is_not():
    def busy(prefix, timeout):
        raise urllib.error.HTTPError("u", 429, "busy", {}, None)
    with pytest.raises(bc.ServiceError):
        bc.check_password(DUMMY, fetcher=busy, retries=1, sleep=lambda s: None)

    calls = []

    def bad(prefix, timeout):
        calls.append(1)
        raise urllib.error.HTTPError("u", 404, "nope", {}, None)
    with pytest.raises(bc.ServiceError):
        bc.check_password(DUMMY, fetcher=bad, retries=3, sleep=lambda s: None)
    assert len(calls) == 1


def test_empty_password_rejected_without_network():
    def fetch(prefix, timeout):
        raise AssertionError("network must not be used")
    with pytest.raises(bc.BreachCheckError):
        bc.check_password("", fetcher=fetch)


def test_real_network_failure_is_handled_offline(monkeypatch):
    """default_fetcher against an unreachable address must raise a friendly error."""
    monkeypatch.setattr(bc, "HIBP_RANGE_URL", "https://127.0.0.1:9/range/")
    with pytest.raises(bc.BreachCheckError):
        bc.check_password(DUMMY, timeout=1, retries=0)


def test_not_found_note_does_not_claim_safety():
    assert "does NOT mean" in bc.NOT_FOUND_NOTE

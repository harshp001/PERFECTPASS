"""Optional breach check using the Have I Been Pwned "Pwned Passwords" range API.

k-anonymity method:
  1. SHA-1 hash the password locally.
  2. Send ONLY the first 5 hex characters (prefix) to the API.
  3. The API returns every hash suffix sharing that prefix (hundreds of them).
  4. The remaining 35 characters are compared locally.

The password and the full hash never leave the device, and are never logged.
Error messages deliberately contain no password or hash data.
"""

from __future__ import annotations

import hashlib
import socket
import time
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import Callable

from config import HIBP_RANGE_URL, NETWORK_MAX_RETRIES, NETWORK_TIMEOUT_SECONDS

USER_AGENT = "PERFECTPASS/1.0.0 (k-anonymity range query)"

PRIVACY_EXPLANATION = (
    "How the online check works:\n"
    "  1. Your password is hashed (SHA-1) on this device.\n"
    "  2. Only the FIRST 5 characters of that hash are sent to api.pwnedpasswords.com.\n"
    "  3. The service replies with all hash endings that start with those 5 characters.\n"
    "  4. Your device compares the rest locally.\n"
    "Your password and the full hash are never sent. The service (and anyone watching the "
    "connection) can see that you made a request and the 5-character prefix, plus your IP address."
)

NOT_FOUND_NOTE = (
    "Not found does NOT mean the password is safe: it may simply not have appeared in a "
    "known breach yet. Weak or reused passwords are risky either way."
)


class BreachCheckError(Exception):
    """Base error. Messages never contain the password or its hash."""


class OfflineError(BreachCheckError):
    pass


class TimeoutError_(BreachCheckError):
    pass


class ServiceError(BreachCheckError):
    pass


@dataclass(frozen=True)
class BreachResult:
    found: bool
    count: int  # 0 when not found


Fetcher = Callable[[str, float], str]


def sha1_hex(password: str) -> str:
    return hashlib.sha1(password.encode("utf-8")).hexdigest().upper()  # noqa: S324 - required by the HIBP API


def split_hash(password: str) -> tuple[str, str]:
    digest = sha1_hex(password)
    return digest[:5], digest[5:]


def default_fetcher(prefix: str, timeout: float) -> str:
    """Request the range for ``prefix`` (5 hex chars). Only the prefix is sent."""
    req = urllib.request.Request(
        HIBP_RANGE_URL + prefix,
        headers={"User-Agent": USER_AGENT, "Add-Padding": "true"},
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:  # noqa: S310 - fixed https URL
        if resp.status != 200:
            raise ServiceError(f"The service answered with status {resp.status}.")
        return resp.read().decode("utf-8", errors="replace")


def parse_range_response(body: str, suffix: str) -> BreachResult:
    for line in body.splitlines():
        line = line.strip()
        if not line or ":" not in line:
            continue
        candidate, _, count_text = line.partition(":")
        if candidate.strip().upper() == suffix:
            try:
                count = int(count_text.strip())
            except ValueError:
                count = 0
            if count > 0:  # padded entries have count 0 and are not real matches
                return BreachResult(True, count)
    return BreachResult(False, 0)


def check_password(password: str, fetcher: Fetcher | None = None,
                   timeout: float = NETWORK_TIMEOUT_SECONDS,
                   retries: int = NETWORK_MAX_RETRIES,
                   sleep: Callable[[float], None] = time.sleep) -> BreachResult:
    """Check ``password``. Raises BreachCheckError subclasses on network problems."""
    if not password:
        raise BreachCheckError("No password was provided.")
    fetch = fetcher or default_fetcher
    prefix, suffix = split_hash(password)

    last_error: BreachCheckError | None = None
    for attempt in range(max(0, retries) + 1):
        try:
            body = fetch(prefix, timeout)
            return parse_range_response(body, suffix)
        except (socket.timeout, TimeoutError):
            last_error = TimeoutError_("The request timed out.")
        except urllib.error.HTTPError as exc:
            if exc.code == 429 or exc.code >= 500:
                last_error = ServiceError(f"The service is busy or unavailable (status {exc.code}).")
            else:
                raise ServiceError(f"The service rejected the request (status {exc.code}).") from None
        except urllib.error.URLError as exc:
            if isinstance(exc.reason, (socket.timeout, TimeoutError)):
                last_error = TimeoutError_("The request timed out.")
            else:
                last_error = OfflineError("Could not connect. You may be offline or the service is blocked.")
        except BreachCheckError as exc:
            last_error = exc
        except OSError:
            last_error = OfflineError("A network error occurred. You may be offline.")
        if attempt < retries:
            sleep(min(2.0, 0.5 * (attempt + 1)))
    assert last_error is not None
    raise last_error


def format_count(count: int) -> str:
    return f"{count:,}"

"""Plays split-vectors.yaml against the pure calculation, without the API."""

import importlib
import signal
import time
from typing import Any

LIMIT = 2.0  # seconds, SPLIT-11


class TooSlow(BaseException):
    pass


def stop(*_: object) -> None:
    raise TooSlow


def play(vector: dict[str, Any]) -> str | None:
    """None when the answer is right, otherwise one line saying what was expected and found."""
    try:
        owners = importlib.import_module("nobati.modules.split.api").owners
    except ImportError, AttributeError:
        return "expected split.api.owners, found nothing: not_built"
    signal.signal(signal.SIGALRM, stop)
    signal.setitimer(signal.ITIMER_REAL, LIMIT)
    started = time.perf_counter()
    try:
        cannot = [[p - 1 for p in people] for people in vector["cannot"]]
        found = owners(vector["types"], vector["ratings"], cannot, vector["totals"])
    except TooSlow:
        return f"expected an answer within {LIMIT:.0f} s, found none"
    except Exception as error:
        return f"expected owners {vector['owners']}, found {type(error).__name__}: {error}"[:200]
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
    if time.perf_counter() - started > LIMIT:
        return f"expected an answer within {LIMIT:.0f} s, found a slower one"
    found = [p + 1 for p in found]
    return None if found == vector["owners"] else f"expected owners {vector['owners']}, found {found}"

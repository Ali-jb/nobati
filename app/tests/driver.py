"""What the step engine needs from whatever it plays scenarios against.

engine.py understands scenarios: names, times, values, expected values, and the steps now, do, rates,
see, nowhere, together, play and gives. It talks to the app only through a Driver, so the same engine
plays API scenarios in this process (api.py) and screen scenarios in a browser (browser.py).
"""

from dataclasses import dataclass
from typing import Any, Protocol


@dataclass
class Reply:
    status: int
    body: dict[str, Any]  # {"view": ..., ...} or {"error": code}


class Names(Protocol):
    """Given by the engine to drivers that have steps of their own."""

    def value(self, person: str, written: Any) -> Any:
        """Turns a written value into a real one: a name into its id, a view path into its value."""
        ...


class Failed(Exception):
    """A step did not hold. The message is one line: what was expected and what was found."""


class Driver(Protocol):
    own_steps: frozenset[str]  # kinds of step that this driver plays itself, such as "tap" or "raw"

    async def start(self) -> None: ...  # a new, empty app
    async def stop(self) -> None: ...
    async def clock(self, now: str) -> None: ...  # "2026-12-28T19:00", Tehran time
    async def command(self, person: str, name: str, data: dict[str, Any]) -> Reply: ...
    async def view(self, person: str) -> Reply: ...
    async def play(self, step: dict[str, Any], names: Names) -> None: ...  # one of own_steps; raises Failed

"""Which modules exist, and the fixed order in which they act. The only place that knows them all."""

from collections.abc import Callable
from datetime import date, timedelta
from types import ModuleType
from typing import Any

from ..core import Command, House, Moment, Part
from ..core.time import day_begins, day_index, house_day

MODULES: list[ModuleType] = []  # in the order of docs/engineering/architecture.md

type Handler = Callable[..., None]


def _all(name: str) -> dict[str, Any]:
    return {k: v for module in MODULES for k, v in getattr(module, name, {}).items()}


COMMANDS: dict[str, Command] = _all("commands")
PARTS: list[type[Part]] = [part for module in MODULES for part in getattr(module, "PARTS", [])]
DAY_STEPS: list[Handler] = [m.day_started for m in MODULES if hasattr(m, "day_started")]
WEEK_STEPS: list[Handler] = [m.week_started for m in MODULES if hasattr(m, "week_started")]


def send(house: House, event: str, moment: Moment, **values: Any) -> None:
    for module in MODULES:
        if handler := getattr(module, "events", {}).get(event):
            handler(house, moment, **values)


def catch_up(house: House, now: Moment, at_moment: Callable[[Any], Moment]) -> bool:
    """Lets every day and week that began since the last visit begin in its own moment (BASE-3)."""
    behind = house.begun < now.today
    while house.begun < now.today:
        day: date = house.begun + timedelta(days=1)
        moment = at_moment(day_begins(day))
        assert house_day(moment.at) == day
        house.begun = day
        for step in DAY_STEPS:
            step(house, moment)
        if day_index(day) == 0:
            for step in WEEK_STEPS:
                step(house, moment)
    return behind


def view(house: House, me: str, now: Moment) -> dict[str, Any]:
    return {
        k: v for module in MODULES if hasattr(module, "view") for k, v in module.view(house, me, now).items()
    }

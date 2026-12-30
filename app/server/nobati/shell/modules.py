"""Which modules exist, and the fixed order in which they act. The only place that knows them all."""

from collections.abc import Callable
from datetime import date, timedelta
from types import ModuleType
from typing import Any

from ..core import Command, House, Moment, Part
from ..core.time import day_begins, day_index, house_day, written
from ..modules.chores import api as chores
from ..modules.demo import api as demo
from ..modules.game import api as game
from ..modules.house import api as house_
from ..modules.plan import api as plan
from ..modules.setup import api as setup
from ..modules.split import api as split
from ..modules.week import api as week

# The order of docs/engineering/modules.md
MODULES: list[ModuleType] = [split, plan, house_, chores, setup, week, game, demo]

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
    seen: dict[str, Any] = {
        "time": {"now": written(now.at), "today": now.today.isoformat(), "week_start": now.week.isoformat()}
    }
    for module in MODULES:
        if hasattr(module, "view"):
            seen |= module.view(house, me, now)
    to_thank = game.turns_to_thank(house, me, now)  # thanks belong to a later module than the turns
    for turn in seen.get("turns", []):
        turn["can"] += ["sendThanks"] if turn["id"] in to_thank else []
    if "house" in seen:  # someone who left is named only while a turn here names them
        named = {t[who] for t in seen.get("turns", []) for who in ("owner", "done_by")}
        seen["house"]["former"] = [f for f in seen["house"]["former"] if f["id"] in named]
    return seen

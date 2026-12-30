"""The demo module. Other modules may only use this file."""

from datetime import timedelta
from typing import Any

from ...core import Data, House, Moment, Refused
from ...core.time import day_begins
from ..house.model import HousePart
from .build import build, mark_done, set_clock
from .model import DemoPart

PARTS = [DemoPart]
NEXT_MORNING = timedelta(hours=5)  # after 04:00: 09:00


def _real(house: House, now: Moment) -> Any:
    return now.at - timedelta(seconds=house[HousePart].clock_ahead)


def _create(house: House, _me: str, data: Data, now: Moment) -> Data:
    return {"me": build(house, data["start"], now, _real(house, now))}


def _restart(house: House, _me: str, data: Data, now: Moment) -> Data:
    real, old = _real(house, now), house[HousePart]
    house.parts.clear()
    me = build(house, data["start"], now, real)
    for device in old.devices:
        device.member = me
    house[HousePart].devices, house[HousePart].used = old.devices, old.used
    return {"me": me}


def _act_as(house: House, _me: str, data: Data, _now: Moment) -> Data:
    here = house[HousePart]
    if not any(m.id == data["member"] for m in here.members):
        raise Refused("not_found")
    for device in here.devices:  # a sample house has one visitor
        device.member = data["member"]
    return {"me": data["member"]}


def _move_clock(house: House, now: Moment, to: Any) -> None:
    set_clock(house, _real(house, now), to)


def _skip_day(house: House, _me: str, _data: Data, now: Moment) -> None:
    _move_clock(house, now, day_begins(now.today + timedelta(days=1)) + NEXT_MORNING)


def _skip_week(house: House, _me: str, _data: Data, now: Moment) -> None:
    """Every turn is done on its day (DEMO-5), up to the next week."""
    saturday = now.week + timedelta(weeks=1)
    day, then = now.today, now
    while True:
        mark_done(house, then)
        day += timedelta(days=1)
        if day >= saturday:
            break
        then = then.go_to(house, day_begins(day) + NEXT_MORNING)
    _move_clock(house, now, day_begins(saturday) + NEXT_MORNING)


def view(house: House, me: str, _now: Moment) -> dict[str, Any]:
    return {"demo": {"start": house[DemoPart].start} if house[HousePart].sample else None}


commands = {
    "createDemo": _create,
    "restartDemo": _restart,
    "actAs": _act_as,
    "skipDay": _skip_day,
    "skipWeek": _skip_week,
}

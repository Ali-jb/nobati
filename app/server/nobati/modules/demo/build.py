"""Makes the sample house (DEMO-1, DEMO-2) by doing what its people would have done."""

import math
from datetime import date, datetime, timedelta

from ...core import Data, House, Moment
from ...core.copy import copy
from ...core.time import day_begins, house_day, week_start
from ..chores import api as chores
from ..game import api as game
from ..house import api as house_api
from ..house.model import HousePart
from ..plan import api as plan
from ..setup import api as setup
from ..week import api as week
from .model import DemoPart

PEOPLE = ("sara", "nima", "arash")
GUESSES = {"sara": 60, "nima": 45, "arash": 35}
RATED = ("toilet", "vacuuming", "trash", "groceries", "kitchen", "dusting")
RATINGS = {"sara": (5, 2, 3, 4, 4, 1), "nima": (4, 4, 1, 3, 2, 3), "arash": (4, 3, 2, 5, 3, 5)}
LIVING_BEFORE_MONDAY = timedelta(days=36)  # five weeks and one day
MADE_BEFORE_MONDAY = timedelta(days=60)  # the trial then ends 30 days before today
MORNING, EVENING = timedelta(hours=6), timedelta(hours=15)  # after 04:00: 10:00 and 19:00


def set_clock(house: House, real: datetime, shows: datetime) -> None:
    """The sample house's own clock shows this when the real time is `real` (DEMO-4)."""
    house[HousePart].clock_ahead = math.ceil((shows - real).total_seconds())


def mark_done(house: House, now: Moment) -> None:
    """Every unfinished turn that is due by now is done by its owner."""
    due = [t for t in week.turns(house, now) if t.state != "done" and t.date <= now.today]
    for turn in due:
        if turn.owner:
            week.commands["markDone"](house, turn.owner, {"turn": turn.id}, now)


def _create(house: House, now: Moment) -> str:
    """سارا makes the house."""
    first = {"house": copy("ready.demo.house"), "name": copy("ready.demo.sara")}
    return (house_api.commands["createHouse"](house, "", first, now) or {})["me"]


def _join(house: House, sara: str, now: Moment) -> dict[str, str]:
    """The list is written and the other two come in. The house is then a sample house."""
    ids = {"sara": sara}
    together = {"template": "roommates", "eat_together": True}
    chores.commands["startChores"](house, sara, together, now)
    chores.commands["finishChores"](house, sara, {}, now)
    for who in PEOPLE[1:]:
        data: Data = {"code": house[HousePart].invite, "name": copy(f"ready.demo.{who}")}
        ids[who] = (house_api.commands["joinHouse"](house, "", data, now) or {})["me"]
    house[HousePart].sample, house[HousePart].invite = True, ""  # nobody can join (DEMO-7)
    house_api.commands["everyoneIsHere"](house, sara, {}, now)
    return ids


def _guess(house: House, me: str, who: str, now: Moment) -> None:
    setup.commands["guess"](house, me, {"percent": GUESSES[who]}, now)


def _rate(house: House, me: str, who: str, now: Moment) -> None:
    ids = {chore.icon: chore.id for chore in chores.chores(house)}
    for icon, value in zip(RATED, RATINGS[who], strict=True):
        setup.commands["rate"](house, me, {"chore": ids[icon], "value": value}, now)


def _story(house: House, now: Moment) -> str:
    """سارا still has to guess, so nobody has seen a total."""
    ids = _join(house, _create(house, now), now)
    for who in PEOPLE[1:]:
        _guess(house, ids[who], who, now)
    for who in PEOPLE[1:]:
        _rate(house, ids[who], who, now)
    return ids["sara"]


def _running(house: House, now: Moment, real: datetime) -> str:
    monday = week_start(house_day(real)) + timedelta(days=2)
    made: date = monday - MADE_BEFORE_MONDAY
    house.begun = made
    set_clock(house, real, day_begins(made) + EVENING)
    now = now.go_to(house, day_begins(made) + EVENING)
    sara = _create(house, now)
    # Bought in the trial, so it is added after it: 30 + 90 days from then is 60 days after today.
    plan.commands["buyPlus"](house, sara, {"period": "season"}, now)

    day: date = monday - LIVING_BEFORE_MONDAY
    now = now.go_to(house, day_begins(day) + MORNING)
    ids = _join(house, sara, now)
    for who in PEOPLE:
        _guess(house, ids[who], who, now)
    for member in ids.values():
        setup.commands["seenTotal"](house, member, {}, now)
    for who in PEOPLE:
        _rate(house, ids[who], who, now)
    for who in PEOPLE:
        setup.commands["acceptSplit"](house, ids[who], {}, now)
    while day < monday:
        mark_done(house, now.go_to(house, day_begins(day) + EVENING))
        day += timedelta(days=1)
    now = now.go_to(house, day_begins(monday) + EVENING)
    for member in ids.values():
        for item in game.view(house, member, now)["news"]:
            game.commands["seenNews"](house, member, {"news": item["id"]}, now)
    set_clock(house, real, day_begins(monday) + EVENING)
    return ids["sara"]


def build(house: House, start: str, now: Moment, real: datetime) -> str:
    """Fills an empty house and returns سارا, as whom the visitor begins."""
    house[DemoPart].start = start
    if start == "running":
        return _running(house, now, real)
    house.begun = house_day(real)
    set_clock(house, real, real)
    return _story(house, now.go_to(house, real))

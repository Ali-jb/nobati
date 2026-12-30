"""The plan module. Other modules may only use this file."""

from datetime import date, timedelta
from typing import Any

from ...core import Data, House, Moment, Refused
from ...core.time import house_day
from .model import PlanPart

TRIAL = timedelta(days=30)  # PLAN-1
PERIODS = {"month": timedelta(days=30), "season": timedelta(days=90)}  # PLAN-5
NOTICE = timedelta(days=3)  # PLAN-7

PARTS = [PlanPart]


def start(house: House, now: Moment) -> None:
    house[PlanPart].until = now.at + TRIAL


def has_everything(house: House, now: Moment) -> bool:
    until = house[PlanPart].until
    return until is not None and now.at < until


def _buy_plus(house: House, me: str, data: Data, now: Moment) -> None:
    period = data.get("period")
    if not isinstance(period, str) or period not in PERIODS:
        raise Refused("bad_input")
    part = house[PlanPart]
    left_until = max(part.until, now.at) if part.until else now.at
    part.until = left_until + PERIODS[period]  # PLAN-6
    part.period = period


def _last_day(house: House) -> date | None:
    until = house[PlanPart].until
    return house_day(until) if until else None


def view(house: House, me: str, now: Moment) -> dict[str, Any]:
    everything = has_everything(house, now)
    last = _last_day(house) if everything else None
    state = ("plus" if house[PlanPart].period else "trial") if everything else "free"
    return {"plan": {"state": state, "last_day": last and last.isoformat(), "everything": everything}}


def day_started(house: House, now: Moment) -> None:
    last = _last_day(house)
    if last and not house[PlanPart].period and now.today == last - NOTICE:
        now.send(house, "news", to=None, key="trial_ending", values={"date": last.isoformat()})


commands = {"buyPlus": _buy_plus}

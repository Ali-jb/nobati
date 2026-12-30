"""The game module. Other modules may only use this file."""

from datetime import timedelta
from typing import Any

from ...core import Data, House, Moment
from ..house import api as house_api
from . import news, room, thanks
from .model import GamePart
from .recap import recap

KEPT = timedelta(weeks=5)  # as long as the week module keeps turns

PARTS = [GamePart]


def turns_to_thank(house: House, me: str, now: Moment) -> set[str]:
    return thanks.turns_to_thank(house, me, now)


def view(house: House, me: str, now: Moment) -> dict[str, Any]:
    shown = recap(house, now)
    if shown:
        for line in shown["lines"]:
            line["can_thank"] = thanks.can_thank_line(house, me, line["member"], now)
    return {"news": news.listed(house, me, now), "room": room.view(house, now), "recap": shown}


def _remember_people(house: House, now: Moment) -> None:
    house[GamePart].people[now.week] = [m.id for m in house_api.active(house)]


def day_started(house: House, now: Moment) -> None:
    news.drop_old(house, now)


def week_started(house: House, now: Moment) -> None:
    part = house[GamePart]
    _remember_people(house, now)
    part.people = {week: ids for week, ids in part.people.items() if now.week - week <= KEPT}
    part.thanks = [t for t in part.thanks if now.week - t.week <= KEPT]


def _split_accepted(house: House, now: Moment, **_: Any) -> None:
    house[GamePart].since = now.week
    _remember_people(house, now)


def _agreement_ended(house: House, _now: Moment, **_: Any) -> None:
    part = house[GamePart]
    part.since, part.people = None, {}


def _member_left(house: House, _now: Moment, member: str, **_: Any) -> None:
    news.drop_of(house, member)


def _news(house: House, now: Moment, to: list[str] | None, key: str, values: Data) -> None:
    news.add(house, now, to, key, values)


def _turn_done(house: House, now: Moment, **_: Any) -> None:
    room.turn_done(house, now)


def _turn_undone(house: House, now: Moment, **_: Any) -> None:
    room.turn_undone(house, now)


events = {
    "news": _news,
    "member_left": _member_left,
    "split_accepted": _split_accepted,
    "agreement_ended": _agreement_ended,
    "turn_done": _turn_done,
    "turn_undone": _turn_undone,
}

commands = {"seenNews": news.seen, "chooseItem": room.choose, "sendThanks": thanks.send}

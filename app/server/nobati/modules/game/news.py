"""The private list of news (GAME-14)."""

from datetime import timedelta
from typing import Any

from ...core import Data, House, Moment
from ..house import api as house_api
from .model import GamePart, News

KEPT = timedelta(days=7)
# The order of the list in api.yaml
ORDER = (
    "item_arrived",
    "turn_taken",
    "swap_back",
    "turn_moved",
    "thanks_turn",
    "thanks_week",
    "add_accepted",
    "edit_accepted",
    "remove_accepted",
    "change_declined",
    "removal_declined",
    "member_joined",
    "member_left",
    "own_twice",
    "trial_ending",
)


def add(house: House, now: Moment, to: list[str] | None, key: str, values: dict[str, Any]) -> None:
    here = [m.id for m in house_api.members(house)]
    targets = [m.id for m in house_api.active(house)] if to is None else [m for m in to if m in here]
    texts = {name: str(value) for name, value in values.items()}
    house[GamePart].news.extend(
        News(id=now.new_id(), to=member, key=key, values=texts, at=now.at) for member in targets
    )


def drop_of(house: House, member: str) -> None:
    part = house[GamePart]
    part.news = [n for n in part.news if n.to != member]


def drop_old(house: House, now: Moment) -> None:
    part = house[GamePart]
    part.news = [n for n in part.news if now.at - n.at <= KEPT]


def seen(house: House, me: str, data: Data, _now: Moment) -> None:
    part = house[GamePart]
    part.news = [n for n in part.news if not (n.to == me and n.id == data["news"])]


def listed(house: House, me: str, now: Moment) -> list[Data]:
    mine = [n for n in reversed(house[GamePart].news) if n.to == me and now.at - n.at <= KEPT]
    # Stable sorts: the same moment keeps the order above, then the later one first.
    mine.sort(key=lambda n: ORDER.index(n.key))
    mine.sort(key=lambda n: n.at, reverse=True)
    return [{"id": n.id, "key": n.key, "values": n.values} for n in mine]

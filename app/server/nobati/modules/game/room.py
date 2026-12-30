"""The shared room (GAME-1 to 6)."""

from ...core import Data, House, Moment, Refused
from ..house import api as house_api
from ..plan import api as plan
from .model import GamePart

ITEMS = ("rug", "shelf", "lamp", "plant", "frame", "samovar", "tea")
FREE = ITEMS[:4]  # PLAN-2
NEEDS = {"tea": "shelf"}  # GAME-3
GOAL = 16


def _still_needs(house: House, item: str, now: Moment) -> str | None:
    if item in NEEDS and NEEDS[item] not in house[GamePart].items:
        return NEEDS[item]
    return None if item in FREE or plan.has_everything(house, now) else "plus"


def _allowed(house: House, item: str, now: Moment) -> bool:
    return item not in house[GamePart].items and _still_needs(house, item, now) is None


def _order(house: House) -> list[str]:
    known = house[GamePart].order
    return known + [m.id for m in house_api.members(house) if m.id not in known]


def _chooser(house: House) -> str | None:
    """The first active member after the one who chose last, in joining order."""
    order = _order(house)
    last = house[GamePart].last_chooser
    start = order.index(last) + 1 if last in order else 0
    active = {m.id for m in house_api.active(house)}
    return next((m for m in order[start:] + order[:start] if m in active), None)


def _next(house: House, now: Moment) -> str | None:
    part = house[GamePart]
    chosen = part.choice
    if chosen and part.choice_by == _chooser(house) and _allowed(house, chosen, now):
        return chosen
    return next((item for item in ITEMS if _allowed(house, item, now)), None)


def turn_done(house: House, now: Moment) -> None:
    part = house[GamePart]
    coming = _next(house, now)
    if coming is None:  # the bar stands still (GAME-6)
        return
    part.bar += 1
    if part.bar < GOAL:
        return
    part.order = _order(house)
    part.last_chooser = _chooser(house)
    part.items.append(coming)
    part.bar, part.choice, part.choice_by = 0, None, None
    now.send(house, "news", to=None, key="item_arrived", values={"item": coming})


def turn_undone(house: House, now: Moment) -> None:
    if _next(house, now) is not None:
        house[GamePart].bar = max(0, house[GamePart].bar - 1)


def choose(house: House, me: str, data: Data, now: Moment) -> None:
    item = data["item"]
    if item not in ITEMS:
        raise Refused("bad_input")
    part = house[GamePart]
    if _next(house, now) is not None and _chooser(house) != me:
        raise Refused("not_yours")
    needs = _still_needs(house, item, now)
    if item in part.items or needs not in (None, "plus"):
        raise Refused("not_possible")
    if needs == "plus":
        raise Refused("needs_plus")
    part.choice, part.choice_by = item, me


def view(house: House, now: Moment) -> Data:
    part = house[GamePart]
    coming = _next(house, now)
    return {
        "items": list(part.items),
        "next": coming,
        "chooser": _chooser(house) if coming else None,
        "bar": part.bar,
        "goal": GOAL,
        "complete": len(part.items) == len(ITEMS),
        "missing": [{"item": i, "needs": _still_needs(house, i, now)} for i in ITEMS if i not in part.items],
    }

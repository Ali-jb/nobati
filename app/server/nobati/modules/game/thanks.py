"""Thanks for a turn or for a line of the recap (GAME-7, GAME-8)."""

from datetime import date

from ...core import Data, House, Moment, Refused
from ..house import api as house_api
from ..week import api as week
from ..week.model import Turn
from .model import GamePart, Thanks
from .recap import last_week, recap


def _on_turn(turn: Turn) -> str:
    return f"turn:{turn.id}:{turn.done_by}"  # after undoDone, someone else can do the same turn


def _on_line(of: date, member: str) -> str:
    return f"recap:{of.isoformat()}:{member}"


def thanked(house: House, me: str, on: str) -> bool:
    return any(t.by == me and t.on == on for t in house[GamePart].thanks)


def _thankable(house: House, now: Moment) -> list[Turn]:
    """Done, still shown, and by someone who is still here."""
    here = {m.id for m in house_api.members(house)}
    return [t for t in week.seen(house, now) if t.state == "done" and t.done_by in here]


def _is_active(house: House, me: str) -> bool:
    return any(m.id == me for m in house_api.active(house))


def turns_to_thank(house: House, me: str, now: Moment) -> set[str]:
    """The turns for which sendThanks would do something now."""
    if not _is_active(house, me):
        return set()
    given = {t.on for t in house[GamePart].thanks if t.by == me}
    return {t.id for t in _thankable(house, now) if t.done_by != me and _on_turn(t) not in given}


def can_thank_line(house: House, me: str, member: str, now: Moment) -> bool:
    if member == me or not _is_active(house, me):
        return False
    return not thanked(house, me, _on_line(last_week(now), member))


def _give(house: House, me: str, to: str, on: str, key: str, values: Data, now: Moment) -> None:
    if thanked(house, me, on):  # a second time changes nothing (BASE-6)
        return
    house[GamePart].thanks.append(Thanks(by=me, on=on, week=now.week))
    values = {"name": house_api.name_of(house, me)} | values
    now.send(house, "news", to=[to], key=key, values=values)


def send(house: House, me: str, data: Data, now: Moment) -> None:
    turn_id, member = data.get("turn"), data.get("recap_member")
    if (turn_id is None) == (member is None):
        raise Refused("bad_input")
    if turn_id is not None:
        turn = next((t for t in week.turns(house, now) if t.id == turn_id), None)
        if turn is None or turn.is_hidden_from(me, now.today):
            raise Refused("not_found")
        if turn.state == "done" and turn.done_by == me:
            raise Refused("bad_input")
        if not any(t.id == turn.id for t in _thankable(house, now)):
            raise Refused("not_possible")
        _give(house, me, turn.done_by or "", _on_turn(turn), "thanks_turn", {"chore": turn.name}, now)
        return
    member = str(member)
    if member == me:
        raise Refused("bad_input")
    if not any(m.id == member for m in house_api.members(house)):
        raise Refused("not_found")
    shown = recap(house, now)
    if shown is None or not any(line["member"] == member for line in shown["lines"]):
        raise Refused("not_possible")
    _give(house, me, member, _on_line(last_week(now), member), "thanks_week", {}, now)

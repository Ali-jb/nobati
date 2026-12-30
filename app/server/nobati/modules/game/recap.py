"""The recap of the week before (GAME-9 to 12)."""

from datetime import date, timedelta

from ...core import Data, House, Moment
from ...core.time import house_day
from ..chores import api as chores
from ..house import api as house_api
from ..week import api as week
from ..week.model import Turn
from .model import GamePart

WEEK = timedelta(days=7)


def last_week(now: Moment) -> date:
    return now.week - WEEK


def _done(house: House, now: Moment, of: date) -> list[Turn]:
    """The turns made for that week and done before it ended, by day and then in chore order."""
    places = {chore.id: place for place, chore in enumerate(chores.chores(house))}
    done = [
        t
        for t in week.turns(house, now)
        if t.week == of and t.state == "done" and t.done_at and house_day(t.done_at) < of + WEEK
    ]
    return sorted(done, key=lambda t: (t.made_for, places.get(t.chore, len(places))))


def _line(house: House, member: str, turns: list[Turn]) -> tuple[str, dict[str, str]] | None:
    """The first line that is true for this member (GAME-10). `turns` are those they did."""
    places = {chore.id: place for place, chore in enumerate(chores.chores(house))}

    def first(*types: str) -> Turn | None:
        found = [t for t in turns if t.type in types]
        return min(
            found,
            key=lambda t: (types.index(t.type), places.get(t.chore, len(places))),
            default=None,
        )

    if turn := next((t for t in turns if t.helped and t.helped != member), None):
        return "rescue", {"name": house_api.name_of(house, turn.helped or "")}
    if turn := next((t for t in turns if t.type == "own" and t.for_everyone), None):
        return "for_everyone", {"chore": turn.name}
    # "turn" chores are named before "split" ones
    if turn := first("turn", "split"):
        return "did_chore", {"chore": turn.name}
    if turn := first("daily"):
        return "did_daily", {"chore": turn.name}
    return None


def recap(house: House, now: Moment) -> Data | None:
    part = house[GamePart]
    of = last_week(now)
    if part.since is None or of < part.since:
        return None
    done = _done(house, now, of)
    then = part.people.get(of, [])
    lines: list[Data] = []
    for member in house_api.active(house):
        if member.id not in then:
            continue
        line = _line(house, member.id, [t for t in done if t.done_by == member.id])
        if line is None:  # then nobody gets a line (GAME-11)
            lines = []
            break
        lines.append({"member": member.id, "key": line[0], "values": line[1]})
    return {"week_start": of.isoformat(), "done": len(done), "lines": lines}

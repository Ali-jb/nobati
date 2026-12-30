"""The week module. Other modules may only use this file."""

from datetime import datetime, time
from typing import Any

from ...core import House, Moment
from ...core.time import house_day, written
from ..chores import api as chores
from ..split import api as split
from . import acts, making
from .model import Turn, WeekPart

PARTS = [WeekPart]
REMINDS_FROM = time(20)

commands = acts.commands
day_started = making.day_started
week_started = making.week_started
events = {
    "split_accepted": making.split_accepted,
    "agreement_ended": making.agreement_ended,
    "draft_wanted": making.make_draft,
    "member_left": making.member_left,
    "chore_changed": making.chore_changed,
}


def turns(house: House, now: Moment) -> list[Turn]:
    """Every turn of the last five weeks that has not disappeared."""
    return acts.remembered(house, now)


def seen(house: House, now: Moment) -> list[Turn]:
    """The turns of this week, and earlier ones that still matter, by day and chore order (WEEK-3)."""
    order = {c.id: i for i, c in enumerate(chores.chores(house))}
    found = [
        t
        for t in turns(house, now)
        if t.week == now.week
        or t.date >= now.week
        or t.state == "open"
        or (t.done_at is not None and house_day(t.done_at) == now.today)
    ]
    return sorted(found, key=lambda t: (t.date, order.get(t.chore, len(order)), t.made_for))


def view(house: House, me: str, now: Moment) -> dict[str, Any]:
    active = making.active_ids(house)
    shown = [t for t in seen(house, now) if not t.is_hidden_from(me, now.today)]
    return {
        "turns": [_shown(t, me, now, me in active) for t in shown],
        "reminder": _reminder(shown, me, now),
        "cards": acts.cards(house),
        "balance": split.balance(house, me, active, now.week),
    }


def _shown(turn: Turn, me: str, now: Moment, is_active: bool) -> dict[str, Any]:
    """An unfinished turn that is open or offered never says whose it is, except to its owner (BASE-10)."""
    mine = turn.owner == me
    state = turn.state
    if state == "waiting":
        state = "planned" if turn.date > now.today else "today"
    return {
        "id": turn.id,
        "chore_id": turn.chore,
        "name": turn.name,
        "icon": turn.icon,
        "date": turn.date.isoformat(),
        "owner": turn.owner if mine or state not in ("open", "offered") else None,
        "mine": mine,
        "state": state,
        "done_by": turn.done_by,
        "done_at": written(turn.done_at) if turn.done_at else None,
        "for_everyone": turn.for_everyone,
        "card": turn.card if mine and state == "open" else None,
        "can": acts.can(turn, me, now) if is_active else [],
    }


def _reminder(shown: list[Turn], me: str, now: Moment) -> list[str]:
    """My turns that are still for today, from 20:00, but not those I took over today (WEEK-15)."""
    if now.at < datetime.combine(now.today, REMINDS_FROM):
        return []
    return [
        t.id
        for t in shown
        if t.owner == me and t.state == "waiting" and t.date == now.today and t.taken != now.today
    ]

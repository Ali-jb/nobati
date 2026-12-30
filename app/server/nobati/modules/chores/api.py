"""The chores module. Other modules may only use this file."""

from datetime import timedelta
from typing import Any

from ...core import Data, House, Moment, Refused
from ...core.copy import copy
from ...core.time import DAYS
from ..house import api as house_
from ..plan import api as plan
from .model import Change, Chore, ChoresPart

__all__ = [
    "Chore",
    "chore",
    "chores",
    "chores_ahead",
    "clear_changes",
    "is_finished",
    "is_shared",
    "rating",
    "set_rating",
]

PARTS = [ChoresPart]

MOST, MOST_SHARED, MOST_FREE = 20, 10, 6  # CHORE-1, PLAN-2
DAYS_ALLOWED = {"turn": range(1, 2), "split": range(1, 4)}
UNRATED = 3  # CHORE-16

# CHORE-4: icon, type, days, for roommates, for a couple. The names are in copy.fa.yaml.
READY = (
    ("dishes", "daily", DAYS, True, True),
    ("cooking", "daily", DAYS, False, True),
    ("toilet", "turn", ("thu",), True, True),
    ("vacuuming", "split", ("fri",), True, True),
    ("trash", "split", ("sat", "mon", "wed"), True, True),
    ("groceries", "split", ("tue",), True, True),
    ("kitchen", "split", ("wed",), True, True),
    ("dusting", "split", ("fri",), True, False),
    ("ironing", "own", (), True, True),
    ("laundry", "own", (), False, True),
)


def chores(house: House) -> list[Chore]:
    """As they are now, in chore order."""
    return list(house[ChoresPart].chores)


def chore(house: House, id: str) -> Chore | None:
    return next((c for c in house[ChoresPart].chores if c.id == id), None)


def chores_ahead(house: House) -> list[Chore]:
    """As they will be next week, with accepted changes."""
    ahead = {c.id: c for c in house[ChoresPart].chores}
    for change in house[ChoresPart].changes:
        if change.state != "accepted" or change.chore is None:
            continue
        if change.kind == "remove":
            ahead.pop(change.chore.id, None)
        else:
            ahead[change.chore.id] = change.chore
    return list(ahead.values())


def is_shared(chore: Chore) -> bool:
    return chore.type in ("turn", "split")


def is_finished(house: House) -> bool:
    return house[ChoresPart].finished


def rating(house: House, member: str, chore: str) -> int | None:
    part = house[ChoresPart]
    if (value := part.ratings.get(member, {}).get(chore)) is not None:
        return value
    for change in part.changes:  # given with a yes, for a chore that starts being shared next week
        if change.state != "accepted" or not change.chore or change.chore.id != chore:
            continue
        if change.kind != "remove" and _starts_sharing(house, change):
            return change.ratings.get(member, UNRATED)
    return None


def set_rating(house: House, member: str, chore: str, value: int, now: Moment) -> None:
    house[ChoresPart].ratings.setdefault(member, {})[chore] = value
    now.send(house, "rated", member=member, chore=chore)


def clear_changes(house: House) -> None:
    house[ChoresPart].changes = []
    house[ChoresPart].ended = {}


def view(house: House, me: str, now: Moment) -> dict[str, Any]:
    part = house[ChoresPart]
    mine = part.ratings.get(me, {})
    next_week = (now.week + timedelta(weeks=1)).isoformat()
    am_active = any(m.id == me for m in house_.active(house))
    return {
        "chores": [_seen(c) | {"my_rating": mine.get(c.id)} for c in part.chores],
        "changes": [
            {
                "id": c.id,
                "state": c.state,
                "kind": c.kind,
                "chore": _seen(c.chore) if c.chore else None,
                "chore_id": c.chore.id if c.chore else None,
                "member": c.member,
                "by": c.by if any(m.id == c.by for m in house_.members(house)) else None,
                "accepted": list(c.accepted),
                "needs_me": am_active and c.state == "open" and me not in c.accepted and me != c.member,
                "starts": None if c.kind == "remove_member" else next_week,
            }
            for c in part.changes
        ],
    }


def _seen(c: Chore) -> dict[str, Any]:
    return {"id": c.id, "name": c.name, "icon": c.icon, "type": c.type, "days": list(c.days)}


# Rules about the list


def _scheduled(c: Chore) -> bool:
    return c.type != "own"


def _proposed(part: ChoresPart) -> list[Chore]:
    """Suggested but not yet started (CHORE-1)."""
    return [c.chore for c in part.changes if c.chore and c.kind != "remove"]


def _check_name(part: ChoresPart, name: str, own_id: str | None = None) -> None:
    if any(c.name == name and c.id != own_id for c in [*part.chores, *_proposed(part)]):
        raise Refused("name_taken")


def _shared_count(part: ChoresPart) -> int:
    return len({c.id for c in [*part.chores, *_proposed(part)] if is_shared(c)})


def _all_count(part: ChoresPart) -> int:
    return len({c.id for c in [*part.chores, *_proposed(part)]})


def _check_days(kind: str, days: list[str] | None) -> None:
    """CHORE-1."""
    if days is None:
        return
    if len(set(days)) != len(days):
        raise Refused("bad_input")
    allowed = DAYS_ALLOWED.get(kind)
    if (allowed is None and days) or (allowed is not None and len(days) not in allowed):
        raise Refused("bad_input")


def _days(part: ChoresPart, kind: str, given: list[str] | None, old: Chore | None) -> list[str]:
    if kind == "daily":
        return list(DAYS)
    if kind == "own":
        return []
    if given is not None:
        return sorted(given, key=DAYS.index)
    if old and is_shared(old) and len(old.days) in DAYS_ALLOWED[kind]:
        return list(old.days)
    others = [c for c in part.chores if is_shared(c) and (old is None or c.id != old.id)]
    return [min(DAYS, key=lambda day: sum(day in c.days for c in others))]  # CHORE-6


def _check_last(house: House, old: Chore, new: Chore | None) -> None:
    """CHORE-5: a finished list in setup keeps something that has turns."""
    part = house[ChoresPart]
    if house_.is_living(house) or not part.finished or not _scheduled(old) or (new and _scheduled(new)):
        return
    if not any(_scheduled(c) for c in part.chores if c.id != old.id):
        raise Refused("need_chore")


def _existing(house: House, id: str) -> Chore:
    part = house[ChoresPart]
    if found := chore(house, id):
        return found
    if any(c.kind == "add" and c.chore and c.chore.id == id for c in part.changes):
        raise Refused("busy")  # CHORE-10
    raise Refused("not_found")


def _check_free(part: ChoresPart, id: str) -> None:
    if any(c.chore and c.chore.id == id for c in part.changes):
        raise Refused("busy")  # CHORE-10


def _starts_sharing(house: House, change: Change) -> bool:
    if change.chore is None or not is_shared(change.chore):
        return False
    old = chore(house, change.chore.id)
    return old is None or not is_shared(old)


def _rate_in(house: House, change: Change, member: str, value: int | None, now: Moment) -> None:
    """The rating that comes with a suggestion or a yes (CHORE-16)."""
    if value is None or change.kind == "remove" or not change.chore or not is_shared(change.chore):
        return
    if _starts_sharing(house, change):
        change.ratings[member] = value
    else:
        set_rating(house, member, change.chore.id, value, now)


# Changes


def _suggest(house: House, change: Change, value: int | None, now: Moment) -> None:
    change.accepted = [change.by]
    house[ChoresPart].changes.append(change)
    _rate_in(house, change, change.by, value, now)
    _settle(house, change, now)


def _settle(house: House, change: Change, now: Moment) -> None:
    """Accepts the change once every active member has said yes."""
    part = house[ChoresPart]
    needed = {m.id for m in house_.active(house)} - {change.member}
    if change not in part.changes or change.state != "open" or not needed or needed - set(change.accepted):
        return
    if change.member is not None:
        part.changes.remove(change)
        part.ended[change.id] = dict.fromkeys(change.accepted, True)
        house_.remove(house, change.member, now)
        return
    assert change.chore
    change.state = "accepted"
    old = chore(house, change.chore.id)
    name = change.chore.name if change.kind == "add" or old is None else old.name
    everyone = [m.id for m in house_.members(house)]
    now.send(house, "news", to=everyone, key=f"{change.kind}_accepted", values={"chore": name})
    now.send(house, "change_accepted", change=change.id)


def _find(house: House, id: str) -> Change | None:
    return next((c for c in house[ChoresPart].changes if c.id == id), None)


def week_started(house: House, now: Moment) -> None:
    """Applies the accepted changes (CHORE-13)."""
    part = house[ChoresPart]
    for change in [c for c in part.changes if c.state == "accepted" and c.chore]:
        new = change.chore
        assert new
        old = chore(house, new.id)
        shares = change.kind != "remove" and _starts_sharing(house, change)
        part.changes.remove(change)
        if change.kind == "remove":
            _delete(part, new.id)
            now.send(house, "chore_changed", before=old, after=None)
            continue
        if old is None:
            part.chores.append(new)
        else:
            part.chores[part.chores.index(old)] = new
        if shares:
            for member in {m.id for m in house_.active(house)} | set(change.ratings):
                part.ratings.setdefault(member, {})[new.id] = change.ratings.get(member, UNRATED)
        now.send(house, "chore_changed", before=old, after=new)


def _member_left(house: House, now: Moment, *, member: str, was: str) -> None:
    part = house[ChoresPart]
    part.ratings.pop(member, None)
    part.changes = [c for c in part.changes if c.member != member and (c.by != member or c.state != "open")]
    active = {m.id for m in house_.active(house)}
    part.changes = [c for c in part.changes if c.member is None or active - {c.by, c.member}]  # HOUSE-20
    for change in part.changes:
        change.ratings.pop(member, None)
        if member in change.accepted:
            change.accepted.remove(member)
    for change in list(part.changes):
        _settle(house, change, now)  # CHORE-17


def _delete(part: ChoresPart, id: str) -> None:
    part.chores = [c for c in part.chores if c.id != id]
    for ratings in part.ratings.values():
        ratings.pop(id, None)


# Commands


def _start_chores(house: House, me: str, data: Data, now: Moment) -> None:
    part = house[ChoresPart]
    if house_.is_living(house) or part.finished:
        raise Refused("not_possible")
    old = chores(house)
    for c in old:
        _delete(part, c.id)
    together = data["eat_together"]
    for icon, kind, days, roommates, couple in READY:
        wanted = roommates if data["template"] == "roommates" else couple
        if not wanted or (icon == "cooking" and not together):
            continue
        if icon == "dishes" and not together:
            kind, days = "own", ()
        name = copy(f"ready.chores.{icon}")
        part.chores.append(Chore(id=now.new_id(), name=name, icon=icon, type=kind, days=list(days)))
    new = chores(house)
    for c in old:
        now.send(house, "chore_changed", before=c, after=None)
    for c in new:
        now.send(house, "chore_changed", before=None, after=c)


def _finish_chores(house: House, me: str, data: Data, now: Moment) -> None:
    part = house[ChoresPart]
    if not part.finished and not any(_scheduled(c) for c in part.chores):
        raise Refused("need_chore")
    part.finished = True


def _add_chore(house: House, me: str, data: Data, now: Moment) -> None:
    part = house[ChoresPart]
    kind = data.get("type", "split")
    _check_days(kind, data.get("days"))
    _check_name(part, data["name"])
    if _all_count(part) >= MOST or (kind in DAYS_ALLOWED and _shared_count(part) >= MOST_SHARED):
        raise Refused("limit")
    if _all_count(part) >= MOST_FREE and not plan.has_everything(house, now):
        raise Refused("needs_plus")  # PLAN-2
    new = Chore(
        id=now.new_id(),
        name=data["name"],
        icon=data.get("icon", "other"),
        type=kind,
        days=_days(part, kind, data.get("days"), None),
    )
    value = data.get("rating")
    if house_.is_living(house):
        _suggest(house, Change(id=now.new_id(), kind="add", by=me, chore=new), value, now)
        return
    part.chores.append(new)
    now.send(house, "chore_changed", before=None, after=new)
    if value is not None and is_shared(new):
        set_rating(house, me, new.id, value, now)


def _edit_chore(house: House, me: str, data: Data, now: Moment) -> None:
    part = house[ChoresPart]
    old = _existing(house, data["chore"])
    kind = data.get("type", old.type)
    _check_days(kind, data.get("days"))
    _check_free(part, old.id)
    new = old.model_copy(
        update={
            "name": data.get("name", old.name),
            "icon": data.get("icon", old.icon),
            "type": kind,
            "days": _days(part, kind, data.get("days"), old),
        }
    )
    _check_last(house, old, new)
    _check_name(part, new.name, old.id)
    if is_shared(new) and not is_shared(old) and _shared_count(part) >= MOST_SHARED:
        raise Refused("limit")
    value = data.get("rating")
    changes_deal = new.type != old.type or len(new.days) != len(old.days)
    if house_.is_living(house) and changes_deal:  # CHORE-8, CHORE-9
        _suggest(house, Change(id=now.new_id(), kind="edit", by=me, chore=new), value, now)
        return
    if new != old:
        part.chores[part.chores.index(old)] = new
        now.send(house, "chore_changed", before=old, after=new)
    if value is not None and is_shared(new):
        set_rating(house, me, new.id, value, now)


def _remove_chore(house: House, me: str, data: Data, now: Moment) -> None:
    part = house[ChoresPart]
    old = _existing(house, data["chore"])
    _check_free(part, old.id)
    _check_last(house, old, None)
    if house_.is_living(house):
        _suggest(house, Change(id=now.new_id(), kind="remove", by=me, chore=old), None, now)
        return
    _delete(part, old.id)
    now.send(house, "chore_changed", before=old, after=None)


def _answer_change(house: House, me: str, data: Data, now: Moment) -> None:
    part = house[ChoresPart]
    change = _find(house, data["change"])
    yes = data["accept"]
    if change is None:
        if part.ended.get(data["change"], {}).get(me) == yes:
            return
        raise Refused("not_found")
    if change.member == me:
        raise Refused("not_yours")
    if change.state == "accepted":
        if yes:
            return
        raise Refused("not_possible")
    if yes:
        if me not in change.accepted:
            change.accepted.append(me)
        _rate_in(house, change, me, data.get("rating"), now)
        _settle(house, change, now)
        return
    part.changes.remove(change)  # CHORE-14
    part.ended[change.id] = {me: False}
    if change.member is not None:
        told = [m.id for m in house_.members(house) if m.id != change.member]
        values = {"name": house_.name_of(house, change.member)}
        now.send(house, "news", to=told, key="removal_declined", values=values)
    else:
        assert change.chore
        old = chore(house, change.chore.id)
        told = [m.id for m in house_.members(house)]
        values = {"chore": old.name if old else change.chore.name}
        now.send(house, "news", to=told, key="change_declined", values=values)


def _withdraw_change(house: House, me: str, data: Data, now: Moment) -> None:
    change = _find(house, data["change"])
    if change is None:
        raise Refused("not_found")
    if change.by != me:
        raise Refused("not_yours")
    if change.state != "open":
        raise Refused("not_possible")
    house[ChoresPart].changes.remove(change)


def _propose_removal(house: House, me: str, data: Data, now: Moment) -> None:
    target = data["member"]
    if target == me:
        raise Refused("bad_input")
    if not any(m.id == target for m in house_.members(house)):
        raise Refused("not_found")
    if any(c.kind == "remove_member" for c in house[ChoresPart].changes):
        raise Refused("busy")
    if not any(m.id not in (me, target) for m in house_.active(house)):
        raise Refused("not_possible")  # HOUSE-20
    _suggest(house, Change(id=now.new_id(), kind="remove_member", by=me, member=target), None, now)


commands = {
    "proposeRemoval": _propose_removal,
    "startChores": _start_chores,
    "finishChores": _finish_chores,
    "addChore": _add_chore,
    "editChore": _edit_chore,
    "removeChore": _remove_chore,
    "answerChange": _answer_change,
    "withdrawChange": _withdraw_change,
}

events = {"member_left": _member_left}

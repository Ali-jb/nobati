"""The setup module. Other modules may only use this file."""

from datetime import timedelta
from typing import Any

from ...core import Data, House, Moment, Refused
from ..chores import api as chores
from ..house import api as house_
from ..split import api as split
from .model import Draft, SetupPart

PARTS = [SetupPart]


def take_agreed(house: House) -> dict[str, str] | None:
    """The owners of a move-in draft that begins this week. Once."""
    part = house[SetupPart]
    agreed, part.agreed = part.agreed, None
    return agreed


def wants_draft(house: House) -> bool:
    newcomer = house_.arriving(house)
    return (
        house_.is_living(house)
        and newcomer is not None
        and house[SetupPart].draft is None
        and _has_rated(house, newcomer.id)
    )


def place_draft(house: House, owners: dict[str, str], now: Moment) -> None:
    part = house[SetupPart]
    part.draft = Draft(owners=dict(owners), changed=part.had_draft)
    part.said_yes = []


def _shared(house: House) -> list[chores.Chore]:
    return [c for c in chores.chores(house) if chores.is_shared(c)]


def _has_rated(house: House, member: str) -> bool:
    return all(chores.rating(house, member, c.id) is not None for c in _shared(house))


def _drop_draft(part: SetupPart) -> None:
    if part.draft:
        part.draft, part.had_draft = None, True


def _ask_for_draft(house: House, now: Moment) -> None:
    if wants_draft(house):
        now.send(house, "draft_wanted")


def _refresh(house: House, now: Moment) -> None:
    """Keeps the total and the draft of a house in setup as SETUP-3 and SETUP-7 say."""
    if house_.is_living(house):
        return
    part = house[SetupPart]
    people = [m.id for m in house_.members(house)]
    here = house_.everyone_is_here(house)
    if part.total is None and here and people and all(p in part.guesses for p in people):
        part.total = sum(part.guesses[p] for p in people)
        part.total_people = len(people)
    shared = _shared(house)
    ready = here and part.total is not None and all(_has_rated(house, p) for p in people)
    if not ready or (part.draft and set(part.draft.owners) != {c.id for c in shared}):
        _drop_draft(part)  # CHORE-7
    if ready and part.draft is None:
        numbers = split.owners(
            [c.type for c in shared],
            [[chores.rating(house, p, c.id) for c in shared] for p in people],
            [[] for _ in shared],
            [0 for _ in people],
        )
        place_draft(house, {c.id: people[n] for c, n in zip(shared, numbers, strict=True)}, now)


def _everyone_accepted(house: House) -> bool:
    draft = house[SetupPart].draft
    return draft is not None and {m.id for m in house_.members(house)} <= set(draft.accepted)


def _step(house: House, me: str) -> str:
    """SETUP-1."""
    part = house[SetupPart]
    people = house_.members(house)
    unrated = not _has_rated(house, me)
    mine = next(m for m in people if m.id == me)
    if mine.status == "arriving":
        if unrated:
            return "rate"
        return "agree" if part.draft and me not in part.draft.accepted else "wait"
    if house_.is_living(house):
        return "home"
    if not chores.is_finished(house):
        return "chores"
    if me == people[0].id and not house_.everyone_is_here(house):
        return "invite"
    if part.total is None and me not in part.guesses:
        return "guess"
    if part.total is not None and me not in part.seen_total:
        return "total"
    if unrated:
        return "rate"
    return "agree" if part.draft else "wait"


def view(house: House, me: str, now: Moment) -> dict[str, Any]:
    part = house[SetupPart]
    living = house_.is_living(house)
    setup = None
    if not living or house_.arriving(house):
        finished = [
            m.id
            for m in house_.members(house)
            if (part.total is not None or m.id in part.guesses) and _has_rated(house, m.id)
        ]
        setup = {
            "my_guess": part.guesses.get(me),
            "total": part.total,
            "total_people": part.total_people,
            "finished": finished,
        }
    draft = None
    if part.draft:
        starts = now.week + timedelta(weeks=1) if living else now.today
        draft = {
            "owners": dict(part.draft.owners),
            "accepted": list(part.draft.accepted),
            "starts": starts.isoformat(),
            "changed": part.draft.changed and me not in part.draft.accepted,
        }
    return {"step": _step(house, me), "setup": setup, "draft": draft}


def week_started(house: House, now: Moment) -> None:
    """Moves the arriving member in (HOUSE-14, HOUSE-15), or ends the agreement (HOUSE-22)."""
    part = house[SetupPart]
    part.agreed = None
    if not house_.is_living(house):
        return
    if newcomer := house_.arriving(house):
        if part.draft and _everyone_accepted(house):
            part.agreed, part.said_yes = part.draft.owners, part.draft.accepted
            part.draft, part.had_draft = None, False
            house_.activate(house, newcomer.id, now)
        else:
            _drop_draft(part)  # week makes a new one after making the turns
    if len(house_.active(house)) > 1:
        return
    house_.back_to_setup(house, now)
    part.guesses, part.total, part.total_people, part.seen_total = {}, None, None, []
    part.draft, part.had_draft, part.said_yes, part.agreed = None, False, [], None
    chores.clear_changes(house)
    split.forget(house)
    now.send(house, "agreement_ended")


# Commands


def _guess(house: House, me: str, data: Data, now: Moment) -> None:
    percent = data["percent"]
    if not 0 <= percent <= 100 or percent % 5:
        raise Refused("bad_input")
    part = house[SetupPart]
    if house_.is_living(house) or part.total is not None:
        raise Refused("not_possible")
    part.guesses[me] = percent
    _refresh(house, now)


def _seen_total(house: House, me: str, data: Data, now: Moment) -> None:
    part = house[SetupPart]
    if part.total is None:
        raise Refused("not_possible")
    if me not in part.seen_total:
        part.seen_total.append(me)


def _rate(house: House, me: str, data: Data, now: Moment) -> None:
    chore = chores.chore(house, data["chore"])
    if chore is None:
        raise Refused("not_found")
    if not chores.is_shared(chore):
        raise Refused("bad_input")  # SETUP-6
    chores.set_rating(house, me, chore.id, data["value"], now)


def _swap_draft(house: House, me: str, data: Data, now: Moment) -> None:
    part = house[SetupPart]
    known = {c.id: c for c in [*chores.chores(house), *chores.chores_ahead(house)]}
    a, b = data["a"], data["b"]
    if a not in known or b not in known:
        raise Refused("not_found")
    if not (chores.is_shared(known[a]) and chores.is_shared(known[b])):
        raise Refused("bad_input")
    if part.draft is None:
        raise Refused("not_possible")
    owners = part.draft.owners
    if a not in owners or b not in owners or owners[a] == owners[b]:
        raise Refused("bad_input")  # SETUP-11
    owners[a], owners[b] = owners[b], owners[a]
    part.draft.accepted, part.draft.changed = [], True


def _accept_split(house: House, me: str, data: Data, now: Moment) -> None:
    part = house[SetupPart]
    if part.draft is None:
        if house_.is_living(house) and me in part.said_yes:
            return  # BASE-6
        raise Refused("not_possible")
    if me not in part.draft.accepted:
        part.draft.accepted.append(me)
    if not house_.is_living(house) and _everyone_accepted(house):  # SETUP-12
        owners, part.said_yes = part.draft.owners, part.draft.accepted
        part.draft, part.had_draft = None, False
        house_.start_living(house, now)
        now.send(house, "split_accepted", owners=owners)


# Events


def _member_joined(house: House, now: Moment, *, member: str) -> None:
    _refresh(house, now)
    _ask_for_draft(house, now)


def _member_left(house: House, now: Moment, *, member: str, was: str) -> None:
    part = house[SetupPart]
    part.guesses.pop(member, None)
    if member in part.seen_total:
        part.seen_total.remove(member)
    if member in part.said_yes:
        part.said_yes.remove(member)
    _drop_draft(part)  # HOUSE-14, HOUSE-21
    if was == "arriving":
        part.had_draft = False
    if house_.is_living(house):
        _ask_for_draft(house, now)
        return
    if len(house_.members(house)) <= 1:
        part.guesses, part.total, part.total_people, part.seen_total = {}, None, None, []
    _refresh(house, now)


def _everyone_here(house: House, now: Moment) -> None:
    _refresh(house, now)


def _rated(house: House, now: Moment, *, member: str, chore: str) -> None:
    _refresh(house, now)  # an open draft stays as it is (SETUP-9)
    _ask_for_draft(house, now)


def _chore_changed(
    house: House, now: Moment, *, before: chores.Chore | None, after: chores.Chore | None
) -> None:
    _refresh(house, now)  # in a living house, changes come only as accepted ones


def _change_accepted(house: House, now: Moment, *, change: str) -> None:
    if house_.is_living(house):
        _drop_draft(house[SetupPart])  # HOUSE-14
        _ask_for_draft(house, now)


commands = {
    "guess": _guess,
    "seenTotal": _seen_total,
    "rate": _rate,
    "swapDraft": _swap_draft,
    "acceptSplit": _accept_split,
}

events = {
    "member_joined": _member_joined,
    "member_left": _member_left,
    "everyone_here": _everyone_here,
    "rated": _rated,
    "chore_changed": _chore_changed,
    "change_accepted": _change_accepted,
}

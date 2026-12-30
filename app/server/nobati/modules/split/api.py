"""The split module. Other modules may only use this file."""

from collections.abc import Iterable, Sequence
from datetime import date, timedelta
from typing import Any

from ...core import House, Moment
from .calc import choose, points, rounded
from .model import Done, Round, SplitPart, Step, Week

KEPT = 6  # weeks: three for the running total, and room for work that is done late

PARTS = [SplitPart]


def owners(
    types: Sequence[str],
    ratings: Sequence[Sequence[int | None]],
    cannot: Sequence[Sequence[int]],
    totals: Sequence[int],
) -> list[int]:
    """SPLIT-2 and SPLIT-6. People are numbered from 0; `types` only says how many chores there are."""
    return choose([points(r) for r in ratings], cannot[: len(types)], list(totals))


def plan_week(
    house: House,
    week: date,
    chores: Sequence[tuple[str, str]],
    people: Sequence[str],
    ratings: dict[str, dict[str, int]],
    given: dict[str, str] | None = None,
) -> dict[str, str]:
    part = house[SplitPart]
    # A new week is a new house day, so nothing marked earlier can be undone any more (WEEK-7).
    for turns_round in part.rounds.values():
        inside = turns_round.members()
        turns_round.closed = [] if inside >= set(people) else sorted(inside)
        turns_round.steps = []
    table = _points(chores, people, ratings)
    chosen = given if given is not None else _split(part, week, chores, people, table)
    record = part.weeks.setdefault(week, Week())
    part.active, record.people = list(people), list(people)
    record.chores = [chore for chore, _ in chores]
    record.owners = {chore: chosen[chore] for chore, _ in chores}
    record.points = table
    part.weeks = {w: part.weeks[w] for w in sorted(part.weeks)[-KEPT:]}
    return dict(record.owners)


def turns_made(house: House, week: date, counts: dict[str, int]) -> None:
    if record := house[SplitPart].weeks.get(week):
        record.turns = record.turns | counts


def draft(
    house: House,
    week: date,
    chores: Sequence[tuple[str, str]],
    people: Sequence[str],
    ratings: dict[str, dict[str, int]],
    remaining: Iterable[tuple[str, str, str]],
) -> dict[str, str]:
    part = house[SplitPart].model_copy(deep=True)  # nothing is remembered
    current = week - timedelta(weeks=1)
    if record := part.weeks.get(current):
        for number, (chore, kind, person) in enumerate(remaining):
            turn = f"remaining {number}"
            record.done[turn] = Done(person=person, chore=chore, type=kind)
            if kind == "turn":
                _enter(part, chore, turn, person)
    return _split(part, week, chores, people, _points(chores, people, ratings))


def balance(house: House, me: str, people: Sequence[str], week: date) -> dict[str, Any]:
    """SPLIT-12."""
    part = house[SplitPart]
    records = [part.weeks[w] for w in _last_three(week) if w in part.weeks]
    finished = len(records)
    totals = {person: _total(part, person, people, week) for person in people}
    equal = rounded(sum(totals.values()), len(totals)) if totals else 0
    mine = None
    # With fewer than three, my own number would give away someone else's.
    is_private = all(sum(person in record.people for person in people) >= 3 for record in records)
    if finished and equal and me in totals and is_private:
        mine = rounded(totals[me] * 100, equal)
    uneven = finished >= 2 and bool(totals) and max(totals.values()) * 10 > min(totals.values()) * 13
    return {"house": "uneven" if uneven else "balanced", "mine": mine}


def forget(house: House) -> None:
    part = house[SplitPart]
    part.weeks, part.rounds = {}, {}


def _points(
    chores: Sequence[tuple[str, str]], people: Sequence[str], ratings: dict[str, dict[str, int]]
) -> dict[str, dict[str, int]]:
    ids = [chore for chore, _ in chores]
    return {p: dict(zip(ids, points([ratings.get(p, {}).get(c) for c in ids]), strict=True)) for p in people}


def _split(
    part: SplitPart,
    week: date,
    chores: Sequence[tuple[str, str]],
    people: Sequence[str],
    table: dict[str, dict[str, int]],
) -> dict[str, str]:
    before = [part.weeks.get(week - timedelta(weeks=n)) for n in (1, 2)]
    cannot: list[list[int]] = []
    for chore, kind in chores:
        out: set[str] = set()
        if kind == "turn":
            inside = part.rounds[chore].members() if chore in part.rounds else set()
            if not inside >= set(people):  # otherwise a new round begins (SPLIT-3)
                out = inside
        else:  # SPLIT-4
            first, second = (w.owners.get(chore) if w else None for w in before)
            if first is not None and first == second:
                out = {first}
        cannot.append([n for n, person in enumerate(people) if person in out])
    chosen = choose(
        [[table[p][c] for c, _ in chores] for p in people],
        cannot,
        [_total(part, p, people, week) for p in people],
    )
    return {chore: people[n] for (chore, _), n in zip(chores, chosen, strict=True)}


def _last_three(week: date) -> list[date]:
    return [week - timedelta(weeks=n) for n in (3, 2, 1)]


def _credit(record: Week, person: str) -> int:
    """SPLIT-7 and SPLIT-8."""
    did: dict[str, int] = {}
    own = 0
    for done in record.done.values():
        if done.person != person:
            continue
        if done.type == "own":
            own += rounded(10000, len(record.chores)) if record.chores else 0
        elif done.type in ("turn", "split"):
            did[done.chore] = did.get(done.chore, 0) + 1
    mine = record.points.get(person, {})
    return own + sum(
        rounded(mine.get(chore, 0) * count, record.turns[chore])
        for chore, count in did.items()
        if record.turns.get(chore)
    )


def _total(part: SplitPart, person: str, people: Sequence[str], week: date) -> int:
    """The running total (SPLIT-5), with the average for weeks before they were active (SPLIT-9)."""
    total = 0
    for earlier in _last_three(week):
        if not (record := part.weeks.get(earlier)):
            continue
        if person in record.people:
            total += _credit(record, person)
        elif others := [_credit(record, p) for p in people if p in record.people]:
            total += rounded(sum(others), len(others))
    return total


def _enter(part: SplitPart, chore: str, turn: str, person: str) -> None:
    step = Step(turn=turn, person=person, people=list(part.active))
    part.rounds.setdefault(chore, Round()).steps.append(step)


def _member_left(house: House, now: Moment, *, member: str, was: str) -> None:
    """The others may now all have had the chore, and then a new round begins (SPLIT-3)."""
    part = house[SplitPart]
    if member not in part.active:
        return
    part.active.remove(member)
    for turns_round in part.rounds.values():
        turns_round.steps.append(Step(turn=None, person=None, people=list(part.active)))


def _turn_done(
    house: House, now: Moment, *, turn: str, chore: str, type: str, person: str, week: date
) -> None:
    part = house[SplitPart]
    if record := part.weeks.get(week):
        record.done[turn] = Done(person=person, chore=chore, type=type)
    if type == "turn":
        _enter(part, chore, turn, person)


def _turn_undone(
    house: House, now: Moment, *, turn: str, chore: str, type: str, person: str, week: date
) -> None:
    part = house[SplitPart]
    if record := part.weeks.get(week):
        record.done.pop(turn, None)
    if turns_round := part.rounds.get(chore):
        turns_round.steps = [step for step in turns_round.steps if step.turn != turn]


events = {"turn_done": _turn_done, "turn_undone": _turn_undone, "member_left": _member_left}

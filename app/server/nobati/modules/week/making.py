"""How turns are made, pass from day to day, and move when people or chores change."""

from datetime import date, timedelta

from ...core import House, Moment
from ...core.time import DAYS, day_index
from ..chores import api as chores
from ..house import api as people_of
from ..setup import api as setup
from ..split import api as split
from .model import Swap, Turn, WeekPart

WEEK = timedelta(days=7)
REMEMBERED = 5 * WEEK


def find(house: House, turn: str | None) -> Turn | None:
    return next((t for t in house[WeekPart].turns if t.id == turn), None)


def active_ids(house: House) -> list[str]:
    return [m.id for m in people_of.active(house)]


def _ratings(house: House, people: list[str], shared: list[tuple[str, str]]) -> dict[str, dict[str, int]]:
    found = {p: {c: chores.rating(house, p, c) for c, _ in shared} for p in people}
    return {p: {c: r for c, r in of.items() if r is not None} for p, of in found.items()}


def _shared(some: list[chores.Chore]) -> list[tuple[str, str]]:
    return [(c.id, c.type) for c in some if chores.is_shared(c)]


# Weeks


def make_turns(house: House, now: Moment, given: dict[str, str] | None) -> None:
    """The split and the turns of this week, from today on (WEEK-1)."""
    part, people = house[WeekPart], active_ids(house)
    here, shared = chores.chores(house), _shared(chores.chores(house))
    owners = split.plan_week(house, now.week, shared, people, _ratings(house, people, shared), given)
    dates = [day for i in range(7) if (day := now.week + timedelta(days=i)) >= now.today]
    counts: dict[str, int] = {}
    part.last = {c.id: part.last[c.id] for c in here if c.type == "daily" and c.id in part.last}
    daily_before = 0
    for chore in here:
        if chore.type == "own":
            continue
        days = [day for day in dates if chore.type == "daily" or DAYS[day_index(day)] in chore.days]
        if chore.type == "daily":
            last = part.last.get(chore.id)
            first = people.index(last) + 1 if last in people else daily_before
            who = [people[(first + i) % len(people)] for i in range(len(days))]
            part.last[chore.id] = who[-1]
            daily_before += 1
        else:
            who = [owners[chore.id]] * len(days)
            counts[chore.id] = len(days)
        # In a first week that begins on a later day, the chore's first days have no turn.
        skipped = 0 if chore.type == "daily" else len(chore.days) - len(days)
        part.turns += [
            _turn(chore, day, skipped + i, owner)
            for i, (day, owner) in enumerate(zip(days, who, strict=True))
        ]
    part.people = people
    split.turns_made(house, now.week, counts)
    for swap in part.swaps:
        if swap.turn is None:
            exchange(house, swap, now, now.today)


def _turn(chore: chores.Chore, day: date, place: int, owner: str) -> Turn:
    return Turn(
        id=f"{chore.id}@{day}",
        chore=chore.id,
        name=chore.name,
        icon=chore.icon,
        type=chore.type,
        made_for=day,
        date=day,
        place=place,
        owner=owner,
    )


def exchange(house: House, swap: Swap, now: Moment, earliest: date) -> None:
    """Gives the helper's next turn to the first owner, if that turn exists already (WEEK-10)."""
    theirs = [
        t
        for t in house[WeekPart].turns
        if t.chore == swap.chore and t.owner == swap.helper and t.state == "waiting" and t.date >= earliest
    ]
    if theirs:
        turn = min(theirs, key=lambda t: t.date)
        turn.owner, swap.turn = swap.first, turn.id
        name = people_of.name_of(house, swap.helper)
        values = {"name": name, "chore": turn.name, "day": turn.date.isoformat()}
        now.send(house, "news", to=[swap.first], key="swap_back", values=values)


def week_started(house: House, now: Moment) -> None:
    if people_of.is_living(house):
        make_turns(house, now, setup.take_agreed(house))
        make_draft(house, now)


def split_accepted(house: House, now: Moment, owners: dict[str, str]) -> None:
    make_turns(house, now, owners)


def make_draft(house: House, now: Moment) -> None:
    """The split of next week with the arriving member (HOUSE-13)."""
    newcomer = people_of.arriving(house)
    if newcomer is None or not setup.wants_draft(house):
        return
    active, shared = active_ids(house), _shared(chores.chores_ahead(house))
    people = [m.id for m in people_of.members(house)]
    remaining = [
        (t.chore, t.type, t.owner)
        for t in house[WeekPart].turns
        if t.week == now.week and t.state != "done" and t.type in ("turn", "split") and t.owner in active
    ]
    ratings = _ratings(house, people, shared)
    owners = split.draft(house, now.week + WEEK, shared, people, ratings, remaining)
    setup.place_draft(house, owners, now)


def agreement_ended(house: House, now: Moment) -> None:
    """Back to setup: only finished work stays (HOUSE-22)."""
    part = house[WeekPart]
    part.turns = [t for t in part.turns if t.state == "done"]
    part.swaps, part.last = [], {}
    split.forget(house)


# Days


def day_started(house: House, now: Moment) -> None:
    """Closes the day before (WEEK-12, WEEK-16, WEEK-17)."""
    part, kept = house[WeekPart], []
    # On the first day of a week, the chores that are about to be removed (CHORE-11) are not ahead any more.
    going_on = {c.id for c in (chores.chores_ahead if now.today == now.week else chores.chores)(house)}
    for turn in part.turns:
        if turn.state in ("waiting", "offered") and turn.date < now.today:
            if turn.owner is None or (turn.state == "offered" and turn.chore not in going_on):
                continue
            if turn.state == "offered":
                turn.date, turn.state, turn.moved = now.today, "waiting", True
                now.send(house, "news", to=[turn.owner], key="turn_moved", values={"chore": turn.name})
            else:
                turn.state, turn.opened = "open", now.today
        if not turn.is_gone(now.at, now.today) and turn.week > now.week - REMEMBERED:
            kept.append(turn)
    part.turns = kept
    part.swaps = [s for s in part.swaps if s.turn is None or _is_ahead(find(house, s.turn), now)]


def _is_ahead(turn: Turn | None, now: Moment) -> bool:
    return turn is not None and turn.state != "done" and turn.date >= now.today


# People and chores


def member_left(house: House, now: Moment, member: str, was: str) -> None:
    if was != "active":
        return
    part = house[WeekPart]
    if member in part.people:  # the order goes on with the person after them (WEEK-2)
        place = part.people.index(member)
        before = part.people[place - 1]
        part.last = {c: before if last == member else last for c, last in part.last.items()}
        part.people.pop(place)
    _forget_swaps(house, lambda s: member in (s.helper, s.first))
    part.turns = [t for t in part.turns if not (t.owner == member and t.state == "open")]
    for turn in part.turns:
        if turn.owner == member and turn.state in ("waiting", "offered"):  # free for anyone (HOUSE-18)
            turn.owner, turn.state, turn.taken, turn.helped = None, "offered", None, None
    part.last_card.pop(member, None)


def _forget_swaps(house: House, which) -> None:
    part = house[WeekPart]
    for swap in [s for s in reversed(part.swaps) if which(s)]:  # the newest goes back first
        part.swaps.remove(swap)
        turn = find(house, swap.turn)
        if turn and turn.owner == swap.first and turn.state in ("waiting", "offered"):
            turn.owner, turn.state = swap.helper, "waiting"


def chore_changed(house: House, now: Moment, before: chores.Chore | None, after: chores.Chore | None) -> None:
    part = house[WeekPart]
    if before and before.type == "daily" and (after is None or after.type != "daily"):
        _forget_swaps(house, lambda s: s.chore == before.id)
    if before is None or after is None:
        return
    for turn in part.turns:
        if turn.chore == after.id:
            turn.name, turn.icon = after.name, after.icon
    if before.type == after.type and len(before.days) == len(after.days):
        new_days = {i: day for i, day in enumerate(after.days) if day != before.days[i]}
        _move_days(house, now, after.id, new_days)


def _move_days(house: House, now: Moment, chore: str, new_days: dict[int, str]) -> None:
    """A turn that is still to come goes to its new day, unless that has passed (CHORE-8)."""
    for turn in house[WeekPart].turns:
        if turn.chore != chore or turn.week != now.week or turn.date < now.today:
            continue
        if turn.place not in new_days or turn.state not in ("waiting", "offered"):
            continue
        goes_to = now.week + timedelta(days=DAYS.index(new_days[turn.place]))
        if goes_to != turn.date and goes_to >= now.today:
            turn.date, turn.state = goes_to, "waiting" if turn.owner else "offered"

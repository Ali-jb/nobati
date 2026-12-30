"""What people do with turns. Each command first asks why it would not work, and `can` asks the same."""

from collections.abc import Callable
from datetime import timedelta

from ...core import Data, House, Moment, Refused
from ...core.copy import copy
from ...core.time import house_day
from ..chores import api as chores
from ..house import api as people_of
from ..plan import api as plan
from .making import WEEK, exchange
from .model import Swap, Turn, WeekPart

REPEATED = "repeated"  # it already took effect, so it succeeds and changes nothing (BASE-6)
FEWEST_CARDS, MOST_CARDS = 3, 12


def cards(house: House) -> list[str]:
    return house[WeekPart].cards or list(copy("ready.cards"))


def remembered(house: House, now: Moment) -> list[Turn]:
    return [t for t in house[WeekPart].turns if not t.is_gone(now.at, now.today)]


# Why a command would not work now


def _mark_done(turn: Turn, me: str, now: Moment) -> str | None:
    if turn.owner != me:
        return "not_yours"
    if turn.state == "done":
        return REPEATED
    return "too_early" if turn.state == "waiting" and turn.date > now.today else None


def _undo_done(turn: Turn, me: str, now: Moment) -> str | None:
    if turn.owner != me:
        return "not_yours"
    if turn.state != "done" or turn.done_at is None or house_day(turn.done_at) != now.today:
        return "not_possible"
    return None


def _cant_today(turn: Turn, me: str, now: Moment) -> str | None:
    if turn.owner != me:
        return "not_yours"
    if turn.state == "offered":
        return REPEATED
    is_today = turn.state == "waiting" and turn.date == now.today
    return None if is_today and not turn.moved and turn.taken is None else "not_possible"


def _take_turn(turn: Turn, me: str, _now: Moment) -> str | None:
    if turn.taken is not None and turn.owner == me:
        return REPEATED
    return None if turn.state == "offered" and turn.owner != me else "not_possible"


def _draw_card(turn: Turn, me: str, _now: Moment) -> str | None:
    if turn.owner != me:
        return "not_yours"
    return None if turn.state == "open" and turn.card is None else "not_possible"


def _finish_card(turn: Turn, me: str, _now: Moment) -> str | None:
    if turn.owner != me:
        return "not_yours"
    return None if turn.state == "open" and turn.card is not None else "not_possible"


# What it does


def _tell(house: House, now: Moment, event: str, turn: Turn) -> None:
    now.send(
        house, event, turn=turn.id, chore=turn.chore, type=turn.type, person=turn.done_by, week=turn.week
    )


def _done(house: House, turn: Turn, me: str, now: Moment) -> None:
    turn.undone, turn.state, turn.done_by, turn.done_at = turn.state, "done", me, now.at
    _tell(house, now, "turn_done", turn)


def _undone(house: House, turn: Turn, _me: str, now: Moment) -> None:
    _tell(house, now, "turn_undone", turn)
    turn.state, turn.done_by, turn.done_at = turn.undone, None, None
    if turn.for_everyone:
        house[WeekPart].turns.remove(turn)


def _offered(_house: House, turn: Turn, _me: str, _now: Moment) -> None:
    turn.state = "offered"


def _taken(house: House, turn: Turn, me: str, now: Moment) -> None:
    first = turn.owner
    turn.owner, turn.state, turn.taken, turn.helped = me, "waiting", now.today, first
    if first is None:  # a free turn of someone who left (HOUSE-18)
        return
    values = {"name": people_of.name_of(house, me), "chore": turn.name}
    now.send(house, "news", to=[first], key="turn_taken", values=values)
    if turn.type == "daily":
        swap = Swap(chore=turn.chore, helper=me, first=first)
        house[WeekPart].swaps.append(swap)
        exchange(house, swap, now, now.today + timedelta(days=1))


def _drawn(house: House, turn: Turn, me: str, now: Moment) -> None:
    part = house[WeekPart]
    turn.card = now.random.choice([c for c in cards(house) if c != part.last_card.get(me)])
    turn.card_at = now.at
    part.last_card[me] = turn.card


def _card_finished(house: House, turn: Turn, _me: str, _now: Moment) -> None:
    house[WeekPart].turns.remove(turn)


type Why = Callable[[Turn, str, Moment], str | None]
type Effect = Callable[[House, Turn, str, Moment], None]

# In the order of api.yaml, which is also the order in `can`.
ON_TURNS: dict[str, tuple[Why, Effect]] = {
    "markDone": (_mark_done, _done),
    "undoDone": (_undo_done, _undone),
    "cantToday": (_cant_today, _offered),
    "takeTurn": (_take_turn, _taken),
    "drawCard": (_draw_card, _drawn),
    "finishCard": (_finish_card, _card_finished),
}


def can(turn: Turn, me: str, now: Moment) -> list[str]:
    return [name for name, (why, _) in ON_TURNS.items() if why(turn, me, now) is None]


def _on_turn(why: Why, effect: Effect) -> Callable[[House, str, Data, Moment], None]:
    def command(house: House, me: str, data: Data, now: Moment) -> None:
        turn = next((t for t in remembered(house, now) if t.id == data["turn"]), None)
        if turn is None or turn.is_hidden_from(me, now.today):
            raise Refused("not_found")
        reason = why(turn, me, now)
        if reason is None:
            effect(house, turn, me, now)
        elif reason != REPEATED:
            raise Refused(reason)

    return command


def do_for_everyone(house: House, me: str, data: Data, now: Moment) -> None:
    chore, part = chores.chore(house, data["chore"]), house[WeekPart]
    if chore is None:
        raise Refused("not_found")
    if chore.type != "own":
        raise Refused("bad_input")
    before = [t for t in part.turns if t.for_everyone and t.chore == chore.id]
    if not people_of.is_living(house) or any(t.week == now.week for t in before):
        raise Refused("not_possible")
    turn = Turn(
        id=f"{chore.id}@{now.today}",
        chore=chore.id,
        name=chore.name,
        icon=chore.icon,
        type="own",
        made_for=now.today,
        date=now.today,
        owner=me,
        for_everyone=True,
    )
    part.turns.append(turn)
    _done(house, turn, me, now)
    again = any(t.week == now.week - WEEK and t.done_by == me for t in before)
    if again and chore.id not in part.asked:  # WEEK-14
        part.asked.append(chore.id)
        now.send(house, "news", to=None, key="own_twice", values={"chore": chore.name})


def set_cards(house: House, _me: str, data: Data, now: Moment) -> None:
    texts = data["cards"]
    if not FEWEST_CARDS <= len(texts) <= MOST_CARDS or len(set(texts)) != len(texts):
        raise Refused("bad_input")
    if not plan.has_everything(house, now):
        raise Refused("needs_plus")
    house[WeekPart].cards = texts


commands = {name: _on_turn(*both) for name, both in ON_TURNS.items()}
commands |= {"doForEveryone": do_for_everyone, "setCards": set_cards}

from datetime import date, datetime, timedelta
from typing import ClassVar, Literal

from ...core import Part, Record
from ...core.time import week_start

CARD_KEPT = timedelta(days=7)
OPEN_KEPT = timedelta(days=3)

type State = Literal["waiting", "offered", "done", "open"]


class Turn(Record):
    """One chore on one day. `waiting` is shown as `planned` or `today` (WEEK-3)."""

    id: str
    chore: str
    name: str  # stays when the chore is removed
    icon: str
    type: str
    made_for: date
    date: date  # the day it is due now
    place: int = 0  # which of the chore's days it is for: 0 is the first (CHORE-8)
    owner: str | None  # None while it is free, after its owner left (HOUSE-18)
    state: State = "waiting"
    moved: bool = False  # it moved to the next day once (WEEK-12)
    taken: date | None = None  # the day someone took it over
    helped: str | None = None  # whose it was before it was taken over
    opened: date | None = None
    card: str | None = None
    card_at: datetime | None = None
    done_by: str | None = None
    done_at: datetime | None = None
    undone: State = "waiting"  # the state it gets back with undoDone
    for_everyone: bool = False

    @property
    def week(self) -> date:
        return week_start(self.made_for)

    def is_gone(self, now: datetime, today: date) -> bool:
        """An open turn disappears after three days, or seven after a card was drawn (WEEK-17, WEEK-19)."""
        if self.state != "open" or self.opened is None:
            return False
        if self.card_at is not None:
            return now >= self.card_at + CARD_KEPT
        return today >= self.opened + OPEN_KEPT

    def is_hidden_from(self, person: str, today: date) -> bool:
        """Only the owner knows that a card keeps an open turn for longer (WEEK-19, BASE-10)."""
        if self.state != "open" or self.opened is None or self.owner == person:
            return False
        return today >= self.opened + OPEN_KEPT


class Swap(Record):
    """Someone took a daily turn, so their own next one goes to the first owner (WEEK-10)."""

    chore: str
    helper: str
    first: str
    turn: str | None = None  # the exchanged turn, once it exists


class WeekPart(Part):
    key: ClassVar[str] = "week"

    turns: list[Turn] = []
    people: list[str] = []  # active members when turns were last made, in joining order
    last: dict[str, str] = {}  # who has the last day of each daily chore in the plain order (WEEK-2)
    swaps: list[Swap] = []
    asked: list[str] = []  # own chores about which everyone was asked once (WEEK-14)
    cards: list[str] = []  # empty while the ready-made ones are used
    last_card: dict[str, str] = {}

from datetime import date
from typing import ClassVar

from ...core import Part, Record


class Done(Record):
    """A done turn, under the week it was made for."""

    person: str
    chore: str
    type: str


class Week(Record):
    people: list[str] = []  # who was active, in joining order
    chores: list[str] = []  # the turn and split chores, in chore order
    owners: dict[str, str] = {}  # chore -> person
    points: dict[str, dict[str, int]] = {}  # person -> chore -> points
    turns: dict[str, int] = {}  # chore -> turns made
    done: dict[str, Done] = {}  # turn id -> what was done


class Step(Record):
    """Someone entering a turn round, or leaving the house (SPLIT-3)."""

    turn: str | None  # None when someone left
    person: str | None
    people: list[str]  # who was active then


class Round(Record):
    closed: list[str] = []  # in the round before this week's split: nothing before it can be undone
    steps: list[Step] = []  # since then, kept one by one so that each can be taken back

    def members(self) -> set[str]:
        inside = set(self.closed)
        for step in self.steps:
            if step.person is not None:
                inside.add(step.person)
            if step.people and inside >= set(step.people):
                inside = set()
        return inside


class SplitPart(Part):
    key: ClassVar[str] = "split"

    active: list[str] = []  # who is active now
    weeks: dict[date, Week] = {}
    rounds: dict[str, Round] = {}  # by chore, for turn chores

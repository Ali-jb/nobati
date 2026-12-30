from typing import ClassVar

from ...core import Part, Record


class Draft(Record):
    owners: dict[str, str]  # chore -> member
    accepted: list[str] = []
    changed: bool = False  # swapped, or made again


class SetupPart(Part):
    key: ClassVar[str] = "setup"

    guesses: dict[str, int] = {}  # by member; never in another member's view
    total: int | None = None  # final once ready (SETUP-4)
    total_people: int | None = None
    seen_total: list[str] = []
    draft: Draft | None = None
    had_draft: bool = False  # so the next one counts as changed
    said_yes: list[str] = []  # to the last draft that was agreed (BASE-6)
    agreed: dict[str, str] | None = None  # a move-in draft that begins this week, until week takes it

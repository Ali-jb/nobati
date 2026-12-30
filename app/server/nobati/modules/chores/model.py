from typing import ClassVar

from ...core import Part, Record


class Chore(Record):
    id: str
    name: str
    icon: str
    type: str  # daily, turn, split or own
    days: list[str] = []  # such as "sat", in week order


class Change(Record):
    """Something that needs a yes from everyone (CHORE-12)."""

    id: str
    kind: str  # add, edit, remove or remove_member
    by: str
    state: str = "open"  # or "accepted"
    chore: Chore | None = None  # as it would become; for a removal as it is
    member: str | None = None  # who would be removed
    accepted: list[str] = []
    ratings: dict[str, int] = {}  # given with a yes to a chore that is not shared yet; never in a view


class ChoresPart(Part):
    key: ClassVar[str] = "chores"

    chores: list[Chore] = []  # in the order they were added
    ratings: dict[str, dict[str, int]] = {}  # member -> chore -> 1 to 5
    finished: bool = False
    changes: list[Change] = []  # oldest first
    ended: dict[str, dict[str, bool]] = {}  # change id -> answers that can be repeated (BASE-6)

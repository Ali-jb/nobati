from datetime import date, datetime
from typing import ClassVar

from ...core import Part, Record


class News(Record):
    id: str
    to: str
    key: str
    values: dict[str, str]
    at: datetime


class Thanks(Record):
    by: str
    on: str  # the turn or the recap line that was thanked
    week: date


class GamePart(Part):
    key: ClassVar[str] = "game"

    news: list[News] = []  # in the order it was made
    items: list[str] = []  # in the order they arrived
    bar: int = 0
    choice: str | None = None  # the next item, if someone chose one
    choice_by: str | None = None
    last_chooser: str | None = None  # who had the choice of the item that arrived last
    order: list[str] = []  # every member seen when an item arrived, in joining order
    thanks: list[Thanks] = []
    since: date | None = None  # the week in which the house started living together
    people: dict[date, list[str]] = {}  # who was active in each week, for the recap

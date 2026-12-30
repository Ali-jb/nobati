"""A house as modules see it: one section ("part") per module, and the moment at which something happens."""

from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import date, datetime
from functools import cached_property
from random import Random
from typing import Any, cast

from pydantic import BaseModel, ConfigDict

from .time import house_day, week_start


class Record(BaseModel):
    """Saved data. Keeps fields it does not know, so an older version never erases what a newer one saved."""

    model_config = ConfigDict(extra="allow")


class Part(Record):
    """What one module remembers about a house. Only that module may change it."""


@dataclass
class House:
    id: str
    begun: date  # the last house day that has begun for this house (BASE-3)
    parts: dict[type[Part], Part] = field(default_factory=dict)

    def __getitem__[P: Part](self, kind: type[P]) -> P:
        if kind not in self.parts:
            self.parts[kind] = kind()
        return cast(P, self.parts[kind])


@dataclass
class Moment:
    """Passed in, never fetched, so the same input always gives the same result."""

    at: datetime
    random: Random
    new_id: Callable[[], str]
    send: Callable[..., None]  # send(house, "turn_done", turn=...) tells the modules that listen
    go_to: Callable[[House, datetime], Moment]  # plays a sample house up to a later time (DEMO-4)

    @cached_property
    def today(self) -> date:
        return house_day(self.at)

    @cached_property
    def week(self) -> date:
        return week_start(self.today)


type Data = dict[str, Any]
type Command = Callable[[House, str, Data, Moment], Data | None]  # may change the house; returns extra fields

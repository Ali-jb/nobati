"""Checks the shape of a command's input against specs/api.yaml. Lengths and meaning are up to the modules."""

from collections.abc import Callable
from typing import Any

from ..core import Refused
from .contract import contract

ICONS = "dishes|cooking|toilet|vacuuming|trash|groceries|kitchen|dusting|ironing|laundry|other"
ITEMS = "rug|shelf|lamp|plant|frame|samovar|tea"
LONGEST = 500  # characters; every text has its own, much lower limit in BASE-8


def _one_of(written: str) -> Callable[[Any], bool]:
    options = written.split("|")
    return lambda v: isinstance(v, str) and v in options


def _whole(lowest: int, highest: int) -> Callable[[Any], bool]:
    return lambda v: type(v) is int and lowest <= v <= highest


SHAPES: dict[str, Callable[[Any], bool]] = {
    "text": lambda v: isinstance(v, str) and len(v) <= LONGEST,
    "id": lambda v: isinstance(v, str) and 0 < len(v) <= 80,
    "bool": lambda v: type(v) is bool,
    "number": _whole(-1_000_000, 1_000_000),
    "1-5": _whole(1, 5),
    "day": _one_of("sat|sun|mon|tue|wed|thu|fri"),
    "icon": _one_of(ICONS),
    "item": _one_of(ITEMS),
    "type": _one_of("daily|turn|split|own"),
}


def _fits(shape: str, value: Any) -> bool:
    if shape.startswith("list of "):
        inner = shape.removeprefix("list of ")
        return isinstance(value, list) and len(value) <= 50 and all(_fits(inner, v) for v in value)
    check = SHAPES.get(shape) or _one_of(shape)
    return check(value)


def checked(command: str, data: Any) -> dict[str, Any]:
    fields: dict[str, str] = contract()["commands"][command]["in"]
    if not isinstance(data, dict) or data.keys() - fields.keys():
        raise Refused("bad_input")
    for name, shape in fields.items():
        optional = shape.startswith("optional ")
        if name not in data:
            if optional:
                continue
            raise Refused("bad_input")
        if not _fits(shape.removeprefix("optional "), data[name]):
            raise Refused("bad_input")
    return data

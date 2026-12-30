"""Checks a command's input against specs/api.yaml and cleans its texts (BASE-8). Modules decide the rest."""

from collections.abc import Callable
from typing import Any

from ..core import Refused
from ..core.text import CARD, CAT_NAME, CHORE_NAME, HOUSE_NAME, MEMBER_NAME, clean
from .contract import contract

ICONS = "dishes|cooking|toilet|vacuuming|trash|groceries|kitchen|dusting|ironing|laundry|other"
ITEMS = "rug|shelf|lamp|plant|frame|samovar|tea"
LONGEST = 500  # characters, before cleaning
CODE = 40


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
    return {name: _cleaned(command, name, value) for name, value in data.items()}


def _cleaned(command: str, name: str, value: Any) -> Any:
    match name:
        case "house":
            return clean(value, HOUSE_NAME)
        case "cat":
            return clean(value, CAT_NAME, may_be_empty=True)  # HOUSE-1
        case "name":
            return clean(value, CHORE_NAME if command in ("addChore", "editChore") else MEMBER_NAME)
        case "cards":
            return [clean(card, CARD) for card in value]
        case "code":
            return clean(value, CODE).lower()  # phones like to start with a capital letter
    return value

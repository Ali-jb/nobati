"""The house module. Other modules may only use this file."""

import hashlib
from datetime import timedelta
from typing import Any

from ...core import Data, House, Moment, Refused
from ...core.copy import copy
from ..plan import api as plan
from .model import Former, HousePart, Member, MoveCode

PARTS = [HousePart]

COLOURS = ("teal", "night", "peach", "glow", "leaf")  # HOUSE-3
MOST_MEMBERS = 5  # HOUSE-5
CODE_LETTERS = "abcdefghjkmnpqrstuvwxyz23456789"  # without letters that look alike
INVITE_LENGTH, MOVE_CODE_LENGTH = 12, 8
MOVE_CODE_LASTS = timedelta(minutes=10)  # HOUSE-11


def members(house: House) -> list[Member]:
    """In joining order."""
    return list(house[HousePart].members)


def active(house: House) -> list[Member]:
    return [m for m in house[HousePart].members if m.status == "active"]


def arriving(house: House) -> Member | None:
    return next((m for m in house[HousePart].members if m.status == "arriving"), None)


def name_of(house: House, member: str) -> str:
    """Also for people who left."""
    part = house[HousePart]
    return next((m.name for m in [*part.members, *part.former] if m.id == member), "")


def is_living(house: House) -> bool:
    return house[HousePart].living


def everyone_is_here(house: House) -> bool:
    return house[HousePart].everyone_is_here


def start_living(house: House, now: Moment) -> None:
    house[HousePart].living = True


def back_to_setup(house: House, now: Moment) -> None:
    house[HousePart].living = False
    for member in house[HousePart].members:
        member.status = "active"


def activate(house: House, member: str, now: Moment) -> None:
    _member(house, member).status = "active"
    now.send(house, "member_active", member=member)


def remove(house: House, member: str, now: Moment) -> None:
    """Leaving or being removed (HOUSE-17)."""
    part = house[HousePart]
    gone = _member(house, member)
    part.members = [m for m in part.members if m.id != member]
    part.devices = [d for d in part.devices if d.member != member]
    part.move_codes = [c for c in part.move_codes if c.member != member]
    part.former.append(Former(id=gone.id, name=gone.name))
    if len(active(house)) < 2:
        part.everyone_is_here = False  # HOUSE-9
    if part.living and part.members:
        now.send(
            house, "news", to=[m.id for m in part.members], key="member_left", values={"name": gone.name}
        )
    now.send(house, "member_left", member=member, was=gone.status)


def view(house: House, me: str, now: Moment) -> dict[str, Any]:
    part = house[HousePart]
    mine = _member(house, me)
    return {
        "me": _seen(mine),
        "house": {
            "name": part.name,
            "cat": part.cat,
            "living": part.living,
            "everyone_is_here": part.everyone_is_here,
            "invite_code": part.invite or None,
            "members": [_seen(m) for m in part.members],
            "former": [{"id": f.id, "name": f.name} for f in part.former],
        },
    }


def _seen(member: Member) -> dict[str, str]:
    return {"id": member.id, "name": member.name, "colour": member.colour, "status": member.status}


def _member(house: House, member: str) -> Member:
    return next(m for m in house[HousePart].members if m.id == member)


def _code(now: Moment, length: int) -> str:
    return "".join(now.random.choice(CODE_LETTERS) for _ in range(length))


def _join(house: House, name: str, status: str, now: Moment) -> Member:
    part = house[HousePart]
    taken = {m.colour for m in part.members}
    colour = next(c for c in COLOURS if c not in taken)
    member = Member(id=now.new_id(), name=name, colour=colour, status=status)
    part.members.append(member)
    return member


def _invited(house: House, data: Data) -> HousePart:
    part = house[HousePart]
    if not part.invite or data["code"] != part.invite:
        raise Refused("bad_link")
    return part


# Commands


def _preview_invite(house: House, me: str, data: Data, now: Moment) -> Data:
    part = _invited(house, data)
    people = len(part.members)
    return {"house": part.name, "cat": part.cat, "people": people, "full": people >= MOST_MEMBERS}


def _create_house(house: House, me: str, data: Data, now: Moment) -> Data:
    part = house[HousePart]
    part.name = data["house"]
    part.cat = data.get("cat") or copy("ready.cat")
    part.invite = _code(now, INVITE_LENGTH)
    member = _join(house, data["name"], "active", now)
    plan.start(house, now)
    return {"me": member.id}


def _join_house(house: House, me: str, data: Data, now: Moment) -> Data:
    part = _invited(house, data)
    if len(part.members) >= MOST_MEMBERS:
        raise Refused("house_full")
    if part.living and arriving(house):
        raise Refused("busy")  # HOUSE-16
    if any(m.name == data["name"] for m in part.members):
        raise Refused("name_taken")
    told = [m.id for m in active(house)]
    member = _join(house, data["name"], "arriving" if part.living else "active", now)
    if part.living:
        now.send(house, "news", to=told, key="member_joined", values={"name": member.name})
    else:
        part.everyone_is_here = False  # HOUSE-9
    now.send(house, "member_joined", member=member.id)
    return {"me": member.id}


def _use_move_code(house: House, me: str, data: Data, now: Moment) -> Data:
    part = house[HousePart]
    hashed = hashlib.sha256(data["code"].encode()).hexdigest()
    found = next((c for c in part.move_codes if c.hash == hashed and now.at < c.until), None)
    if found is None:
        raise Refused("bad_link")
    part.move_codes.remove(found)
    return {"me": found.member}


def _everyone_is_here(house: House, me: str, data: Data, now: Moment) -> None:
    part = house[HousePart]
    if part.living:
        return
    if len(part.members) < 2:
        raise Refused("need_two")
    part.everyone_is_here = True
    now.send(house, "everyone_here")


def _edit_house(house: House, me: str, data: Data, now: Moment) -> None:
    part = house[HousePart]
    if "house" in data:
        part.name = data["house"]
    if "cat" in data:
        part.cat = data["cat"] or copy("ready.cat")


def _rename_me(house: House, me: str, data: Data, now: Moment) -> None:
    if any(m.name == data["name"] and m.id != me for m in house[HousePart].members):
        raise Refused("name_taken")
    _member(house, me).name = data["name"]


def _new_invite(house: House, me: str, data: Data, now: Moment) -> Data:
    part = house[HousePart]
    if part.sample:
        raise Refused("not_possible")
    part.invite = _code(now, INVITE_LENGTH)
    return {"code": part.invite}


def _create_move_code(house: House, me: str, data: Data, now: Moment) -> Data:
    part = house[HousePart]
    if part.sample:
        raise Refused("not_possible")
    code = _code(now, MOVE_CODE_LENGTH)
    part.move_codes = [c for c in part.move_codes if c.member != me]
    part.move_codes.append(
        MoveCode(hash=hashlib.sha256(code.encode()).hexdigest(), member=me, until=now.at + MOVE_CODE_LASTS)
    )
    return {"code": code}


def _leave_house(house: House, me: str, data: Data, now: Moment) -> None:
    remove(house, me, now)


commands = {
    "previewInvite": _preview_invite,
    "createHouse": _create_house,
    "joinHouse": _join_house,
    "useMoveCode": _use_move_code,
    "everyoneIsHere": _everyone_is_here,
    "editHouse": _edit_house,
    "renameMe": _rename_me,
    "newInvite": _new_invite,
    "createMoveCode": _create_move_code,
    "leaveHouse": _leave_house,
}

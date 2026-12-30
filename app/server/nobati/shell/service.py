"""One request from start to end: find the caller, bring the house up to date, act, save, show the view."""

import asyncio
import hashlib
import random
import secrets
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta
from typing import Any

from ..core import House, Moment, Refused
from ..core.time import TEHRAN, house_day, real_now
from ..modules.house.model import Device, HousePart
from . import modules
from .contract import contract
from .inputs import checked
from .storage import KEPT_TRIES, Document, Storage

SAVE_ATTEMPTS = 20  # members of one house who act at the same moment
TRIES_WITHIN = BLOCKED_FOR = timedelta(minutes=10)
SAMPLE_KEPT = timedelta(days=7)
CODE_LETTERS = "abcdefghjkmnpqrstuvwxyz23456789"  # without letters that look alike

OPEN = {name for name, c in contract()["commands"].items() if c.get("open")}
SAMPLE_ONLY = {name for name, c in contract()["commands"].items() if "not_in_demo" in c["fails"]}
FOR_ARRIVING = {"rate", "acceptSplit", "swapDraft", "renameMe", "createMoveCode", "leaveHouse", "seenNews"}


class NotBuilt(Exception):
    pass


def new_code(length: int) -> str:
    return "".join(secrets.choice(CODE_LETTERS) for _ in range(length))


def hashed(secret: str) -> str:
    return hashlib.sha256(secret.encode()).hexdigest()


@dataclass
class Answer:
    view: dict[str, Any] | None
    gives: dict[str, Any] = field(default_factory=dict)
    new_secret: str | None = None  # to be put in the browser's cookie


@dataclass
class Visit:
    """A house as read from storage, up to date, with the member who is asking."""

    document: Document
    house: House
    me: str
    now: Moment
    changed: bool


class Service:
    def __init__(self, storage: Storage, test_mode: bool = False) -> None:
        self.storage, self.test_mode = storage, test_mode
        self.test_time: datetime | None = None
        self.random = random.SystemRandom()

    # Time

    def real(self) -> datetime:
        return self.test_time or real_now()

    def moment(self, house: House, at: datetime | None = None) -> Moment:
        at = at or self.real() + timedelta(seconds=house[HousePart].clock_ahead)

        def send(target: House, event: str, **values: Any) -> None:
            modules.send(target, event, now, **values)

        now = Moment(at=at, random=self.random, new_id=lambda: secrets.token_hex(6), send=send)
        return now

    # Asking

    async def view(self, secret: str | None) -> dict[str, Any]:
        for _ in range(SAVE_ATTEMPTS):
            visit = await self._visit(secret)
            if visit is None:
                raise Refused("not_member")
            if not visit.changed or await self._save(visit):
                return modules.view(visit.house, visit.me, visit.now)
            await self._pause()
        raise RuntimeError("could not save after many attempts")

    async def run(self, command: str, data: Any, secret: str | None, address: str) -> Answer:
        if command == "testClock":
            return self._set_clock(data)
        if command not in OPEN:
            return await self._as_member(command, data, secret)
        if command not in modules.COMMANDS:
            raise NotBuilt(command)
        uses_code = "slow_down" in contract()["commands"][command]["fails"]
        if uses_code and await self._is_blocked(address):
            raise Refused("slow_down")
        try:
            return await self._open(command, checked(command, data), secret)
        except Refused as refused:
            if uses_code and refused.code == "bad_link":
                await self.storage.add_wrong_try(hashed(address), self.real())
            raise

    async def _as_member(self, command: str, data: Any, secret: str | None) -> Answer:
        for _ in range(SAVE_ATTEMPTS):
            visit = await self._visit(secret)
            if visit is None:
                raise Refused("not_member")
            here = visit.house[HousePart]
            if command in SAMPLE_ONLY and not here.sample:
                raise Refused("not_in_demo")
            values = checked(command, data)
            if command not in modules.COMMANDS:
                raise NotBuilt(command)
            me = next(m for m in here.members if m.id == visit.me)
            if me.status == "arriving" and command not in FOR_ARRIVING:
                raise Refused("not_possible")
            gives = modules.COMMANDS[command](visit.house, visit.me, values, visit.now) or {}
            visit.me = gives.pop("me", visit.me)  # actAs answers as someone else
            visit.now = self.moment(visit.house)  # skipDay moves the clock
            modules.catch_up(visit.house, visit.now, self._moments(visit.house))
            if await (self._save(visit) if here.members else self.storage.delete(visit.document)):
                still_here = any(m.id == visit.me for m in here.members)
                return Answer(modules.view(visit.house, visit.me, visit.now) if still_here else None, gives)
            await self._pause()
        raise RuntimeError("could not save after many attempts")

    async def _open(self, command: str, data: dict[str, Any], secret: str | None) -> Answer:
        """Commands of someone who is not in a house yet."""
        act = modules.COMMANDS[command]
        for _ in range(SAVE_ATTEMPTS):
            document: Document | None = None
            if "code" in data:
                key, value = (
                    ("move_code", hashed(data["code"]))
                    if command == "useMoveCode"
                    else ("invite", data["code"])
                )
                document = await self.storage.find(key, value) if data["code"] else None
                if document is None:
                    raise Refused("bad_link")
                house = self._read(document)
            else:
                house = House(id=secrets.token_hex(8), begun=house_day(self.real()))
            now = self.moment(house)
            modules.catch_up(house, now, self._moments(house))
            if command == "previewInvite":
                return Answer(await self._own_view(secret), act(house, "", data, now) or {})
            current = await self._visit(secret)
            if current and not current.house[HousePart].sample:
                raise Refused("not_possible")
            me = (act(house, "", data, now) or {})["me"]
            new_secret = secrets.token_urlsafe(24)
            house[HousePart].devices.append(Device(hash=hashed(new_secret), member=me))
            now = self.moment(house)  # a sample house may have set its own clock
            visit = Visit(document or {"_id": house.id, "version": 0}, house, me, now, True)
            if document is None:
                await self.storage.add(self._written(visit))
            elif not await self._save(visit):
                await self._pause()
                continue
            return Answer(modules.view(house, me, now), {}, new_secret)
        raise RuntimeError("could not save after many attempts")

    # Houses in storage

    async def _visit(self, secret: str | None) -> Visit | None:
        device = hashed(secret) if secret else None
        document = await self.storage.find("device", device) if device else None
        if document is None:
            return None
        house = self._read(document)
        here = house[HousePart]
        me = next((d.member for d in here.devices if d.hash == device), None)
        if me is None or not any(m.id == me for m in here.members):
            return None
        changed = False
        if here.sample:
            if here.used and self.real() - here.used > SAMPLE_KEPT:
                await self.storage.delete(document)
                return None
            if not here.used or self.real() - here.used > timedelta(hours=1):
                here.used, changed = self.real(), True
        now = self.moment(house)
        changed = modules.catch_up(house, now, self._moments(house)) or changed
        return Visit(document, house, me, now, changed)

    async def _own_view(self, secret: str | None) -> dict[str, Any] | None:
        try:
            return await self.view(secret)
        except Refused:
            return None

    async def _save(self, visit: Visit) -> bool:
        return await self.storage.save(self._written(visit))

    def _read(self, document: Document) -> House:
        parts = {
            kind: kind.model_validate(document[_key(kind)])
            for kind in modules.PARTS
            if _key(kind) in document
        }
        return House(id=document["_id"], begun=date.fromisoformat(document["begun"]), parts=dict(parts))

    def _written(self, visit: Visit) -> Document:
        house = visit.house
        document = {"_id": house.id, "version": visit.document["version"], "begun": house.begun.isoformat()}
        document |= {_key(kind): part.model_dump(mode="json") for kind, part in house.parts.items()}
        if (used := house[HousePart].used) is not None:
            document["expires"] = used + SAMPLE_KEPT + timedelta(days=1) - TEHRAN  # Mongo cleans up in UTC
        return document

    def _moments(self, house: House) -> Callable[[datetime], Moment]:
        return lambda at: self.moment(house, at)

    async def _pause(self) -> None:
        await asyncio.sleep(self.random.uniform(0, 0.02))

    # Too many wrong codes (QUAL-8), and the test clock (QUAL-16)

    async def _is_blocked(self, address: str) -> bool:
        tries = await self.storage.wrong_tries(hashed(address))
        many = len(tries) >= KEPT_TRIES and tries[-1] - tries[0] <= TRIES_WITHIN
        return many and self.real() < tries[-1] + BLOCKED_FOR

    def _set_clock(self, data: Any) -> Answer:
        if not self.test_mode:
            raise Refused("not_found")
        try:
            self.test_time = datetime.fromisoformat(checked("testClock", data)["now"])
        except ValueError:
            raise Refused("bad_input") from None
        return Answer(None)


def _key(kind: Any) -> str:
    return kind.key

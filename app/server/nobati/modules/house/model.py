from datetime import datetime
from typing import ClassVar

from pydantic import BaseModel

from ...core import Part


class Member(BaseModel):
    id: str
    name: str
    colour: str
    status: str = "active"  # or "arriving"


class Device(BaseModel):
    hash: str  # the secret itself is only in the browser's cookie
    member: str


class MoveCode(BaseModel):
    hash: str
    member: str
    until: datetime


class Former(BaseModel):
    id: str
    name: str


class HousePart(Part):
    key: ClassVar[str] = "house"

    name: str = ""
    cat: str = ""
    living: bool = False
    everyone_is_here: bool = False
    invite: str = ""  # empty in a sample house
    members: list[Member] = []  # in joining order
    former: list[Former] = []
    devices: list[Device] = []
    move_codes: list[MoveCode] = []
    sample: bool = False
    clock_ahead: int = 0  # seconds that a sample house's own clock is ahead (DEMO-4)
    used: datetime | None = None  # real time of last use, for a sample house (DEMO-9)

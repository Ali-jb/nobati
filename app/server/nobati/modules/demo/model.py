from typing import ClassVar

from ...core import Part


class DemoPart(Part):
    key: ClassVar[str] = "demo"

    start: str = ""  # "story" or "running"

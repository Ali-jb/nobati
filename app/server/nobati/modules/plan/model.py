from datetime import datetime
from typing import ClassVar

from ...core import Part


class PlanPart(Part):
    key: ClassVar[str] = "plan"

    until: datetime | None = None  # when the trial or the bought time runs out
    period: str | None = None  # the last choice bought; none means the house is still on its trial

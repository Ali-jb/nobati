"""The texts of specs/copy.fa.yaml, so no Persian text is written in code."""

import os
from functools import cache
from pathlib import Path
from typing import Any

import yaml

SPECS = Path(os.environ.get("SPECS_DIR") or Path(__file__).resolve().parents[4] / "specs")


@cache
def _texts() -> dict[str, Any]:
    return yaml.safe_load((SPECS / "copy.fa.yaml").read_text(encoding="utf-8"))


def copy(key: str) -> Any:
    """A text or a list, by its dotted key."""
    found: Any = _texts()
    for part in key.split("."):
        found = found[part]
    return found

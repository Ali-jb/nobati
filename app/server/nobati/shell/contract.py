"""Reads specs/api.yaml, so commands and error codes are written in one place only."""

import os
from functools import cache
from pathlib import Path
from typing import Any

import yaml

SPECS = Path(os.environ.get("SPECS_DIR") or Path(__file__).resolve().parents[4] / "specs")


@cache
def contract() -> dict[str, Any]:
    return yaml.safe_load((SPECS / "api.yaml").read_text(encoding="utf-8"))

"""Cleaning of typed text (BASE-8)."""

import unicodedata

from .errors import Refused

HOUSE_NAME, CAT_NAME, MEMBER_NAME, CHORE_NAME, CARD = 30, 20, 20, 24, 40
LETTERS = str.maketrans({"ي": "ی", "ك": "ک"})
UNUSABLE = {"Cc", "Cn", "Co", "Cs"}  # control characters and the like; the half-space is allowed


def tidy(text: str) -> str:
    return " ".join(text.translate(LETTERS).split())


def clean(text: str, longest: int) -> str:
    text = tidy(text)
    if not 1 <= len(text) <= longest or any(unicodedata.category(c) in UNUSABLE for c in text):
        raise Refused("bad_input")
    return text

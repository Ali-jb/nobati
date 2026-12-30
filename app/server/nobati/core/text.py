"""Cleaning of typed text (BASE-8)."""

import unicodedata

from .errors import Refused

HOUSE_NAME, CAT_NAME, MEMBER_NAME, CHORE_NAME, CARD = 30, 20, 20, 24, 40
LETTERS = str.maketrans({"ي": "ی", "ك": "ک"})
UNUSABLE = {"Cc", "Cn", "Co", "Cs"}  # control characters and the like; the half-space is allowed
VISIBLE = "LNPS"  # letters, numbers, punctuation and symbols, such as emoji


def tidy(text: str) -> str:
    return " ".join(text.translate(LETTERS).split())


def clean(text: str, longest: int, may_be_empty: bool = False) -> str:
    text = tidy(text)
    kinds = [unicodedata.category(c) for c in text]
    if len(text) > longest or any(kind in UNUSABLE for kind in kinds):
        raise Refused("bad_input")
    if not any(kind[0] in VISIBLE for kind in kinds):
        if may_be_empty:
            return ""
        raise Refused("bad_input")
    return text

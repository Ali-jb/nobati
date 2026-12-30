"""Proves that the engine can both pass and fail, against a very small fake app."""

import asyncio
import copy
import sys
from typing import Any

from driver import Failed, Names, Reply
from engine import Engine, ScenarioError

CONTRACT: dict[str, Any] = {
    "errors": {"not_member": 401, "not_possible": 409},
    "commands": {
        "createHouse": {"in": {"name": "text"}},
        "takeTurn": {"in": {"turn": "id"}},
        "sloppy": {"in": {}},  # refuses, but changes the view
        "testClock": {"in": {"now": "text"}},
    },
    "view": {
        "me": {"id": "id", "name": "text"},
        "house": {"members": [{"id": "id", "name": "text"}]},
        "chores": [{"id": "id", "name": "text", "icon": "icon"}],
        "turns": [{"id": "id", "chore_id": "id", "icon": "icon", "owner": "member id or null"}],
        "count": "number",
        "code": "text",
    },
}


class Fake:
    own_steps: frozenset[str] = frozenset()

    def __init__(self, extra_field: bool = False):
        self.extra_field = extra_field
        self.state: dict[str, Any] = {
            "me": {"id": "m1", "name": "سارا"},
            "house": {"members": [{"id": "m1", "name": "سارا"}]},
            "chores": [{"id": "c1", "name": "ظرف‌ها", "icon": "dishes"}],
            "turns": [{"id": "c1@2026-12-26", "chore_id": "c1", "icon": "dishes", "owner": None}],
            "count": 3,
            "code": "abcdefgh",
        }

    async def start(self) -> None: ...
    async def stop(self) -> None: ...
    async def clock(self, now: str) -> None: ...
    async def play(self, step: dict[str, Any], names: Names) -> None: ...

    async def view(self, person: str) -> Reply:
        extra = {"secret": 1} if self.extra_field else {}
        return Reply(200, {"view": copy.deepcopy(self.state) | extra})

    async def command(self, person: str, name: str, data: dict[str, Any]) -> Reply:
        refused = Reply(409, {"error": "not_possible"})
        if name == "sloppy":
            self.state["count"] += 1
            return refused
        if name == "takeTurn":
            if self.state["turns"][0]["owner"]:
                return refused
            self.state["turns"][0]["owner"] = "m1"
        return await self.view(person)


def see(path: str, expected: Any) -> dict[str, Any]:
    return {"as": "sara", "see": {path: expected}}


CREATE = {"as": "sara", "do": "createHouse", "with": {"name": "سارا"}}
TAKE = {"as": "sara", "do": "takeTurn", "with": {"turn": "dishes@sat"}}

# Each expected-value form: a value that must pass, and one that must fail.
FORMS: list[tuple[str, Any, Any]] = [
    ("count", 3, 4),
    ("turns.dishes@sat.owner", None, "sara"),
    ("house.members.sara.name", "سارا", "نیما"),
    ("chores.0.id", "dishes", "toilet"),
    ("turns", {"count": 1}, {"count": 2}),
    ("house.members.0", {"not": None}, {"has": 1}),
    ("count", {"one_of": [1, 3]}, {"one_of": [1, 2]}),
    ("count", {"not": 4}, {"not": 3}),
    ("count", {"at_least": 3}, {"at_least": 4}),
    ("count", {"at_most": 3}, {"at_most": 2}),
    ("code", {"length": 8}, {"length": 7}),
    ("turns.dishes@mon", "absent", {"not": None}),
]
MORE: list[tuple[str, list[dict[str, Any]], type[Exception] | None]] = [
    ("has", [TAKE, see("turns.dishes@sat.owner", "sara")], None),
    ("nowhere", [{"as": "sara", "nowhere": ["rank", 99]}], None),
    ("nowhere found", [{"as": "sara", "nowhere": ["abcdefgh"]}], Failed),
    ("fails", [TAKE, {**TAKE, "fails": "not_possible"}], None),
    ("fails but succeeded", [{**TAKE, "fails": "not_possible"}], Failed),
    ("fails but changed the view", [{"as": "sara", "do": "sloppy", "fails": "not_possible"}], Failed),
    ("one_fails", [{"together": [TAKE, TAKE], "one_fails": "not_possible"}], None),
    ("one_fails but none did", [{"together": [CREATE, CREATE], "one_fails": "not_possible"}], Failed),
    ("unknown step", [{"as": "sara", "jump": True}], ScenarioError),
    ("unknown path", [see("house.colour", "red")], ScenarioError),
    ("unknown path, absent", [see("houses", "absent")], ScenarioError),
]


async def outcome(steps: list[dict[str, Any]], driver: Fake) -> type[Exception] | None:
    try:
        await Engine(driver, CONTRACT).run([CREATE, *steps])
    except (Failed, ScenarioError) as error:
        return type(error)
    return None


async def main() -> list[str]:
    wrong = []
    for path, good, bad in FORMS:
        if await outcome([see(path, good)], Fake()) is not None:
            wrong.append(f"{path} {good} should pass")
        if await outcome([see(path, bad)], Fake()) is not Failed:
            wrong.append(f"{path} {bad} should fail")
    for title, steps, wanted in MORE:
        if await outcome(steps, Fake()) is not wanted:
            wrong.append(f"{title}: expected {wanted}")
    if await outcome([], Fake(extra_field=True)) is not Failed:
        wrong.append("a view field that api.yaml does not describe should fail")
    return wrong


if __name__ == "__main__":
    if problems := asyncio.run(main()):
        print("\n".join(problems))
        sys.exit(1)

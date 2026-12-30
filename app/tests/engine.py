"""Plays one scenario through a Driver. The format is described in specs/scenarios/README.md."""

import asyncio
import json
import re
from datetime import date, datetime, timedelta
from typing import Any

from driver import Driver, Failed, Reply

PEOPLE = {"sara": "سارا", "nima": "نیما", "arash": "آرش", "mina": "مینا", "omid": "امید", "reza": "رضا"}
ICONS = [
    "dishes",
    "cooking",
    "toilet",
    "vacuuming",
    "trash",
    "groceries",
    "kitchen",
    "dusting",
    "ironing",
    "laundry",
    "other",
]  # CHORE-2
JOINING = {"createHouse", "joinHouse", "useMoveCode", "createDemo"}
KINDS = ("now", "do", "rates", "see", "nowhere", "together", "play")
EXTRA = {"as", "with", "fails", "one_fails", "call", "gives", "within"}
OPERATORS = {"has", "lacks", "count", "one_of", "not", "at_least", "at_most", "length", "matches"}
DAYS = ["sat", "sun", "mon", "tue", "wed", "thu", "fri"]
WEEK_1 = date(2026, 12, 26)
TURN = re.compile(r"^([A-Za-z_-]+)@(sat|sun|mon|tue|wed|thu|fri)(?:\+(\d+))?$")
MISSING = "<absent>"


class ScenarioError(Exception):
    """The scenario itself is wrong: an unknown step, path or name."""


def day_of(day: str, week: str | None) -> date:
    return WEEK_1 + timedelta(days=DAYS.index(day) + 7 * int(week or 0))


def moment(written: str) -> datetime:
    """A calendar day and a time, such as sat+1 10:00."""
    found = re.match(r"^(\w{3})(?:\+(\d+))? (\d\d):(\d\d)$", written)
    if not found or found[1] not in DAYS:
        raise ScenarioError(f"unknown time {written!r}")
    day = day_of(found[1], found[2])
    return datetime(day.year, day.month, day.day, int(found[3]), int(found[4]))


def equal(a: Any, b: Any) -> bool:
    if isinstance(a, bool) or isinstance(b, bool):
        return a is b
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(map(equal, a, b, strict=False))
    if isinstance(a, dict) and isinstance(b, dict):
        return a.keys() == b.keys() and all(equal(a[k], b[k]) for k in a)
    return a == b


def operator(expected: Any) -> str | None:
    if isinstance(expected, dict) and len(expected) == 1 and next(iter(expected)) in OPERATORS:
        return next(iter(expected))
    return None


def matches(expected: Any, found: Any) -> bool:
    if expected == "absent":
        return found == MISSING
    if found == MISSING:
        return False
    op = operator(expected)
    if op is None:
        return equal(expected, found)
    arg = expected[op]
    number = isinstance(found, int | float) and not isinstance(found, bool)
    match op:
        case "has" | "lacks":
            return isinstance(found, list) and any(equal(arg, x) for x in found) == (op == "has")
        case "count":
            return isinstance(found, list) and len(found) == arg
        case "one_of":
            return any(equal(x, found) for x in arg)
        case "not":
            return not equal(arg, found)
        case "at_least":
            return number and found >= arg
        case "at_most":
            return number and found <= arg
        case "length":
            return isinstance(found, str) and len(found) == arg
        case _:
            return isinstance(found, str) and re.search(arg, found) is not None


def short(value: Any, limit: int = 120) -> str:
    text = value if isinstance(value, str) else json.dumps(value, ensure_ascii=False)
    return text if len(text) <= limit else text[:limit] + "..."


def shape(value: Any, spec: Any, where: str) -> None:
    """A view has exactly the fields of api.yaml. Any object may be null."""
    if isinstance(spec, list):
        if not isinstance(value, list):
            raise Failed(f"view field {where}: expected a list, found {short(value)}")
        for item in value:
            shape(item, spec[0], where)
    elif isinstance(spec, dict) and value is not None:
        if not isinstance(value, dict):
            raise Failed(f"view field {where}: expected an object, found {short(value)}")
        keys = list(spec)
        if keys == ["chore id"]:
            for item in value.values():
                shape(item, spec["chore id"], where)
        elif keys != ["name"]:
            extra, lacking = sorted(value.keys() - spec.keys()), sorted(spec.keys() - value.keys())
            if extra or lacking:
                raise Failed(f"view field {where or 'view'}: not in api.yaml {extra}, missing {lacking}")
            for key, sub in spec.items():
                shape(value[key], sub, f"{where}.{key}".lstrip("."))


class Engine:
    def __init__(self, driver: Driver, contract: dict[str, Any], log: list[str] | None = None):
        self.driver, self.contract, self.spec = driver, contract, contract["view"]
        self.log: list[str] = [] if log is None else log
        self.views: dict[str, dict[str, Any] | None] = {}
        self.people: list[str] = []
        self.members: list[str] = []
        self.ids: dict[str, str] = {}
        self.icons: dict[str, str] = {}
        self.calls: dict[str, dict[str, Any]] = {}
        self.time = moment("sat 10:00")
        self.reader = "sara"  # whose view values are read from
        self.step = "start"

    # Playing

    async def run(self, steps: list[dict[str, Any]]) -> None:
        self.step = "clock sat 10:00"
        await self.driver.clock(self.time.isoformat(timespec="minutes"))
        for step in steps:
            self.step = short(json.dumps(step, ensure_ascii=False), 160)
            self.log.append(self.step)
            await self.play_step(step)

    async def play_step(self, step: dict[str, Any]) -> None:
        kinds = [k for k in step if k in KINDS or k in self.driver.own_steps]
        if len(kinds) != 1 or step.keys() - set(kinds) - EXTRA:
            raise ScenarioError(f"unknown step {sorted(step)}")
        kind = kinds[0]
        person = step.get("as", "sara")
        if person not in PEOPLE:
            raise ScenarioError(f"unknown person {person}")
        if "as" in step and person not in self.people:
            self.people.append(person)
        if kind in self.driver.own_steps:
            for p in {*self.members, *([person] if "as" in step else [])}:
                await self.refresh(p)
                if self.views.get(p) and p not in self.members:  # joined through a screen
                    self.members.append(p)
            self.reader = person
            await self.driver.play(step, self)
        elif kind == "now":
            await self.set_time(moment(step["now"]))
        elif kind == "do":
            await self.do(step)
        elif kind == "rates":
            for chore, value in step["rates"].items():
                await self.do({"as": person, "do": "rate", "with": {"chore": chore, "value": value}})
        elif kind == "see":
            await self.see(person, step["see"])
        elif kind == "nowhere":
            await self.nowhere(person, step["nowhere"])
        elif kind == "together":
            await self.together(step)
        else:
            await self.play_until(step["play"])

    async def set_time(self, when: datetime) -> None:
        if when < self.time:
            raise ScenarioError(f"time only moves forward: {when} is before {self.time}")
        self.time = when
        await self.driver.clock(when.isoformat(timespec="minutes"))

    # Views

    def learn(self, person: str, view: dict[str, Any] | None) -> None:
        self.views[person] = view
        if not view:
            return
        house = view.get("house") or {}
        for member in [*house.get("former", []), *house.get("members", [])]:
            for name, written in PEOPLE.items():
                if member.get("name") == written:
                    self.ids[name] = member["id"]
        seen: set[str] = set()
        made = {c.get("chore") for c in self.calls.values()}
        for chore in view.get("chores") or []:
            if chore.get("icon") not in seen and chore.get("id") not in made:
                seen.add(chore.get("icon"))
                self.icons[chore.get("icon")] = chore.get("id")
        for turn in view.get("turns") or []:
            self.icons.setdefault(turn.get("icon"), turn.get("chore_id"))

    async def refresh(self, person: str) -> Reply:
        reply = await self.driver.view(person)
        if reply.status == 200:
            shape(reply.body.get("view"), self.spec, "")
            self.learn(person, reply.body.get("view"))
        else:
            self.views[person] = None
        return reply

    async def view_of(self, person: str) -> dict[str, Any]:
        reply = await self.refresh(person)
        view = self.views[person]
        if view is None:
            raise Failed(f"expected the view of {person}, found {reply.status} {short(reply.body)}")
        return view

    async def prepare(self, person: str) -> None:
        for p in dict.fromkeys([person, *self.members[:1]]):
            await self.refresh(p)

    # Names and values

    def person_id(self, name: str) -> str:
        if name not in self.ids:
            raise Failed(f"expected {name} to be a member of a house, found no id")
        return self.ids[name]

    def chore_id(self, name: str) -> str | None:
        if name == "no-such-id":
            return name
        if name in self.calls:
            call = self.calls[name]
            for view in self.views.values():
                for chore in (view or {}).get("chores") or []:
                    if chore["id"] == call.get("chore") or chore["name"] == call.get("chore_name"):
                        return chore["id"]
            return call.get("chore")
        if name not in self.icons and name not in ICONS:
            raise ScenarioError(f"unknown name {name!r}")
        return self.icons.get(name)

    def turn_id(self, found: re.Match[str]) -> str:
        chore = self.chore_id(found[1]) or f"?{found[1]}"
        return f"{chore}@{day_of(found[2], found[3]).isoformat()}"

    def change_id(self, name: str) -> str | None:
        if name in self.calls and self.calls[name].get("change"):
            return self.calls[name]["change"]
        for view in [self.views.get(self.reader), *self.views.values()]:
            for change in (view or {}).get("changes") or []:
                chore = change.get("chore") or {}
                wanted = self.chore_id(name)
                if (wanted and wanted in (change.get("chore_id"), chore.get("id"))) or chore.get(
                    "icon"
                ) == name:
                    return change["id"]
        return None

    def is_path(self, written: Any) -> bool:
        return (
            isinstance(written, str)
            and re.match(r"^\w+(\.[\w@+-]+)+$", written) is not None
            and written.split(".")[0] in self.spec
        )

    def read(self, person: str, path: str) -> Any:
        view = self.views.get(person) or next(
            (self.views[p] for p in self.members if self.views.get(p)), None
        )
        if view is None:
            raise Failed(f"expected a view to read {path} from, found none")
        found, _ = self.lookup(view, path)
        if found == MISSING:
            raise Failed(f"expected a value at {path}, found none")
        return found["id"] if isinstance(found, dict) and "id" in found else found

    def value(self, person: str, written: Any) -> Any:
        if isinstance(written, list):
            return [self.value(person, x) for x in written]
        if isinstance(written, dict):
            return {k: self.value(person, v) for k, v in written.items()}
        if not isinstance(written, str):
            return written
        self.reader = person
        if self.is_path(written):
            return self.read(person, written)
        if found := TURN.match(written):
            return self.turn_id(found)
        if written in PEOPLE:
            return self.person_id(written)
        if written in self.calls:
            return self.calls[written].get("code") or self.chore_id(written) or self.calls[written]["change"]
        if written in ICONS and written in self.icons:
            return self.icons[written]
        return written

    def argument(self, person: str, command: str, field: str, written: Any) -> Any:
        """One input of a command, resolved by the type api.yaml gives it."""
        if not isinstance(written, str) or self.is_path(written):
            return self.value(person, written)
        kind = str(self.contract["commands"][command]["in"].get(field, ""))
        if field == "code":
            return self.calls.get(written, {}).get("code", written)
        if not re.search(r"\bid\b", kind):
            return written
        if found := TURN.match(written):
            return self.turn_id(found)
        if written in PEOPLE:
            return self.person_id(written)
        if written == "no-such-id":
            return written
        got = self.change_id(written) if field == "change" else self.chore_id(written)
        if got is None:
            raise Failed(f"expected {written} in the view, found no such {field}")
        return got

    # Commands

    def arguments(self, step: dict[str, Any]) -> tuple[str, str, dict[str, Any]]:
        person, command = step.get("as", "sara"), step["do"]
        if command not in self.contract["commands"]:
            raise ScenarioError(f"unknown command {command}")
        self.reader = person
        data = {k: self.argument(person, command, k, v) for k, v in (step.get("with") or {}).items()}
        return person, command, data

    def refused(self, reply: Reply, code: str) -> None:
        status = self.contract["errors"].get(code)
        if status is None:
            raise ScenarioError(f"unknown error {code}")
        if reply.status != status or reply.body.get("error") != code:
            raise Failed(f"expected {status} {code}, found {reply.status} {short(reply.body.get('error'))}")

    def succeeded(self, person: str, command: str, reply: Reply) -> None:
        if reply.status != 200:
            raise Failed(f"expected {command} to succeed, found {reply.status} {short(reply.body)}")
        if command == "testClock":
            return
        wanted = {"view", *self.contract["commands"][command].get("gives", {})}
        if set(reply.body) != wanted:
            raise Failed(f"expected the answer fields {sorted(wanted)}, found {sorted(reply.body)}")
        shape(reply.body["view"], self.spec, "")
        self.learn(person, reply.body["view"])
        if command in JOINING and person not in self.members:
            self.members.append(person)
        if command == "leaveHouse" and person in self.members:
            self.members.remove(person)

    async def do(self, step: dict[str, Any]) -> None:
        await self.prepare(step.get("as", "sara"))
        person, command, data = self.arguments(step)
        fails = step.get("fails")
        before = await self.driver.view(person) if fails else None
        old = self.views.get(person)
        reply = await self.driver.command(person, command, data)
        if fails:
            self.refused(reply, fails)
            after = await self.driver.view(person)
            if before and (before.status, before.body) != (after.status, after.body):
                raise Failed(f"expected the view to stay the same after {fails}, found it changed")
            return
        self.succeeded(person, command, reply)
        if "gives" in step:
            given = {k: v for k, v in reply.body.items() if k != "view"}
            wanted = step["gives"]
            if given.keys() != wanted.keys() or not all(matches(wanted[k], given[k]) for k in wanted):
                raise Failed(f"expected gives {short(wanted)}, found {short(given)}")
        if "call" in step:
            self.call(step["call"], old, reply.body)

    def call(self, name: str, old: dict[str, Any] | None, body: dict[str, Any]) -> None:
        if "code" in body:
            self.calls[name] = {"code": body["code"]}
            return
        view = body.get("view") or {}
        for key in ("changes", "chores"):
            known = {x["id"] for x in (old or {}).get(key) or []}
            for made in view.get(key) or []:
                if made["id"] in known:
                    continue
                if key == "chores":
                    self.calls[name] = {"chore": made["id"], "chore_name": made["name"]}
                else:
                    chore = made.get("chore") or {}
                    self.calls[name] = {
                        "change": made["id"],
                        "chore": made.get("chore_id") or chore.get("id"),
                        "chore_name": chore.get("name"),
                    }
                return
        raise Failed(f"expected a new chore, change or code to call {name}, found none")

    async def together(self, step: dict[str, Any]) -> None:
        """Commands and the driver's own steps, such as two taps, all at the same moment."""
        own, commands = [], []
        for s in step["together"]:
            if len(kinds := [k for k in s if k in self.driver.own_steps]) == 1:
                own.append(s)
            elif "do" not in s or kinds or s.keys() - {"as", "do", "with"}:
                raise ScenarioError(f"together takes plain commands and own steps, found {sorted(s)}")
            else:
                commands.append(s)
            await self.prepare(s.get("as", "sara"))
        calls = [self.arguments(s) for s in commands]
        sent = [self.driver.command(*c) for c in calls]
        played = [self.driver.play(s, self) for s in own]
        results = await asyncio.gather(*sent, *played)
        replies: list[Reply] = [r for r in results[: len(sent)] if r is not None]
        failed = [r for r in replies if r.status != 200]
        for (person, command, _), reply in zip(calls, replies, strict=True):
            if reply.status == 200:
                self.succeeded(person, command, reply)
        wanted = step.get("one_fails")
        if len(failed) != (1 if wanted else 0):
            found = [r.body.get("error", "ok") for r in replies]
            raise Failed(f"expected {'exactly one' if wanted else 'none'} to fail, found {found}")
        if wanted:
            self.refused(failed[0], wanted)

    # Looking

    def lookup(self, view: Any, path: str) -> tuple[Any, Any]:
        """The value at a path (or MISSING) and what api.yaml says it is."""
        node, spec, name = view, self.spec, ""
        for part in path.split("."):
            if isinstance(spec, str) and spec.startswith("chore or"):
                spec = self.spec["chores"][0]
            if isinstance(spec, list):
                spec = spec[0]
                index = self.index(node, name, part) if node != MISSING else None
                node = MISSING if index is None else node[index]
            else:
                if not isinstance(spec, dict):
                    raise ScenarioError(f"view has no {path}")
                keys = list(spec)
                if keys == ["chore id"]:
                    spec, key = spec["chore id"], self.chore_id(part)
                elif keys == ["name"]:
                    spec, key = None, part
                elif part in spec:
                    spec, key = spec[part], part
                else:
                    raise ScenarioError(f"view has no {path}")
                node = node[key] if isinstance(node, dict) and key in node else MISSING
            name = part
        return node, spec

    def index(self, items: Any, name: str, part: str) -> int | None:
        if not isinstance(items, list):
            return None
        if part.isdigit():
            return int(part) if int(part) < len(items) else None
        if name == "chores":
            key, wanted = "id", self.chore_id(part)
        elif name == "turns":
            found = TURN.match(part)
            if not found:
                raise ScenarioError(f"not a turn: {part}")
            key, wanted = "id", self.turn_id(found)
        elif name in ("members", "former", "lines"):
            if part not in PEOPLE:
                raise ScenarioError(f"unknown person {part}")
            key, wanted = "member" if name == "lines" else "id", self.ids.get(part)
        elif name == "changes":
            key, wanted = "id", self.change_id(part)
        else:
            raise ScenarioError(f"{name} can only be addressed by position, not {part}")
        return next((i for i, x in enumerate(items) if wanted is not None and x.get(key) == wanted), None)

    def expectation(self, expected: Any, spec: Any) -> Any:
        """Replaces names by ids wherever api.yaml says the value is an id."""
        if expected == "absent":
            return expected
        if op := operator(expected):
            arg = expected[op]
            if op in ("has", "lacks"):
                return {op: self.expectation(arg, spec[0] if isinstance(spec, list) else spec)}
            if op == "one_of":
                return {op: [self.expectation(x, spec) for x in arg]}
            return {op: self.expectation(arg, spec)} if op == "not" else expected
        if isinstance(spec, list) and isinstance(expected, list):
            return [self.expectation(x, spec[0]) for x in expected]
        if isinstance(spec, dict) and isinstance(expected, dict):
            if list(spec) == ["chore id"]:
                return {self.chore_id(k): self.expectation(v, spec["chore id"]) for k, v in expected.items()}
            return {k: self.expectation(v, spec.get(k)) for k, v in expected.items()}
        if isinstance(spec, str) and re.search(r"\bid\b", spec) and isinstance(expected, str):
            if found := TURN.match(expected):
                return self.turn_id(found)
            if expected in PEOPLE:
                return self.person_id(expected)
            return self.chore_id(expected) or f"?{expected}"
        return expected

    async def see(self, person: str, wanted: dict[str, Any]) -> None:
        self.reader = person
        for path in wanted:
            self.lookup(MISSING, path)  # an unknown path fails before the view is asked for
        view = await self.view_of(person)
        wrong = []
        for path, expected in wanted.items():
            found, spec = self.lookup(view, path)
            if not matches(self.expectation(expected, spec), found):
                wrong.append(f"{path}: expected {short(expected, 60)}, found {short(found, 60)}")
        if wrong:
            raise Failed("; ".join(wrong[:3]))

    async def nowhere(self, person: str, unwanted: list[Any]) -> None:
        reply = await self.refresh(person)
        if reply.status != 200 and reply.body.get("error") != "not_member":
            raise Failed(f"expected a view or not_member, found {reply.status} {short(reply.body)}")
        unwanted = [self.value(person, x) if isinstance(x, str) and TURN.match(x) else x for x in unwanted]
        present: list[Any] = []

        def walk(node: Any) -> None:
            if isinstance(node, dict):
                present.extend(node)
                for item in node.values():
                    walk(item)
            elif isinstance(node, list):
                for item in node:
                    walk(item)
            else:
                present.append(node)

        walk(reply.body)
        if found := [x for x in unwanted if any(equal(x, y) for y in present)]:
            raise Failed(f"expected nowhere in the view, found {short(found)}")

    # play

    async def play_until(self, written: str) -> None:
        found = re.match(r"^(\w{3})(?:\+(\d+))?$", written)
        if not found or found[1] not in DAYS:
            raise ScenarioError(f"unknown day {written!r}")
        last = day_of(found[1], found[2])
        day = (self.time - timedelta(hours=4)).date()
        while day <= last:
            evening = datetime(day.year, day.month, day.day, 19)
            if evening > self.time:
                await self.set_time(evening)
            for person in self.members:
                for turn in (await self.view_of(person))["turns"]:
                    if turn["state"] == "today" and turn["mine"]:
                        reply = await self.driver.command(person, "markDone", {"turn": turn["id"]})
                        self.succeeded(person, "markDone", reply)
            if self.members:
                left = [
                    t["id"] for t in (await self.view_of(self.members[0]))["turns"] if t["state"] == "today"
                ]
                if left:
                    raise Failed(f"expected every turn of today to be done, found {short(left)}")
            day += timedelta(days=1)
        await self.set_time(datetime(day.year, day.month, day.day, 3, 59))


def steps_of(scenario: dict[str, Any], starts: dict[str, Any]) -> list[dict[str, Any]]:
    """The steps of the named start, with what it builds on, then those of the scenario."""
    return start_steps(scenario.get("start"), starts) + scenario["steps"]


def start_steps(name: str | None, starts: dict[str, Any]) -> list[dict[str, Any]]:
    if name not in starts:
        raise ScenarioError(f"unknown start {name}")
    before = start_steps(starts[name]["from"], starts) if starts[name].get("from") else []
    return before + starts[name]["steps"]

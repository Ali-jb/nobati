"""Plays API scenarios against the app: in this process, or as a real server where a raw step needs one."""

import asyncio
import json
import os
import socket
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any

import httpx

import database
from driver import Failed, Names, Reply
from engine import MISSING, Engine, matches, short, start_steps
from nobati.shell.http import create_app
from nobati.shell.settings import Settings

SERVER = Path(__file__).resolve().parents[1] / "server"
URL = "http://localhost:8000"


def raw_steps(scenario: dict[str, Any]) -> list[dict[str, Any]]:
    return [s["raw"] for s in scenario["steps"] if "raw" in s]


def needs_db(scenario: dict[str, Any]) -> bool:
    """Stopping the database, or a restart that the data must survive, needs MongoDB."""
    return any(
        "database" in r or r.get("restart") == "everything" or (r.get("restart") and r.get("test_mode", True))
        for r in raw_steps(scenario)
    )


class ApiDriver:
    own_steps = frozenset({"raw"})

    def __init__(self, scenario: dict[str, Any], starts: dict[str, Any], contract: dict[str, Any]):
        self.scenario, self.starts, self.contract = scenario, starts, contract
        self.real = any("log" in r or "restart" in r for r in raw_steps(scenario))
        self.mongo = ""
        self.clients: dict[str, httpx.AsyncClient] = {}
        self.transport: httpx.AsyncBaseTransport | None = None
        self.process: subprocess.Popen[bytes] | None = None
        self.logs: Any = None
        self.url = URL
        self.now = ""

    async def start(self) -> None:
        self.mongo = database.fresh()
        if self.real:
            with socket.socket() as s:
                s.bind(("127.0.0.1", 0))
                self.url = f"http://127.0.0.1:{s.getsockname()[1]}"
            self.logs = tempfile.NamedTemporaryFile(prefix="nobati-log-")  # noqa: SIM115
            self.transport = httpx.AsyncHTTPTransport()
            await self.serve(test_mode=True)
        else:
            app = create_app(Settings(test_mode=True, mongo_url=self.mongo))
            self.lifespan = app.router.lifespan_context(app)
            await self.lifespan.__aenter__()
            self.transport = httpx.ASGITransport(app=app, raise_app_exceptions=False)

    async def serve(self, test_mode: bool) -> None:
        env = {**os.environ, "PYTHONPATH": str(SERVER), "PUBLIC_URL": self.url, "MONGO_URL": self.mongo}
        env["TEST_MODE"] = "on" if test_mode else "off"
        port = self.url.rsplit(":", 1)[1]
        command = [sys.executable, "-B", "-m", "uvicorn", "nobati.main:app", "--port", port]
        with open(self.logs.name, "ab") as out:
            self.process = subprocess.Popen(command, env=env, stdout=out, stderr=out)
        end = time.monotonic() + 10
        async with httpx.AsyncClient() as client:
            while time.monotonic() < end and self.process.poll() is None:
                try:
                    if (await client.get(f"{self.url}/api/health")).status_code == 200:
                        return
                except httpx.HTTPError:
                    pass
                await asyncio.sleep(0.05)
        said = Path(self.logs.name).read_text(errors="replace").strip().splitlines()
        raise Failed(f"expected the server to start, found: {said[-1] if said else 'no answer'}")

    def kill(self) -> None:
        if self.process:
            self.process.kill()
            self.process.wait()
            self.process = None

    async def stop(self) -> None:
        for client in self.clients.values():
            await client.aclose()
        if self.real:
            self.kill()
            if self.logs:
                self.logs.close()
        elif self.transport:
            await self.lifespan.__aexit__(None, None, None)

    def client(self, person: str) -> httpx.AsyncClient:
        if person not in self.clients:
            self.clients[person] = httpx.AsyncClient(transport=self.transport, base_url=self.url)
        return self.clients[person]

    async def send(self, person: str, method: str, path: str, **more: Any) -> Reply:
        try:
            answer = await self.client(person).request(method, path, **more)
        except httpx.HTTPError as error:
            raise Failed(f"expected an answer from {path}, found {type(error).__name__}") from error
        try:
            body = answer.json()
        except ValueError:
            body = None
        return Reply(answer.status_code, body if isinstance(body, dict) else {"text": answer.text[:200]})

    async def clock(self, now: str) -> None:
        self.now = now
        reply = await self.command("", "testClock", {"now": now})
        if reply.status != 200:
            raise Failed(f"expected testClock to succeed, found {reply.status} {short(reply.body)}")

    async def command(self, person: str, name: str, data: dict[str, Any]) -> Reply:
        return await self.send(person, "POST", f"/api/{name}", json=data)

    async def view(self, person: str) -> Reply:
        return await self.send(person, "GET", "/api/view")

    # raw steps: the shapes are described at the top of quality.yaml

    async def play(self, step: dict[str, Any], names: Names) -> None:
        raw = step["raw"]
        if "restart" in raw:
            self.kill()
            if raw["restart"] == "everything":
                database.pause()
                database.resume()
            test_mode = raw.get("test_mode", True)
            await self.serve(test_mode)
            if test_mode:  # the clock was in the old process
                await self.clock(self.now)
        elif "database" in raw:
            await asyncio.to_thread(database.pause if raw["database"] == "stop" else database.resume)
        elif "log" in raw:
            self.read_log(raw["log"]["lacks"], names)
        elif "path" in raw:
            await self.request(step.get("as"), raw, names)
        else:
            raise Failed(f"expected a raw step this runner knows, found {sorted(raw)}")

    def text(self, written: Any, names: Names) -> str:
        if isinstance(written, dict) and "secret" in written:
            cookies = sorted((c.value or "" for c in self.client(written["secret"]).cookies.jar), key=len)
            if not cookies or not cookies[-1]:
                raise Failed(f"expected a cookie for {written['secret']}, found none")
            return cookies[-1]  # the longest one is the secret
        if isinstance(written, dict) and "code" in written:
            return str(names.value(written["code"], "house.invite_code"))
        return str(written)

    def read_log(self, lacks: list[Any], names: Names) -> None:
        log = Path(self.logs.name).read_text(errors="replace")
        for written in lacks:
            text = self.text(written, names)
            if text in log or json.dumps(text)[1:-1] in log:
                raise Failed(f"expected the log to lack {short(written)}, found it")

    async def houses(self, count: int, person: str, names: Names) -> list[ApiDriver]:
        houses = []
        for _ in range(count):
            house = ApiDriver(self.scenario, self.starts, self.contract)
            house.url, house.transport = self.url, self.transport
            engine = Engine(house, self.contract)
            await engine.run(start_steps(self.scenario["start"], self.starts))
            houses.append(house)
        return houses

    async def request(self, person: str | None, raw: dict[str, Any], names: Names) -> None:
        method, path = raw.get("method", "GET"), raw["path"]
        expect = raw.get("expect", {})
        houses = await self.houses(raw["houses"], person or "", names) if "houses" in raw else [self]
        times: list[float] = []

        async def one_house(house: ApiDriver) -> None:
            more: dict[str, Any] = {"headers": dict(raw.get("headers", {}))}
            body = raw.get("body")
            if isinstance(body, str):
                more["content"] = body.encode()
                more["headers"].setdefault("content-type", "application/json")
            elif body is not None:
                speaker = names
                if house is not self:  # ids are those of this house
                    speaker = Engine(house, self.contract)
                    await speaker.refresh(person or "sara")
                more["json"] = {k: speaker.value(person or "sara", v) for k, v in body.items()}
            for _ in range(raw.get("repeat", 1)):
                client = house.client(person) if person else None
                alone = client or httpx.AsyncClient(transport=self.transport, base_url=self.url)
                started = time.perf_counter()
                try:
                    answer = await alone.request(method, path, **more)
                except httpx.HTTPError as error:
                    raise Failed(f"expected an answer, found {type(error).__name__}") from error
                times.append((time.perf_counter() - started) * 1000)
                self.judge(answer, expect, names, person)

        await asyncio.gather(*(one_house(h) for h in houses))
        if "ms" in expect:
            share = 100 * sum(t <= expect["ms"] for t in times) / len(times)
            if share < expect.get("share", 100):
                raise Failed(
                    f"expected {expect.get('share', 100)}% within {expect['ms']} ms, found {share:.0f}%"
                )

    def judge(self, answer: httpx.Response, expect: dict[str, Any], names: Names, person: str | None) -> None:
        if "status" in expect and answer.status_code != expect["status"]:
            raise Failed(f"expected status {expect['status']}, found {answer.status_code} {answer.text[:80]}")
        for name, wanted in expect.get("headers", {}).items():
            found = answer.headers.get(name, MISSING)
            if not matches(wanted, found):
                raise Failed(f"expected header {name} {short(wanted)}, found {short(found)}")
        for path, wanted in expect.get("body", {}).items():
            try:
                found = answer.json()
            except ValueError:
                raise Failed(f"expected a JSON answer, found {answer.text[:80]}") from None
            for part in path.split("."):
                found = found[part] if isinstance(found, dict) and part in found else MISSING
            if not matches(wanted, found):
                raise Failed(f"expected {path} {short(wanted)}, found {short(found)}")
        for written in expect.get("lacks", []):
            if self.text(written, names) in answer.text:
                raise Failed(f"expected the answer to lack {short(written)}, found it")

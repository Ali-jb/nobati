"""What scenarios cannot show about the core: many tries at once, data of a newer version, the cookie."""
# ruff: noqa: E402

import asyncio
import sys
from collections import Counter
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parents[1] / "server")]

import httpx

from nobati.core import House
from nobati.modules.house.model import HousePart, Member
from nobati.shell import http, modules
from nobati.shell.settings import Settings
from nobati.shell.storage import Memory


def create(house: House, _me: str, data: dict, now) -> dict:
    here = house[HousePart]
    here.name, here.invite = data["house"], "right"
    here.members.append(Member(id=now.new_id(), name=data["name"], colour="teal"))
    return {"me": here.members[0].id}


def edit(house: House, _me: str, data: dict, _now) -> None:
    house[HousePart].name = data.get("house", house[HousePart].name)


class SlowMemory(Memory):
    async def find(self, key, value):
        await asyncio.sleep(0.002)  # like a database, so that requests really overlap
        return await super().find(key, value)


async def main() -> None:
    modules.COMMANDS = {"createHouse": create, "editHouse": edit, "previewInvite": lambda *_: {"people": 1}}
    modules.PARTS = [HousePart]
    storage = SlowMemory()
    http.Memory = lambda: storage
    app = http.create_app(Settings(test_mode=True))
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app), base_url="http://test") as browser:

        async def post(command: str, /, **data) -> httpx.Response:
            return await browser.post(f"/api/{command}", json=data)

        # Errors come in the order of BASE-7, and texts are cleaned before anything is looked up.
        assert (await post("createHouse", house=" ي  ك ", name="سارا")).status_code == 200
        assert next(iter(storage.houses.values()))["house"]["name"] == "ی ک"
        for data in (
            {"house": "x", "name": " "},
            {"house": "x", "name": "\u200c"},
            {"house": "x" * 31, "name": "y"},
        ):
            assert (await post("createHouse", **data)).json() == {"error": "bad_input"}
        assert (await post("previewInvite", code=" Right ")).status_code == 200

        # A view renews the cookie, but not every few seconds.
        secret = browser.cookies["device"]
        browser.cookies.delete("renewed")
        renewed = await browser.get("/api/view")
        assert secret in renewed.headers.get("set-cookie", ""), "the cookie was not renewed"
        assert "set-cookie" not in (await browser.get("/api/view")).headers

        # Data that this version does not know survives a change.
        document = next(iter(storage.houses.values()))
        document["future"], document["house"]["later"], document["house"]["members"][0]["mood"] = (
            {"a": 1},
            2,
            "good",
        )
        assert (await post("editHouse", house="x")).status_code == 200
        document = next(iter(storage.houses.values()))
        assert document["future"] == {"a": 1} and document["house"]["later"] == 2
        assert document["house"]["members"][0]["mood"] == "good" and document["house"]["name"] == "x"

        # Of 200 wrong codes at the same moment, only ten are looked up (QUAL-8).
        answers = Counter(
            r.status_code
            for r in await asyncio.gather(*(post("previewInvite", code="no") for _ in range(200)))
        )
        assert answers == {404: 10, 429: 190}, answers
        assert (await post("previewInvite", code="right")).status_code == 429

        # Forty changes at the same moment are all saved, one after another (BASE-5).
        version = next(iter(storage.houses.values()))["version"]
        changes = await asyncio.gather(*(post("editHouse", house=f"h{i}") for i in range(40)))
        saved = sum(r.status_code == 200 for r in changes)
        assert saved == 40 and next(iter(storage.houses.values()))["version"] == version + 40, saved
    print("core selftest ok")


asyncio.run(main())

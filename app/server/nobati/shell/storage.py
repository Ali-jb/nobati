"""Where houses are kept. One document per house, so a command is saved completely or not at all (BASE-4)."""

import copy
from datetime import datetime, timedelta
from typing import Any, Protocol

from pymongo import AsyncMongoClient, ReturnDocument
from pymongo.errors import PyMongoError

from ..core.time import TEHRAN

type Document = dict[str, Any]

# How a house can be found without its id. The values are places in the document.
KEYS = {"invite": "house.invite", "device": "house.devices.hash", "move_code": "house.move_codes.hash"}
KEPT_TRIES = 10


class Storage(Protocol):
    async def ready(self) -> bool: ...
    async def find(self, key: str, value: str) -> Document | None: ...
    async def add(self, document: Document) -> None: ...
    async def save(self, document: Document) -> bool:
        """Saves only if nobody saved this house since it was read. Raises its version by 1."""
        ...

    async def delete(self, document: Document) -> bool: ...
    async def wrong_tries(self, address: str) -> list[datetime]: ...
    async def add_wrong_try(self, address: str, at: datetime) -> None: ...


class Memory:
    """For tests. Behaves like Mongo, including the version check."""

    def __init__(self) -> None:
        self.houses: dict[str, Document] = {}
        self.tries: dict[str, list[datetime]] = {}

    async def ready(self) -> bool:
        return True

    async def find(self, key: str, value: str) -> Document | None:
        for document in self.houses.values():
            if value in _values(document, KEYS[key].split(".")):
                return copy.deepcopy(document)
        return None

    async def add(self, document: Document) -> None:
        self.houses[document["_id"]] = copy.deepcopy(document)

    async def save(self, document: Document) -> bool:
        if not self._is_current(document):
            return False
        document["version"] += 1
        self.houses[document["_id"]] = copy.deepcopy(document)
        return True

    async def delete(self, document: Document) -> bool:
        if not self._is_current(document):
            return False
        del self.houses[document["_id"]]
        return True

    async def wrong_tries(self, address: str) -> list[datetime]:
        return list(self.tries.get(address, []))

    async def add_wrong_try(self, address: str, at: datetime) -> None:
        self.tries[address] = [*self.tries.get(address, []), at][-KEPT_TRIES:]

    def _is_current(self, document: Document) -> bool:
        stored = self.houses.get(document["_id"])
        return stored is not None and stored["version"] == document["version"]


def _values(node: Any, path: list[str]) -> list[Any]:
    if isinstance(node, list):
        return [v for item in node for v in _values(item, path)]
    if not path:
        return [node]
    return _values(node[path[0]], path[1:]) if isinstance(node, dict) and path[0] in node else []


class Mongo:
    def __init__(self, url: str) -> None:
        self.client: AsyncMongoClient[Document] = AsyncMongoClient(url, serverSelectionTimeoutMS=3000)
        database = self.client.get_default_database("nobati")
        self.houses, self.tries = database["houses"], database["tries"]
        self.has_indexes = False

    async def ready(self) -> bool:
        try:
            await self.client.admin.command("ping")
            if not self.has_indexes:
                for place in KEYS.values():
                    await self.houses.create_index(place)
                await self.houses.create_index("expires", expireAfterSeconds=0)
                await self.tries.create_index("expires", expireAfterSeconds=0)
                self.has_indexes = True
            return True
        except PyMongoError:
            return False

    async def find(self, key: str, value: str) -> Document | None:
        return await self.houses.find_one({KEYS[key]: value})

    async def add(self, document: Document) -> None:
        await self.houses.insert_one(document)

    async def save(self, document: Document) -> bool:
        current = {"_id": document["_id"], "version": document["version"]}
        result = await self.houses.replace_one(current, {**document, "version": document["version"] + 1})
        return result.matched_count == 1

    async def delete(self, document: Document) -> bool:
        result = await self.houses.delete_one({"_id": document["_id"], "version": document["version"]})
        return result.deleted_count == 1

    async def wrong_tries(self, address: str) -> list[datetime]:
        found = await self.tries.find_one({"_id": address})
        return found["at"] if found else []

    async def add_wrong_try(self, address: str, at: datetime) -> None:
        await self.tries.find_one_and_update(
            {"_id": address},
            {
                "$push": {"at": {"$each": [at], "$slice": -KEPT_TRIES}},
                "$set": {"expires": at - TEHRAN + timedelta(hours=1)},  # Mongo compares with UTC
            },
            upsert=True,
            return_document=ReturnDocument.AFTER,
        )

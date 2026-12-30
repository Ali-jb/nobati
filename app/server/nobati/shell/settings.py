"""Settings from the environment. They are explained in docs/engineering/deployment.md."""

import os
from collections.abc import Mapping
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    public_url: str = "http://localhost:8000"
    mongo_url: str = ""  # empty: keep everything in memory, for tests only
    client_ip_header: str = ""
    test_mode: bool = False
    web_dir: str = ""  # the built screens; empty: serve only the API

    @classmethod
    def from_env(cls, env: Mapping[str, str] = os.environ) -> Settings:
        return cls(
            public_url=env.get("PUBLIC_URL", cls.public_url).rstrip("/"),
            mongo_url=env.get("MONGO_URL", ""),
            client_ip_header=env.get("CLIENT_IP_HEADER", ""),
            test_mode=env.get("TEST_MODE", "off") == "on",
            web_dir=env.get("WEB_DIR", ""),
        )

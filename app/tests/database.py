"""A throwaway MongoDB in Docker for the db layer. Its data goes away with it."""

import os
import socket
import subprocess
import time
from pathlib import Path
from typing import Any

from pymongo import MongoClient

NAME = "nobati-check-mongo"
PLACE = "NOBATI_CHECK_MONGO"  # set while the db layer runs, and inherited by its workers
MEMORY = "GLIBC_TUNABLES=glibc.pthread.rseq=1"  # MongoDB 8.0 crashes on new Linux kernels without this


class NoDatabase(Exception):
    pass


def docker(*args: str) -> str:
    try:
        done = subprocess.run(["docker", *args], capture_output=True, text=True, timeout=60)
    except (FileNotFoundError, subprocess.TimeoutExpired) as error:
        raise NoDatabase(f"docker did not answer: {type(error).__name__}") from error
    if done.returncode:
        raise NoDatabase((done.stderr or done.stdout).strip()[:300])
    return done.stdout.strip()


def _registry() -> str:
    """The same setting as compose.yaml, so that a mirror is used here too."""
    env = Path(__file__).resolve().parents[2] / ".env"
    lines = env.read_text().splitlines() if env.exists() else []
    found = [line.split("=", 1)[1].strip() for line in lines if line.startswith("IMAGE_REGISTRY=")]
    return os.environ.get("IMAGE_REGISTRY") or (found[-1] if found else "docker.io/library")


def wait() -> None:
    port = int(os.environ[PLACE].rsplit(":", 1)[1])
    end = time.monotonic() + 30
    while time.monotonic() < end:
        with socket.socket() as s:
            s.settimeout(1)
            if s.connect_ex(("127.0.0.1", port)) == 0:
                ready = subprocess.run(
                    ["docker", "exec", NAME, "mongosh", "--quiet", "--eval", "db.runCommand('ping').ok"],
                    capture_output=True,
                    text=True,
                )
                if ready.stdout.strip() == "1":
                    return
        time.sleep(0.2)
    raise NoDatabase("MongoDB did not start within 30 s")


def start() -> None:
    subprocess.run(["docker", "rm", "-fv", NAME], capture_output=True)  # left over from a stopped check
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]  # fixed, so it stays the same when a scenario stops and starts it
    image = f"{_registry()}/mongo:6.0"  # the version that runs on Darkube
    ports = f"127.0.0.1:{port}:27017"
    files = "nofile=64000:64000"  # what MongoDB recommends
    docker("run", "-d", "--name", NAME, "-p", ports, "-e", MEMORY, "--ulimit", files, image, "--quiet")
    os.environ[PLACE] = f"mongodb://127.0.0.1:{port}"
    wait()


def remove() -> None:
    os.environ.pop(PLACE, None)
    subprocess.run(["docker", "rm", "-fv", NAME], capture_output=True)


def fresh() -> str:
    """The address of an empty database, one for each worker process. Without the db layer it is empty text,
    and houses are kept in memory."""
    place = os.environ.get(PLACE)
    if not place:
        return ""
    name = f"check_{os.getpid()}"
    with MongoClient[dict[str, Any]](place) as client:
        for collection in client[name].list_collection_names():
            client[name][collection].delete_many({})
    return f"{place}/{name}"


def pause() -> None:
    docker("stop", "-t", "10", NAME)


def resume() -> None:
    docker("start", NAME)
    wait()

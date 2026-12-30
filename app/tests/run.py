"""The layers of docs/engineering/testing.md. Started by ./check with the Python of app/.venv."""

import asyncio
import contextlib
import fcntl
import io
import os
import subprocess
import sys
import time
import traceback
from collections import Counter
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path
from typing import Any

TESTS = Path(__file__).resolve().parent
APP = TESTS.parent
ROOT = APP.parent
sys.path[:0] = [str(TESTS), str(APP / "server")]

import yaml  # noqa: E402

from driver import Failed  # noqa: E402
from engine import Engine, ScenarioError, steps_of  # noqa: E402

SPECS = ROOT / "specs"
LOG = ROOT / ".check" / "last.log"
LIMITS = {"specs": 1, "code": 10, "split": 1, "api": 20, "db": 60, "screens": 90}
USAGE = "usage: ./check [specs|code|split|db|screens|all|<area>|<scenario ID>|red <area|all>]"


def load(name: str) -> dict[str, Any]:
    return yaml.safe_load((SPECS / name).read_text(encoding="utf-8"))


def scenarios() -> list[dict[str, Any]]:
    """Every scenario and vector, each with its area and its layer."""
    found = []
    for path in sorted((SPECS / "scenarios").glob("*.yaml")):
        if path.name == "starts.yaml":
            continue
        data = load(f"scenarios/{path.name}")
        layer = "split" if "vectors" in data else "screens" if path.name.startswith("screens") else "api"
        for item in data.get("vectors") or data.get("scenarios") or []:
            found.append({**item, "area": data["area"], "layer": layer})
    return found


def play(item: dict[str, Any]) -> dict[str, Any]:
    """One scenario or vector. Runs in a worker process."""
    result = {"id": item["id"], "covers": item.get("covers", []), "steps": [], "step": "", "error": None}
    said = io.StringIO()  # what the app prints goes to the log, not to the screen
    try:
        with contextlib.redirect_stdout(said), contextlib.redirect_stderr(said):
            if item["layer"] == "split":
                import vectors

                result["step"], result["error"] = "split the vector", vectors.play(item)
            else:
                asyncio.run(asyncio.wait_for(play_scenario(item, result), 120))
    except TimeoutError:
        result["error"] = "expected the scenario to end within 120 s, found it still running"
    except Exception as error:
        where = traceback.extract_tb(error.__traceback__)[-1]
        result["error"] = f"{type(error).__name__}: {error} ({Path(where.filename).name}:{where.lineno})"
    result["said"] = said.getvalue()
    return result


async def play_scenario(item: dict[str, Any], result: dict[str, Any]) -> None:
    starts = load("scenarios/starts.yaml")["starts"]
    contract = load("api.yaml")
    if item["layer"] == "screens":
        from browser import BrowserDriver  # pyright: ignore[reportMissingImports]

        driver: Any = BrowserDriver()
    else:
        from api import ApiDriver

        driver = ApiDriver(item, starts, contract)
    engine = Engine(driver, contract, result["steps"])
    try:
        await driver.start()
        await engine.run(steps_of(item, starts))
    except Failed as failure:
        result["error"] = str(failure)
    except ScenarioError as problem:
        result["error"] = f"bad scenario: {problem}"
    finally:
        result["step"] = engine.step
        await driver.stop()


def measures_time(item: dict[str, Any]) -> bool:
    """It says within how many milliseconds an answer comes, so nothing else may run next to it."""
    return any("ms" in step.get("raw", {}).get("expect", {}) for step in item.get("steps", []))


def play_all(items: list[dict[str, Any]]) -> list[dict[str, Any]]:
    alone = [i for i in items if measures_time(i)] if len(items) > 1 else items
    together = [i for i in items if i not in alone]
    results = []
    if together:
        with ProcessPoolExecutor(min(6, len(together), os.cpu_count() or 1)) as pool:
            results = list(pool.map(play, together))
    results += [play(i) for i in alone]
    for r in results:
        if r["said"]:
            log(f"== {r['id']} printed\n{r['said'].rstrip()}")
    return results


def report(result: dict[str, Any]) -> str:
    """At most 8 lines: scenario and rules, step, expected and found."""
    lines = [
        f"{result['id']}  rules {', '.join(result['covers'])}",
        f"  step: {result['step'][:150]}",
        f"  {result['error'][:300]}",
    ]
    return "\n".join(lines[:8])


def log(text: str) -> None:
    with LOG.open("a", encoding="utf-8") as out:
        out.write(text + "\n")


def timed(layer: str, started: float) -> str:
    seconds = time.monotonic() - started
    over = f" (over the {LIMITS[layer]} s limit)" if seconds > LIMITS.get(layer, 1e9) else ""
    return f"{seconds:.0f} s{over}"


class Stop(Exception):
    """A layer failed; what to print is the message."""


def specs() -> str:
    done = subprocess.run([sys.executable, "-B", str(SPECS / "check.py")], capture_output=True, text=True)
    if done.returncode:
        raise Stop((done.stdout + done.stderr).strip())
    return done.stdout.strip()


def code() -> str:
    started = time.monotonic()
    bin_ = APP / ".venv" / "bin"
    commands = {
        "ruff check": [bin_ / "ruff", "check", "."],
        "ruff format": [bin_ / "ruff", "format", "--check", "."],
        "pyright": [bin_ / "pyright"],
        "lint-imports": [bin_ / "lint-imports"],
        "selftest": [bin_ / "python", "-B", TESTS / "selftest.py"],
        "core": [bin_ / "python", "-B", TESTS / "core_selftest.py"],
        "web": ["npm", "run", "--silent", "check", "--prefix", "web"],
    }
    env = {**os.environ, "PYTHONPATH": str(APP / "server"), "PYTHONDONTWRITEBYTECODE": "1"}

    def one(name: str) -> tuple[str, int, str]:
        try:
            done = subprocess.run(commands[name], cwd=APP, env=env, capture_output=True, text=True)
        except FileNotFoundError:
            return name, 1, "missing: run ./setup"
        return name, done.returncode, (done.stdout + done.stderr).strip()

    with ThreadPoolExecutor(len(commands)) as pool:
        results = list(pool.map(one, commands))
    failed = [(name, out) for name, status, out in results if status]
    if failed:
        for name, out in failed:
            log(f"== {name}\n{out}")
        shown = [f"{name} failed\n" + "\n".join(out.splitlines()[:7]) for name, out in failed[:5]]
        raise Stop("code: failed\n" + "\n".join(shown))
    return f"code ok, {timed('code', started)}"


def run(layer: str, items: list[dict[str, Any]]) -> str:
    started = time.monotonic()
    skipped = []
    if layer == "api":
        from api import needs_db

        skipped = [i for i in items if needs_db(i)]
    results = play_all([i for i in items if i not in skipped])
    if len(results) + len(skipped) != len(items):
        raise Stop(f"{layer}: {len(items)} in the files, but {len(results)} played")
    failed = [r for r in results if r["error"]]
    db = f", {len(skipped)} need db" if skipped else ""
    what = "vectors" if layer == "split" else "scenarios"
    for r in failed:
        log(report(r))
    if failed:
        head = f"{layer}: {len(failed)} of {len(results)} {what} failed{db}, all in .check/last.log"
        raise Stop("\n".join([head, *map(report, failed[:5])]))
    return f"{layer} ok: {len(results)} {what}{db}, {timed(layer, started)}"


def db(items: list[dict[str, Any]]) -> str:
    """The API scenarios on real MongoDB. Those that stop the database run last, alone."""
    import database
    from api import needs_db

    started = time.monotonic()
    chosen = [i for i in items if i["layer"] == "api"]
    try:
        database.start()
        results = play_all([i for i in chosen if not needs_db(i)])
        results += [r for i in chosen if needs_db(i) for r in play_all([i])]
    except database.NoDatabase as problem:
        raise Stop(f"db: {problem}") from problem
    finally:
        database.remove()
    failed = [r for r in results if r["error"]]
    for r in failed:
        log(report(r))
    if failed or len(results) != len(chosen):
        played = f"{len(failed)} of {len(chosen)} scenarios failed, {len(results)} played"
        head = f"db: {played}, all in .check/last.log"
        raise Stop("\n".join([head, *map(report, failed[:5])]))
    return f"db ok: {len(results)} scenarios, {timed('db', started)}"


def build_screens() -> None:
    """The browser plays the built screens, so they must never be older than what they are built from."""
    web, built = APP / "web", APP / "web" / "dist" / "index.html"
    folders = [web / "src", web / "public", web / "scripts", ROOT / "docs" / "design"]
    sources = [p for folder in folders for p in folder.rglob("*") if p.is_file()]
    sources += [*web.glob("*.*"), SPECS / "api.yaml", SPECS / "copy.fa.yaml"]
    with (LOG.parent / "build.lock").open("w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)  # two checks at the same time build once
        generated = web / "src" / "gen"  # written by the build itself
        newest = max(p.stat().st_mtime for p in sources if generated not in p.parents)
        if built.exists() and built.stat().st_mtime > newest:
            return
        done = subprocess.run(["npm", "run", "--silent", "build"], cwd=web, capture_output=True, text=True)
        if done.returncode:
            said = (done.stdout + done.stderr).splitlines()
            raise Stop("\n".join(["screens: the build failed", *said[-7:]]))


def screens(items: list[dict[str, Any]]) -> str:
    build_screens()
    return run("screens", [i for i in items if i["layer"] == "screens"])


def red(area: str, items: list[dict[str, Any]]) -> str:
    """Passes only when every scenario of the area fails."""
    chosen = [i for i in items if i["layer"] != "screens" and (area == "all" and i["layer"] == "api")]
    chosen = chosen or [i for i in items if i["area"] in (area, f"{area}-vectors")]
    if not chosen:
        raise Stop(f"red: no area {area}")
    from api import needs_db

    started = time.monotonic()
    skipped = [i for i in chosen if i["layer"] == "api" and needs_db(i)]
    results = play_all([i for i in chosen if i not in skipped])
    if len(results) + len(skipped) != len(chosen):
        raise Stop(f"red: {len(chosen)} in the files, but {len(results)} played")
    passed = [r["id"] for r in results if not r["error"]]
    bad = [r for r in results if r["error"] and r["error"].startswith("bad scenario")]
    reasons = Counter("not_built" if "not_built" in r["error"] else "other" for r in results if r["error"])
    for r in results:
        if r["error"]:
            log(report(r))
    summary = (
        f"{len(results)} played, {reasons['not_built']} fail with not_built, {reasons['other']} for "
        f"another reason, {len(skipped)} need db, {time.monotonic() - started:.0f} s"
    )
    if passed or bad:
        head = f"red {area}: {summary}"
        lines = [f"pass although they must fail: {', '.join(passed)}"] if passed else []
        raise Stop("\n".join([head, *lines, *map(report, bad[:5])]))
    return f"red ok: {summary}"


def one(item: dict[str, Any]) -> str:
    if item["layer"] == "api":
        from api import needs_db

        if needs_db(item):
            return f"{item['id']}: needs MongoDB, played only by ./check db"
    if item["layer"] == "screens":
        build_screens()
    [result] = play_all([item])
    lines = [f"  {s}" for s in result["steps"]]
    if result["error"]:
        raise Stop("\n".join([*lines, report(result)]))
    return "\n".join([*lines, f"{item['id']} ok"])


def main(args: list[str]) -> str:
    items = scenarios()
    counted = subprocess.run(
        [sys.executable, "-B", str(SPECS / "check.py"), "--count"], capture_output=True, text=True
    ).stdout.strip()
    if counted != str(len(items)):
        specs()
        raise Stop(f"the files hold {counted} scenarios, the runner found {len(items)}")
    of = {layer: [i for i in items if i["layer"] == layer] for layer in ("api", "split", "screens")}
    what = args[0] if args else ""
    if what == "red" and len(args) == 2:
        return red(args[1], items)
    if len(args) > 1:
        raise Stop(USAGE)
    if what in ("", "all"):
        done = [specs().split(":")[0], code(), run("split", of["split"]), run("api", of["api"])]
        if what == "all":
            done += [db(items), screens(items)]
        return "; ".join(done)
    if what == "code":
        return code()
    if what == "db":
        return db(items)
    if what == "screens":
        specs()
        return screens(items)
    if what == "split":
        area = [i for i in of["api"] if i["area"] == "split"]
        return f"{run('split', of['split'])}; {run('api', area)}"
    if item := next((i for i in items if i["id"] == what), None):
        return one(item)
    if area := [i for i in of["api"] if i["area"] == what]:
        specs()
        return run("api", area)
    if area := [i for i in of["screens"] if i["area"] == what]:
        return screens(area)
    raise Stop(USAGE)


if __name__ == "__main__":
    LOG.parent.mkdir(exist_ok=True)
    LOG.write_text("")
    try:
        print(main(sys.argv[1:]))
    except Stop as stop:
        log(str(stop))
        print(stop)
        sys.exit(1)

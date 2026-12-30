"""Plays screen scenarios in a real browser. The format is in specs/scenarios/README.md.

What a screen must offer to be found:
- panels are dialogs (<dialog> or role=dialog); while one is open, only it counts
- the part about a chore, person, turn or room item carries data-about="<id>" (item key for items)
- a part found by its heading or label is a group, section, fieldset, list or dialog
- controls, fields and sliders (<input type=range>) have accessible names
"""

import asyncio
import atexit
import functools
import json
import os
import socket
import threading
from collections import defaultdict
from collections.abc import Awaitable, Callable, Coroutine
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from urllib.parse import urljoin

import uvicorn
import yaml
from playwright.async_api import Browser, BrowserContext, Page, Playwright, Request, async_playwright
from playwright.async_api import Error as PlaywrightError

from driver import Failed, Names, Reply

ROOT = Path(__file__).resolve().parents[2]
WEB_DIR = ROOT / "app" / "web" / "dist"
AXE = ROOT / "app" / "web" / "node_modules" / "axe-core" / "axe.min.js"
SHOTS = ROOT / ".check"
TIMEOUT = 10.0
MAX_DOWNLOAD = 500 * 1024

_DIGITS = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")
_MARKS = dict.fromkeys([0x061C, 0x200E, 0x200F, *range(0x2066, 0x206A)])


def _flatten(node: Any, prefix: str = "") -> dict[str, str]:
    if isinstance(node, dict):
        out: dict[str, str] = {}
        for key, value in node.items():
            out |= _flatten(value, f"{prefix}{key}.")
        return out
    return {prefix[:-1]: node} if isinstance(node, str) else {}


COPY = _flatten(yaml.safe_load((ROOT / "specs" / "copy.fa.yaml").read_text(encoding="utf-8")))


def norm(text: str) -> str:
    return " ".join(text.translate(_MARKS).split())


def text_of(spec: Any) -> str:
    """A key, {text: ...}, or {key: ..., values} into the words the screen must show."""
    if isinstance(spec, dict) and "text" in spec:
        return norm(str(spec["text"]))
    values = dict(spec) if isinstance(spec, dict) else {"key": spec}
    key = values.pop("key", None)
    if key not in COPY:
        raise Failed(f"unknown text key {key!r} in copy.fa.yaml")
    filled = {k: str(v).translate(_DIGITS) if isinstance(v, int) else v for k, v in values.items()}
    try:
        return norm(COPY[key].format_map(filled))
    except KeyError as missing:
        raise Failed(f"text {key} needs a value for {missing}") from None


# Everything that has to look at the page. One function, chosen by args.op.
PAGE_JS = r"""
(args) => {
  const norm = s => (s || '').replace(/[\u061C\u200E\u200F\u2066-\u2069]/g, '').replace(/\s+/g, ' ').trim();
  const vis = el => el.checkVisibility({checkVisibilityCSS: true}) &&
    [...el.getClientRects()].some(r => r.width > 0 && r.height > 0);
  const self = (el, sel) => [...(el.matches(sel) ? [el] : []), ...el.querySelectorAll(sel)];
  const byIds = el => (el.getAttribute('aria-labelledby') || '').split(/\s+/)
    .map(id => document.getElementById(id)).filter(Boolean).map(e => e.innerText || e.textContent).join(' ');
  const label = el => norm(byIds(el) || el.getAttribute('aria-label') || '');
  const name = el => label(el) ||
    norm([...(el.labels || [])].map(l => l.innerText).join(' ')) ||
    (el.matches('input[type=button],input[type=submit],input[type=reset]') ? norm(el.value) : '') ||
    norm(el.innerText) ||
    norm([...el.querySelectorAll('img[alt],svg title')]
      .map(i => i.getAttribute('alt') || i.textContent).join(' ')) ||
    norm(el.getAttribute('title'));
  const short = el => el.tagName.toLowerCase() + (el.id ? '#' + el.id : '') +
    (el.classList.length ? '.' + [...el.classList].join('.') : '') +
    (norm(el.innerText) ? ' "' + norm(el.innerText).slice(0, 25) + '"' : '');

  const dialogs = [...document.querySelectorAll('dialog[open],[role=dialog],[role=alertdialog]')].filter(vis);
  const root = dialogs.filter(d => d.matches(':modal')).pop() || dialogs.pop() || document.body;

  const scopes = () => {
    const w = args.within;
    if (!w) return [root];
    if (w.about !== undefined) {
      const all = self(root, '[data-about]').filter(e => e.dataset.about === w.about && vis(e));
      return all.filter(e => !all.some(o => o !== e && o.contains(e)));
    }
    const groups = self(root, 'section,article,fieldset,dialog,form,nav,aside,ul,ol,li,[role=group],' +
      '[role=region],[role=radiogroup],[role=dialog],[role=list],[role=listitem],[aria-label],[aria-labelledby]')
      .filter(e => e !== document.body && !e.matches('button,a,input,select,textarea') && vis(e));
    const names = e => [label(e), ...[...e.querySelectorAll('h1,h2,h3,h4,h5,h6,legend,[role=heading]')]
      .filter(vis).map(h => norm(h.innerText))];
    for (const match of [n => n === w.text, n => n.includes(w.text)]) {
      const found = groups.filter(e => names(e).some(match))
        .sort((a, b) => a.querySelectorAll('*').length - b.querySelectorAll('*').length);
      if (found.length) return [found[0]];
    }
    return [];
  };

  const CONTROLS = 'button,a[href],summary,option,input[type=button],input[type=submit],input[type=reset],' +
    'input[type=radio],input[type=checkbox],[role=button],[role=link],[role=tab],[role=radio],' +
    '[role=checkbox],[role=option],[role=switch]';
  const FIELDS = 'input:not([type=button],[type=submit],[type=reset],[type=radio],[type=checkbox],' +
    '[type=range],[type=hidden]),textarea,select,[contenteditable=true],[role=textbox]';
  const SLIDERS = 'input[type=range],[role=slider]';
  // What a finger would touch: a hidden radio or checkbox is touched through its label.
  const target = el => {
    if (el.tagName === 'OPTION') return el.closest('select');
    const r = el.getBoundingClientRect();
    if (vis(el) && r.width > 2 && r.height > 2 && getComputedStyle(el).opacity !== '0') return el;
    return [...(el.labels || [])].find(vis) || null;
  };
  const enabled = el => !el.matches(':disabled') && !el.closest('[aria-disabled="true"],[inert]');

  if (args.op === 'read') {
    const found = scopes();
    const texts = [];
    for (const s of found) {
      texts.push(norm(s.innerText));
      for (const el of self(s, '*')) {
        if (!vis(el)) continue;
        if (el.matches('input:not([type=password],[type=hidden],[type=radio],[type=checkbox]),textarea'))
          texts.push(norm(el.value));
        if (el.tagName === 'SELECT') texts.push(norm([...el.selectedOptions].map(o => o.text).join(' ')));
        for (const a of ['aria-label', 'alt', 'title', 'aria-valuetext'])
          if (el.hasAttribute(a)) texts.push(norm(el.getAttribute(a)));
        if (el.hasAttribute('aria-labelledby')) texts.push(norm(byIds(el)));
        if (el.tagName.toLowerCase() === 'svg')
          texts.push(norm([...el.querySelectorAll('title')].map(t => t.textContent).join(' ')));
      }
    }
    return {scope: found.length > 0, texts, shown: found.map(s => norm(s.innerText)).join(' | ')};
  }

  if (args.op === 'find') {
    const selector = {control: CONTROLS, field: FIELDS, slider: SLIDERS}[args.kind];
    const found = scopes();
    const shown = norm(root.innerText);
    if (!found.length) return {error: 'no such part', shown};
    const all = [...new Set(found.flatMap(s => self(s, selector)))].filter(target);
    const names = el => [name(el), args.kind === 'control' ? norm(el.innerText) : ''];
    let hits = all.filter(el => names(el).includes(args.text));
    if (!hits.length) hits = all.filter(el => names(el).some(n => n.includes(args.text)));
    if (!hits.length) return {error: 'no ' + args.kind, shown};
    if (hits.length > 1)
      return {shown,
        error: hits.length + ' ' + args.kind + 's match: ' + hits.slice(0, 3).map(short).join(', ')};
    return {el: hits[0], target: target(hits[0]), enabled: enabled(hits[0]), shown};
  }

  if (args.op === 'point') {
    const t = args.el;
    if (!t.isConnected) return {error: 'it went away'};
    t.scrollIntoView({block: 'center', inline: 'center', behavior: 'instant'});
    const r = t.getBoundingClientRect();
    const x = r.x + r.width / 2, y = r.y + r.height / 2;
    const hit = document.elementFromPoint(x, y);
    if (!hit || !(t.contains(hit) || [...(t.labels || [])].some(l => l.contains(hit))))
      return {error: 'covered by ' + (hit ? short(hit) : 'nothing')};
    return {x, y};
  }

  if (args.op === 'fits') {
    const width = args.width;
    const page = document.scrollingElement;
    if (page.scrollWidth > width + 1)
      return 'the page scrolls sideways (' + page.scrollWidth + ' > ' + width + ')';
    const clips = v => v === 'hidden' || v === 'clip';
    const hidden = e =>
      e.clientWidth <= 1 || e.clientHeight <= 1 || getComputedStyle(e).clipPath !== 'none';
    const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
    for (let node = walker.nextNode(); node; node = walker.nextNode()) {
      const el = node.parentElement;
      if (!norm(node.textContent) || !vis(el) || el.closest('option,svg')) continue;
      const range = document.createRange();
      range.selectNodeContents(node);
      const rects = [...range.getClientRects()].filter(r => r.width > 0);
      let sideScroll = false, skip = false, cut = false;
      for (let a = el; a && a !== document.documentElement; a = a.parentElement) {
        if (a.tagName !== 'BODY' && a.clientWidth > 0 && hidden(a)) { skip = true; break; }
        const s = getComputedStyle(a), box = a.getBoundingClientRect();
        if (/auto|scroll/.test(s.overflowX)) sideScroll = true;
        if (a === document.body) continue;
        const past = r => r.left < box.left - 2 || r.right > box.right + 2;
        if (clips(s.overflowX) && !sideScroll && rects.some(past))
          cut = true;
        const over = r => r.top < box.top - 4 || r.bottom > box.bottom + 4;
        if (clips(s.overflowY) && rects.some(over)) cut = true;
        if (/auto|scroll/.test(s.overflowY)) break;
      }
      if (skip) continue;
      if (cut) return 'text is cut off: ' + short(el);
      if (!sideScroll && rects.some(r => r.left < -1 || r.right > width + 1))
        return 'text is outside the screen: ' + short(el);
    }
    const stuck = e => { for (; e; e = e.parentElement)
      if (/fixed|sticky/.test(getComputedStyle(e).position)) return true; return false; };
    const boxes = [...new Set(self(root, [CONTROLS, FIELDS, SLIDERS].join(',')).map(target))]
      .filter(e => e && e.tagName !== 'OPTION' && vis(e))
      .map(e => ({e, r: e.getBoundingClientRect(), stuck: stuck(e)}));
    for (let i = 0; i < boxes.length; i++) for (let j = i + 1; j < boxes.length; j++) {
      const a = boxes[i], b = boxes[j];
      if (a.e.contains(b.e) || b.e.contains(a.e) || a.stuck !== b.stuck) continue;
      const w = Math.min(a.r.right, b.r.right) - Math.max(a.r.left, b.r.left);
      const h = Math.min(a.r.bottom, b.r.bottom) - Math.max(a.r.top, b.r.top);
      if (w > 2 && h > 2) return 'controls overlap: ' + short(a.e) + ' and ' + short(b.e);
    }
    return null;
  }

  if (args.op === 'screen') return norm(root.innerText);
}
"""

_loop: asyncio.AbstractEventLoop | None = None
_shared: tuple[Playwright, Browser] | None = None
_launching: asyncio.Lock | None = None
_shots = 0


def _home() -> asyncio.AbstractEventLoop:
    """The browser outlives a scenario, and each scenario has its own event loop. So everything that
    touches the browser or the app runs in one loop of its own, on a thread that lasts as long as the
    process."""
    global _loop
    if _loop is None:
        _loop = asyncio.new_event_loop()
        threading.Thread(target=_loop.run_forever, daemon=True).start()
        atexit.register(shutdown)
    return _loop


def _at_home[**P, T](method: Callable[P, Coroutine[Any, Any, T]]) -> Callable[P, Coroutine[Any, Any, T]]:
    @functools.wraps(method)
    async def there(*args: P.args, **kwargs: P.kwargs) -> T:
        return await asyncio.wrap_future(asyncio.run_coroutine_threadsafe(method(*args, **kwargs), _home()))

    return there


async def _browser() -> Browser:
    """One browser process for all scenarios."""
    global _shared, _launching
    _launching = _launching or asyncio.Lock()
    async with _launching:
        if _shared is None or not _shared[1].is_connected():
            os.environ.setdefault("PW_EXPERIMENTAL_SERVICE_WORKER_NETWORK_EVENTS", "1")
            playwright = await async_playwright().start()
            browser = await playwright.chromium.launch(executable_path="/usr/bin/chromium", headless=True)
            _shared = (playwright, browser)
        return _shared[1]


async def _close() -> None:
    global _shared
    if _shared is not None:
        await _shared[1].close()
        await _shared[0].stop()
        _shared = None


def shutdown() -> None:
    """Closes the shared browser. Runs by itself when the process ends."""
    if _loop is not None:
        asyncio.run_coroutine_threadsafe(_close(), _loop).result(10)


def _default_app(base: str) -> Any:
    from nobati.shell.http import create_app
    from nobati.shell.settings import Settings

    return create_app(Settings(test_mode=True, web_dir=str(WEB_DIR), public_url=base))


class _Person:
    def __init__(self, name: str, context: BrowserContext) -> None:
        self.name = name
        self.context = context
        self.page: Page | None = None
        self.requests: list[str] = []  # everything the pages asked for since the first "open"
        self.pending: set[Request] = set()

    def asked(self, request: Request) -> None:
        self.requests.append(request.url)
        path = request.url.split("?")[0]
        if request.resource_type in ("fetch", "xhr") and not path.endswith(("events", "stream")):
            self.pending.add(request)

    def answered(self, request: Request) -> None:
        self.pending.discard(request)


class BrowserDriver:
    own_steps = frozenset(
        {"open", "tap", "fill", "slide", "shows", "hides", "enabled", "disabled", "offline", "size", "check"}
    )

    def __init__(self, make_app: Callable[[str], Any] = _default_app, timeout: float = TIMEOUT) -> None:
        self._make_app = make_app
        self.timeout = timeout

    # --- the app and the people ---

    @_at_home
    async def start(self) -> None:
        sock = socket.socket()
        sock.bind(("127.0.0.1", 0))
        self.base = f"http://127.0.0.1:{sock.getsockname()[1]}"
        self._sent: defaultdict[str, int] = defaultdict(int)  # bytes sent to each person's browser
        self._people: dict[str, _Person] = {}
        self._lock = asyncio.Lock()
        self._taps: dict[str, list[Any]] = {}  # taps under way: [how many, the task]
        config = uvicorn.Config(
            self._counting(self._make_app(self.base)), log_level="critical", timeout_graceful_shutdown=1
        )
        self._server = uvicorn.Server(config)
        self._serving = asyncio.create_task(self._server.serve(sockets=[sock]))
        while not self._server.started:
            if self._serving.done():
                self._serving.result()
                raise Failed("the app did not start")
            await asyncio.sleep(0.01)

    @_at_home
    async def stop(self) -> None:
        for person in self._people.values():
            await person.context.close()
        self._server.should_exit = True
        await self._serving

    def _counting(self, app: Any) -> Any:
        async def counted(scope: Any, receive: Any, send: Any) -> None:
            headers = dict(scope.get("headers", []))
            who = headers.get(b"x-test-person", b"").decode()
            agent = headers.get(b"user-agent", b"").decode()
            if not who and "nobati-test/" in agent:
                who = agent.rsplit("nobati-test/", 1)[1]
            if scope["type"] != "http" or not who or b"x-test-api" in headers:
                return await app(scope, receive, send)

            async def count(message: Any) -> None:
                self._sent[who] += len(message.get("body", b""))
                self._sent[who] += sum(len(k) + len(v) + 4 for k, v in message.get("headers", []))
                await send(message)

            await app(scope, receive, count)

        return counted

    async def _person(self, name: str) -> _Person:
        async with self._lock:
            if name not in self._people:
                browser = await _browser()
                context = await browser.new_context(
                    viewport={"width": 390, "height": 844},
                    locale="fa-IR",
                    timezone_id="Asia/Tehran",
                    has_touch=True,
                    is_mobile=True,
                    reduced_motion="reduce",
                    permissions=["clipboard-read", "clipboard-write"],
                    extra_http_headers={"x-test-person": name},
                    user_agent=(
                        "Mozilla/5.0 (Linux; Android 14) AppleWebKit/537.36 (KHTML, like Gecko) "
                        f"Chrome/{browser.version} Mobile Safari/537.36 nobati-test/{name}"
                    ),
                )
                self._people[name] = _Person(name, context)
            return self._people[name]

    async def _page(self, person: _Person) -> Page:
        if person.page is None:
            person.page = await person.context.new_page()
            person.context.on("request", person.asked)
            person.context.on("requestfinished", person.answered)
            person.context.on("requestfailed", person.answered)
            person.page.on("websocket", lambda ws: person.requests.append(ws.url))
        return person.page

    # --- HTTP, with the same cookies as the person's pages ---

    async def _request(self, name: str, method: str, path: str, data: Any = None) -> Reply:
        person = await self._person(name)
        response = await person.context.request.fetch(
            self.base + path,
            method=method,
            data=None if data is None else json.dumps(data),
            headers={"content-type": "application/json", "origin": self.base, "x-test-api": "1"},
        )
        try:
            body = await response.json()
        except ValueError, PlaywrightError:
            body = {}
        return Reply(response.status, body if isinstance(body, dict) else {})

    @_at_home
    async def command(self, person: str, name: str, data: dict[str, Any]) -> Reply:
        return await self._request(person, "POST", f"/api/{name}", data)

    @_at_home
    async def view(self, person: str) -> Reply:
        return await self._request(person, "GET", "/api/view")

    @_at_home
    async def clock(self, now: str) -> None:
        reply = await self._request("_clock", "POST", "/api/testClock", {"now": now})
        if reply.status != 200:
            raise Failed(f"the clock could not be set to {now}: {reply.status} {reply.body.get('error')}")

    # --- steps ---

    @_at_home
    async def play(self, step: dict[str, Any], names: Names) -> None:
        kinds = [k for k in step if k in self.own_steps]
        unknown = set(step) - self.own_steps - {"as", "within"}
        if len(kinds) != 1 or unknown or "as" not in step:
            raise Failed(f"unknown screen step: {step}")
        kind, value, who = kinds[0], step[kinds[0]], step["as"]
        person = await self._person(who)
        page = await self._page(person)
        within = self._within(step.get("within"), who, names)
        try:
            if kind == "open":
                await self._open(person, page, str(value), who, names)
            elif kind == "tap":
                await self._tap(person, page, text_of(value), within)
            elif kind in ("fill", "slide"):
                for key, typed in value.items():
                    await self._set(person, page, kind, text_of(key), str(typed), within)
            elif kind in ("shows", "hides"):
                await self._see(person, page, kind, value, within)
            elif kind in ("enabled", "disabled"):
                for spec in value if isinstance(value, list) else [value]:
                    await self._state(person, page, kind == "enabled", text_of(spec), within)
            elif kind == "offline":
                await person.context.set_offline(bool(value))
            elif kind == "size":
                await page.set_viewport_size({"width": value[0], "height": value[1]})
            else:
                await self._check(person, page, str(value))
        except PlaywrightError as error:
            await self._fail(person, f"{kind} {value}: {str(error).splitlines()[0]}")

    def _within(self, written: Any, who: str, names: Names) -> dict[str, str] | None:
        if written is None:
            return None
        if isinstance(written, dict) or written in COPY:
            return {"text": text_of(written)}
        return {"about": str(names.value(who, written))}

    async def _fail(self, person: _Person, message: str) -> None:
        global _shots
        _shots += 1
        SHOTS.mkdir(exist_ok=True)
        stamp = datetime.now(UTC).strftime("%H%M%S")
        shot = SHOTS / f"screen-{person.name}-{stamp}-{os.getpid()}-{_shots}.png"
        if person.page is not None:
            try:
                await person.page.screenshot(path=shot, timeout=3000)
                message += f" [.check/{shot.name}]"
            except PlaywrightError:
                pass
        raise Failed(" ".join(message.split()))

    async def _until(self, person: _Person, what: str, attempt: Callable[[], Awaitable[str | None]]) -> None:
        """Retries until attempt returns None; otherwise fails with what was expected and what it said."""
        end = asyncio.get_running_loop().time() + self.timeout
        while True:
            try:
                reason = await attempt()
            except PlaywrightError as error:  # the page is between two documents
                reason = str(error).splitlines()[0]
            if reason is None:
                return
            if asyncio.get_running_loop().time() > end:
                await self._fail(person, f"{what}: {reason}")
            await asyncio.sleep(0.05)

    async def _settle(self, person: _Person, page: Page) -> None:
        """Gives the app time to finish what a step started, so that the next step does not race it."""
        await asyncio.sleep(0.05)
        for _ in range(60):
            try:
                if not person.pending and await page.evaluate("document.body.innerText.trim() !== ''"):
                    break
            except PlaywrightError:
                pass
            await asyncio.sleep(0.05)
        await asyncio.sleep(0.05)

    async def _open(self, person: _Person, page: Page, written: str, who: str, names: Names) -> None:
        parts = [str(names.value(who, p)) if "." in p else p for p in written.split("/")]
        if page.url == "about:blank":
            person.requests.clear()
            self._sent[who] = 0
        person.pending.clear()
        await page.goto(urljoin(self.base, "/".join(parts)), timeout=self.timeout * 1000)
        await self._settle(person, page)

    async def _find(
        self, page: Page, kind: str, text: str, within: dict[str, str] | None
    ) -> tuple[str | None, Any, Any, bool]:
        """(what is wrong, the control, what a finger touches, whether it is enabled)"""
        found = await page.evaluate_handle(
            PAGE_JS, {"op": "find", "kind": kind, "text": text, "within": within}
        )
        props = await found.get_properties()
        if "error" in props:
            error = await props["error"].json_value()
            shown = await props["shown"].json_value()
            return f"{error}; visible: {shown[:150]!r}", None, None, False
        enabled = await props["enabled"].json_value()
        return None, props["el"].as_element(), props["target"].as_element(), enabled

    async def _tap(self, person: _Person, page: Page, text: str, within: dict[str, str] | None) -> None:
        # Two equal taps at the same moment are one double tap: the control is found once, tapped twice.
        key = json.dumps([person.name, text, within])
        if key in self._taps:
            self._taps[key][0] += 1
            await self._taps[key][1]
            return
        entry: list[Any] = [1, None]
        self._taps[key] = entry

        async def run() -> None:
            done: dict[str, Any] = {}

            async def attempt() -> str | None:
                wrong, el, target, enabled = await self._find(page, "control", text, within)
                if wrong:
                    return wrong
                if not enabled:
                    return "it is disabled"
                if await el.evaluate("e => e.tagName") == "OPTION":
                    done["option"] = (el, target)
                    return None
                first = await page.evaluate(PAGE_JS, {"op": "point", "el": target})
                await asyncio.sleep(0.05)
                point = await page.evaluate(PAGE_JS, {"op": "point", "el": target})
                if "error" in point:
                    return point["error"]
                if point != first:
                    return "it is still moving"
                done["point"] = point
                return None

            try:
                await self._until(person, f"tap {text!r}", attempt)
                if "option" in done:
                    el, select = done["option"]
                    await select.select_option(element=el)
                else:
                    for _ in range(entry[0]):
                        await page.touchscreen.tap(done["point"]["x"], done["point"]["y"])
                await self._settle(person, page)
            finally:
                del self._taps[key]

        entry[1] = asyncio.create_task(run())
        await entry[1]

    async def _set(
        self, person: _Person, page: Page, kind: str, text: str, typed: str, within: dict[str, str] | None
    ) -> None:
        async def attempt() -> str | None:
            found = "field" if kind == "fill" else "slider"
            wrong, el, _, enabled = await self._find(page, found, text, within)
            if wrong:
                return wrong
            if not enabled:
                return "it is disabled"
            if kind == "fill":
                await el.fill(typed, timeout=1000)
                return None
            # The native setter, so that a framework notices the change.
            now = await el.evaluate(
                """(e, v) => {
                    Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set.call(e, v);
                    e.dispatchEvent(new Event('input', {bubbles: true}));
                    e.dispatchEvent(new Event('change', {bubbles: true}));
                    return e.value;
                }""",
                typed,
            )
            return None if now == typed else f"the slider stopped at {now}, not {typed}"

        await self._until(person, f"{kind} {text!r}", attempt)
        await self._settle(person, page)

    async def _see(
        self, person: _Person, page: Page, kind: str, specs: list[Any], within: dict[str, str] | None
    ) -> None:
        wanted = [text_of(s) for s in specs]

        async def attempt() -> str | None:
            seen = await page.evaluate(PAGE_JS, {"op": "read", "within": within})
            if not seen["scope"]:
                return f"no part {within}"
            there = [w for w in wanted if any(w in t for t in seen["texts"])]
            bad = [w for w in wanted if w not in there] if kind == "shows" else there
            if not bad:
                return None
            word = "not visible" if kind == "shows" else "visible"
            return f"{word}: {', '.join(map(repr, bad))}; visible: {seen['shown'][:150]!r}"

        where = f" within {next(iter(within.values()))}" if within else ""
        await self._until(person, kind + where, attempt)

    async def _state(
        self, person: _Person, page: Page, want: bool, text: str, within: dict[str, str] | None
    ) -> None:
        word = "enabled" if want else "disabled"

        async def attempt() -> str | None:
            wrong, _, _, enabled = await self._find(page, "control", text, within)
            if wrong:
                return wrong
            return None if enabled == want else f"it is not {word}"

        await self._until(person, f"{word} {text!r}", attempt)

    # --- checks ---

    async def _check(self, person: _Person, page: Page, what: str) -> None:
        checks = {
            "accessibility": self._accessibility,
            "fits": self._fits,
            "keyboard": self._keyboard,
            "download": self._download,
            "quick_return": self._quick_return,
            "own_server": self._own_server,
            "installable": self._installable,
        }
        if what not in checks:
            raise Failed(f"unknown check: {what}")
        await checks[what](person, page)

    async def _accessibility(self, person: _Person, page: Page) -> None:
        if not AXE.exists():
            raise Failed(f"axe-core is missing: {AXE}")
        source = AXE.read_text(encoding="utf-8")

        async def attempt() -> str | None:
            await page.evaluate(f"() => {{ if (!window.axe) {{ {source}\n }} }}")
            found = await page.evaluate(
                """async () => (await window.axe.run(document, {runOnly: {type: 'tag',
                   values: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa']}}))
                   .violations.map(v => v.id + ' at ' + v.nodes[0].target.join(' ') +
                       (v.nodes.length > 1 ? ' (+' + (v.nodes.length - 1) + ')' : ''))"""
            )
            return "; ".join(found[:4]) or None

        await self._until(person, "accessibility", attempt)

    async def _fits(self, person: _Person, page: Page) -> None:
        async def attempt() -> str | None:
            size = page.viewport_size
            assert size is not None
            return await page.evaluate(PAGE_JS, {"op": "fits", "width": size["width"]})

        await self._until(person, "fits", attempt)

    async def _keyboard(self, person: _Person, page: Page) -> None:
        """One round with the Tab key. A hidden input counts as its label, which is what people see."""
        await page.evaluate("() => { document.activeElement?.blur(); window.scrollTo(0, 0) }")
        reached = 0
        for _ in range(100):
            await page.keyboard.press("Tab")
            found = await page.evaluate(
                """async () => {
                    await new Promise(done => requestAnimationFrame(() => requestAnimationFrame(done)));
                    const focused = document.activeElement;
                    if (!focused || focused === document.body) return null;
                    const e = focused.closest('label') || focused, r = e.getBoundingClientRect();
                    const top = document.elementFromPoint(r.x + r.width / 2, r.y + r.height / 2);
                    return {name: (e.getAttribute('aria-label') || e.innerText || e.tagName).slice(0, 40),
                            free: !!top && (e.contains(top) || top.contains(e))};
                }"""
            )
            if found is None:
                break
            reached += 1
            if not found["free"]:
                await self._fail(person, f"keyboard: {found['name']!r} has the focus but is covered")
        if not reached:
            await self._fail(person, "keyboard: the Tab key reaches nothing")

    async def _quiet(self, person: _Person, page: Page) -> None:
        """Waits until nothing more arrives, such as files a service worker keeps for later."""
        await page.wait_for_load_state("load")
        await page.evaluate(
            """() => navigator.serviceWorker && Promise.race([
                navigator.serviceWorker.getRegistration().then(r => r && navigator.serviceWorker.ready),
                new Promise(done => setTimeout(done, 5000))])"""
        )
        last, same = -1, 0
        for _ in range(100):
            same = same + 1 if self._sent[person.name] == last and not person.pending else 0
            if same >= 10:
                return
            last = self._sent[person.name]
            await asyncio.sleep(0.1)

    async def _download(self, person: _Person, page: Page) -> None:
        await self._quiet(person, page)
        size = self._sent[person.name]
        if size == 0 or size > MAX_DOWNLOAD:
            await self._fail(person, f"download: expected at most 500 KB, got {size / 1024:.0f} KB")

    async def _quick_return(self, person: _Person, page: Page) -> None:
        await self._quiet(person, page)
        before = await page.evaluate(PAGE_JS, {"op": "screen"})
        loop = asyncio.get_running_loop()
        start, after = loop.time(), ""
        await page.goto(page.url, wait_until="commit")
        while loop.time() - start <= 1:
            try:
                after = await page.evaluate(PAGE_JS, {"op": "screen"}) or ""
                if after == before:
                    return
            except PlaywrightError:
                pass
            await asyncio.sleep(0.03)
        await self._fail(person, f"quick_return: after 1 s expected {before[:80]!r}, got {after[:80]!r}")

    async def _own_server(self, person: _Person, page: Page) -> None:
        await self._quiet(person, page)
        own = (self.base + "/", self.base.replace("http", "ws", 1) + "/", "data:", "blob:")
        others = [url for url in person.requests if not url.startswith(own)]
        if others:
            await self._fail(person, f"own_server: asked another server for {others[0][:100]}")

    async def _installable(self, person: _Person, page: Page) -> None:
        async def attempt() -> str | None:
            href = await page.evaluate("() => document.querySelector('link[rel=manifest]')?.href")
            if not href:
                return "no manifest link"
            response = await person.context.request.get(href)
            if not response.ok:
                return f"manifest answers {response.status}"
            try:
                manifest = await response.json()
            except ValueError:
                return "manifest is not JSON"
            if COPY["common.app"] not in (manifest.get("name"), manifest.get("short_name")):
                return f"manifest name is {manifest.get('name')!r}"
            if manifest.get("display") not in ("standalone", "fullscreen"):
                return f"display is {manifest.get('display')!r}, so browser bars stay"
            for size in ("192x192", "512x512"):
                icons = [i for i in manifest.get("icons", []) if size in i.get("sizes", "").split()]
                if not icons:
                    return f"no icon of {size}"
                icon = await person.context.request.get(urljoin(href, icons[0]["src"]))
                if not icon.ok or not icon.headers.get("content-type", "").startswith("image/"):
                    return f"icon {icons[0]['src']} is not an image"
            session = await person.context.new_cdp_session(page)
            errors = (await session.send("Page.getInstallabilityErrors"))["installabilityErrors"]
            await session.detach()
            left = [e["errorId"] for e in errors if e["errorId"] != "in-incognito"]
            return f"the browser says {', '.join(left)}" if left else None

        await self._until(person, "installable", attempt)

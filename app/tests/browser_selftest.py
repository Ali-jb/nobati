"""Proves the browser driver on a small page of its own: every step, passing and failing.

Run from app/: PYTHONPATH=server:tests .venv/bin/python tests/browser_selftest.py
"""

import asyncio
import base64
import struct
import sys
import time
import zlib
from typing import Any

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse, Response

import browser
from browser import COPY, BrowserDriver
from driver import Failed


def _png(side: int) -> bytes:
    def chunk(kind: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))

    head = struct.pack(">IIBBBBB", side, side, 8, 0, 0, 0, 0)
    rows = zlib.compress((b"\0" + b"\x80" * side) * side)
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", head) + chunk(b"IDAT", rows) + chunk(b"IEND", b"")


PAGE = f"""<!doctype html><html lang="fa" dir="rtl"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>t</title>
<link rel="manifest" href="/manifest.webmanifest">
<style>body{{margin:8px;color:#000;background:#fff}} button{{min-height:32px;margin:4px}}</style></head>
<body><main>
<h1>{COPY["common.app"]}</h1>
<p>\u2067سارا\u2069 و \u200fنیما\u200e هم\u200cخونه‌ان</p>
<div data-about="id-sara"><span>ظرف‌ها</span> <button>{COPY["recap.thank"]}</button></div>
<div data-about="id-nima"><span>زباله</span> <button disabled>{COPY["recap.thank"]}</button></div>
<section aria-label="{COPY["agree.swap_second"]}"><button>آشپزخونه</button></section>
<section><h2>{COPY["agree.swap_first"]}</h2><button>سرویس</button></section>
<label for="n">{COPY["create.name"]}</label><input id="n">
<label for="s">{COPY["guess.title"]}</label><input id="s" type="range" min="0" max="100" value="50">
<output id="o">۵۰٪</output>
<fieldset><legend>۱</legend><label><input type="radio" name="r" style="opacity:0;position:absolute">
<span>۵</span></label><label><input type="radio" name="r"> ۲</label></fieldset>
<button id="save">{COPY["common.save"]}</button> <p id="saved"></p>
<button id="open">{COPY["agree.why"]}</button>
<button aria-label="{COPY["common.back"]}">&gt;</button>
<dialog><p>{COPY["agree.why_text"]}</p><button id="close">{COPY["common.close"]}</button></dialog>
</main><script>
const $ = q => document.querySelector(q);
const fa = n => String(n).replace(/\\d/g, d => '۰۱۲۳۴۵۶۷۸۹'[d]);
$('#s').oninput = e => $('#o').textContent = fa(e.target.value) + '٪';
let saves = 0;
$('#save').onclick = async () => {{
  $('#save').disabled = true;
  await fetch('/api/save', {{method: 'POST'}});
  $('#saved').textContent = 'ذخیره ' + fa(++saves);
  setTimeout(() => $('#save').disabled = false, 300);
}};
$('#open').onclick = () => $('dialog').showModal();
$('#close').onclick = () => $('dialog').close();
</script></body></html>"""

BROKEN = """<!doctype html><html><head><meta name="viewport" content="width=device-width"></head><body>
<div style="width:600px">wide</div><img src="data:image/gif;base64,R0lGODlhAQABAAAAACw="></body></html>"""
META = '<!doctype html><meta name="viewport" content="width=device-width">'
CUT = META + '<div style="width:40px;overflow:hidden;white-space:nowrap">a very long text here</div>'
OVER = META + '<button>one</button><button style="margin-inline-start:-30px">two</button>'
BIG = "<!doctype html><title>b</title><p>big</p><script src='/big.js'></script>"
FAR = "<!doctype html><title>f</title><p>far</p><img alt='' src='http://localhost:1/x.png'>"


def make_app(base: str) -> FastAPI:
    app = FastAPI()
    pages = {"": PAGE, "join": PAGE, "broken": BROKEN, "cut": CUT, "over": OVER, "big": BIG, "far": FAR}

    @app.get("/manifest.webmanifest")
    def manifest() -> JSONResponse:
        icons = [{"src": f"/{n}.png", "sizes": f"{n}x{n}", "type": "image/png"} for n in (192, 512)]
        body = {"name": COPY["common.app"], "start_url": "/", "display": "standalone", "icons": icons}
        return JSONResponse(body, media_type="application/manifest+json")

    @app.get("/{size}.png")
    def icon(size: int) -> Response:
        return Response(_png(size), media_type="image/png")

    @app.get("/big.js")
    def big() -> Response:
        noise = base64.b64encode(bytes(600_000))
        return Response(b"//" + noise, media_type="text/javascript")

    @app.get("/api/view")
    def view(request: Request) -> JSONResponse:
        return JSONResponse({"view": {"who": request.cookies.get("who")}})

    @app.post("/api/{command}")
    def command(command: str) -> JSONResponse:
        response = JSONResponse({"view": {}})
        if command == "createHouse":
            response.set_cookie("who", "sara")
        return response

    @app.get("/{path:path}")
    def page(path: str) -> HTMLResponse:
        return HTMLResponse(pages.get(path.split("/")[0], "<!doctype html><p>nothing</p>"))

    return app


class SelfNames:
    def value(self, person: str, written: Any) -> Any:
        return {"sara": "id-sara", "nima": "id-nima", "house.invite_code": "abc"}.get(written, written)


PASS: list[dict[str, Any]] = [
    {"open": "/join/house.invite_code"},
    {"shows": ["common.app", {"text": "سارا و نیما هم‌خونه‌ان"}, "common.back", {"text": "۵۰٪"}]},
    {"hides": ["agree.why_text", {"text": "همخونه"}]},
    {"shows": [{"text": "ظرف‌ها"}], "within": "sara"},
    {"hides": [{"text": "زباله"}], "within": "sara"},
    {"shows": [{"text": "سرویس"}], "within": "agree.swap_first"},
    {"hides": [{"text": "سرویس"}], "within": "agree.swap_second"},
    {"enabled": "recap.thank", "within": "sara"},
    {"disabled": "recap.thank", "within": "nima"},
    {"tap": {"key": "rate.value", "n": 5}},
    {"tap": {"text": "آشپزخونه"}, "within": "agree.swap_second"},
    {"fill": {"create.name": "مینا"}},
    {"shows": [{"text": "مینا"}]},
    {"slide": {"guess.title": 80}},
    {"shows": [{"text": "۸۰٪"}]},
    {"check": "accessibility"},
    {"check": "fits"},
    {"tap": "agree.why"},
    {"shows": ["agree.why_text"]},
    {"hides": ["common.save", "common.app"]},
    {"tap": "common.close"},
    {"hides": ["agree.why_text"]},
    {"size": [360, 640]},
    {"check": "fits"},
    {"check": "download"},
    {"open": "/"},
    {"check": "quick_return"},
    {"check": "own_server"},
    {"check": "installable"},
    {"offline": True},
    {"offline": False},
]

# Each fails on the page named first, and its message must contain the words.
FAIL: list[tuple[str, dict[str, Any], str]] = [
    ("/", {"shows": ["agree.why_text"]}, "not visible"),
    ("/", {"hides": ["common.app"]}, "visible"),
    ("/", {"shows": [{"text": "زباله"}], "within": "sara"}, "within id-sara"),
    ("/", {"hides": ["common.app"], "within": "no-such-id"}, "no part"),
    ("/", {"tap": "recap.thank"}, "2 controls match"),
    ("/", {"tap": "recap.thank", "within": "nima"}, "disabled"),
    ("/", {"tap": "agree.not_split"}, "no control"),
    ("/", {"enabled": "recap.thank", "within": "nima"}, "not enabled"),
    ("/", {"disabled": "common.save"}, "not disabled"),
    ("/", {"fill": {"settings.cat": "x"}}, "no field"),
    ("/", {"slide": {"guess.title": 400}}, "stopped at 100"),
    ("/broken", {"check": "fits"}, "sideways"),
    ("/broken", {"check": "accessibility"}, "image-alt"),
    ("/broken", {"check": "installable"}, "no manifest"),
    ("/cut", {"check": "fits"}, "cut off"),
    ("/over", {"check": "fits"}, "overlap"),
    ("/big", {"check": "download"}, "at most 500 KB"),
    ("/far", {"check": "own_server"}, "another server"),
]


async def main() -> None:
    started = time.monotonic()
    names = SelfNames()
    wrong: list[str] = []
    driver = BrowserDriver(make_app, timeout=3)
    await driver.start()
    try:
        for step in PASS:
            try:
                await driver.play({"as": "sara", **step}, names)
            except Failed as failure:
                wrong.append(f"should pass {step}: {failure}")

        # Cookies are shared between commands and pages, and the clock is a command.
        await driver.command("sara", "createHouse", {})
        assert (await driver.view("sara")).body == {"view": {"who": "sara"}}
        assert (await driver.view("nima")).body == {"view": {"who": None}}
        await driver.clock("2026-12-28T19:00")

        # A double tap: the first disables the button, so only one save happens.
        await driver.play({"as": "nima", "open": "/"}, names)
        tap = {"as": "nima", "tap": "common.save"}
        await asyncio.gather(driver.play(tap, names), driver.play(tap, names))
        await driver.play({"as": "nima", "shows": [{"text": "ذخیره ۱"}]}, names)
        await driver.play({"as": "nima", "hides": [{"text": "ذخیره ۲"}]}, names)

        driver.timeout = 0.3
        for path, step, words in FAIL:
            await driver.play({"as": "omid", "open": path}, names)
            try:
                await driver.play({"as": "omid", **step}, names)
                wrong.append(f"should fail {step} on {path}")
            except Failed as failure:
                if words not in str(failure) or "\n" in str(failure):
                    wrong.append(f"wrong message for {step}: {failure}")
                for shot in browser.SHOTS.glob("screen-omid-*.png"):
                    shot.unlink()
    finally:
        await driver.stop()
    took = time.monotonic() - started
    if wrong or took > 40:
        sys.exit("\n".join([*wrong, f"browser selftest failed after {took:.0f} s"]))
    print(f"browser selftest ok: {len(PASS)} passing and {len(FAIL)} failing steps in {took:.0f} s")


if __name__ == "__main__":
    asyncio.run(main())

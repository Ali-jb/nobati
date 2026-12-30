"""The HTTP side: routes, cookies, headers and the log. Nothing about behaviour."""

import logging
from contextlib import asynccontextmanager
from pathlib import Path
from time import perf_counter
from urllib.parse import urlsplit

from fastapi import FastAPI, Request, Response
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import JSONResponse

from ..core import Refused
from ..core.copy import copy
from .contract import contract
from .screens import serve_screens
from .service import NotBuilt, Service
from .settings import Settings
from .storage import Memory, Mongo

COOKIE = "device"
COOKIE_LASTS = 400 * 24 * 3600  # seconds; browsers allow no longer
RENEWED = "renewed"  # there for a month after the device cookie was last extended
RENEW_AFTER = 30 * 24 * 3600
LARGEST_BODY = 20_000  # bytes
HEADERS = {
    "Content-Security-Policy": "default-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; "
    "frame-ancestors 'none'; base-uri 'self'; form-action 'self'",
    "Referrer-Policy": "same-origin",
    "X-Content-Type-Options": "nosniff",
}
log = logging.getLogger("nobati")


def create_app(settings: Settings) -> FastAPI:
    storage = Mongo(settings.mongo_url) if settings.mongo_url else Memory()
    service = Service(storage, settings.test_mode)
    secure = settings.public_url.startswith("https://")

    @asynccontextmanager
    async def life(_: FastAPI):
        contract(), copy("ready")  # an image without the specs must not start
        await storage.ready()
        yield
        await storage.close()

    app = FastAPI(title="Nobati", docs_url=None, redoc_url=None, openapi_url=None, lifespan=life)

    def answer(body: dict, status: int = 200) -> JSONResponse:
        return JSONResponse(body, status_code=status, headers={"Cache-Control": "no-store"})

    def refuse(code: str) -> JSONResponse:
        return answer({"error": code}, contract()["errors"][code])

    def address(request: Request) -> str:
        named = request.headers.get(settings.client_ip_header) if settings.client_ip_header else None
        return named or (request.client.host if request.client else "")

    def remember(response: Response, secret: str) -> None:
        for name, value, lasts in ((COOKIE, secret, COOKIE_LASTS), (RENEWED, "1", RENEW_AFTER)):
            response.set_cookie(name, value, max_age=lasts, httponly=True, samesite="lax", secure=secure)

    @app.middleware("http")
    async def every_request(request: Request, call_next) -> Response:
        started = perf_counter()
        try:
            response = await call_next(request)
        except Exception as error:
            # The type and place are enough to find a bug. The message could hold a name (QUAL-9).
            trace = error.__traceback__
            while trace and trace.tb_next:
                trace = trace.tb_next
            place = f"{Path(trace.tb_frame.f_code.co_filename).name}:{trace.tb_lineno}" if trace else "?"
            log.error("broken %s at %s", type(error).__name__, place)
            response = answer({"error": "broken"}, 500)
        response.headers.update(HEADERS)
        if request.url.path.startswith("/api/"):
            name = request.url.path.removeprefix("/api/")
            known = name in contract()["commands"] or name in ("view", "health")
            log.info(
                "%s %s %.0f ms",
                name if known else "?",
                response.status_code,
                (perf_counter() - started) * 1000,
            )
        return response

    @app.get("/api/health")
    async def health() -> JSONResponse:
        ready = await storage.ready()
        return answer({"ok": ready}, 200 if ready else 503)

    @app.get("/api/view")
    async def view(request: Request) -> JSONResponse:
        secret = request.cookies.get(COOKIE)
        try:
            response = answer({"view": await service.view(secret)})
        except Refused as refused:
            return refuse(refused.code)
        if secret and RENEWED not in request.cookies:
            remember(response, secret)  # there is no login, so someone who keeps coming is never forgotten
        return response

    @app.post("/api/{command}")
    async def run(command: str, request: Request) -> JSONResponse:
        if command not in contract()["commands"]:
            return refuse("not_found")
        if not _from_our_own_pages(request):
            return refuse("bad_input")
        try:
            body = await request.body()
            data = await request.json() if len(body) <= LARGEST_BODY else None
        except ValueError:
            data = None
        secret = request.cookies.get(COOKIE)
        try:
            result = await service.run(command, data, secret, address(request))
        except Refused as refused:
            return refuse(refused.code)
        except NotBuilt:
            return answer({"error": "not_built"}, 501)
        response = answer({"view": result.view, **result.gives})
        if result.new_secret:
            remember(response, result.new_secret)
        elif command == "leaveHouse":
            response.delete_cookie(COOKIE, httponly=True, samesite="lax", secure=secure)
        return response

    app.add_middleware(GZipMiddleware, minimum_size=1000)
    if settings.web_dir:
        serve_screens(app, Path(settings.web_dir))
    return app


def _from_our_own_pages(request: Request) -> bool:
    """Other sites can make a browser send a request, but not with JSON and our own origin."""
    if not request.headers.get("content-type", "").startswith("application/json"):
        return False
    origin = request.headers.get("origin")
    return origin is None or urlsplit(origin).netloc == request.headers.get("host")

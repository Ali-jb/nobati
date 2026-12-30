"""Serves the built screens. Every address that is not a file gets the app, which knows its own addresses."""

from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse, JSONResponse, Response

FOREVER = "public, max-age=31536000, immutable"  # the names of files in assets/ change with their content


def serve_screens(app: FastAPI, folder: Path) -> None:
    folder = folder.resolve()

    @app.get("/{path:path}")
    async def screen(path: str) -> Response:
        if path.startswith("api/"):
            return JSONResponse({"error": "not_found"}, status_code=404)
        file = (folder / path).resolve()
        if path and file.is_file() and file.is_relative_to(folder):
            return FileResponse(
                file, headers={"Cache-Control": FOREVER if path.startswith("assets/") else "no-cache"}
            )
        return FileResponse(folder / "index.html", headers={"Cache-Control": "no-cache"})

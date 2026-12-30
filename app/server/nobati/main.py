"""Starts the app: uvicorn nobati.main:app --no-access-log"""

import logging

from .shell.http import create_app
from .shell.settings import Settings

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s", datefmt="%H:%M:%S")
logging.getLogger("httpx").setLevel(logging.WARNING)
app = create_app(Settings.from_env())

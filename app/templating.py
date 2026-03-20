from __future__ import annotations

from pathlib import Path

from fastapi.templating import Jinja2Templates

from app.time_utils import format_local_time

BASE_DIR = Path(__file__).resolve().parent.parent
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))
templates.env.filters["local_datetime"] = format_local_time

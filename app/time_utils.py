from __future__ import annotations

from datetime import datetime, timedelta, timezone


UTC = timezone.utc
LOCAL_TIMEZONE = timezone(timedelta(hours=8))


def to_local_time(value: datetime) -> datetime:
    """Treat naive database timestamps as UTC, then convert for display."""
    if value.tzinfo is None:
        value = value.replace(tzinfo=UTC)
    return value.astimezone(LOCAL_TIMEZONE)


def format_local_time(value: datetime, fmt: str = "%Y-%m-%d %H:%M") -> str:
    return to_local_time(value).strftime(fmt)


def serialize_local_time(value: datetime) -> str:
    return format_local_time(value, "%Y-%m-%d %H:%M:%S")

from __future__ import annotations

from fastapi import HTTPException, Request, status


def get_optional_int_query(request: Request, key: str) -> int | None:
    raw_value = request.query_params.get(key)
    if raw_value is None:
        return None

    normalized = raw_value.strip()
    if not normalized:
        return None

    try:
        return int(normalized)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Invalid {key}.",
        ) from exc

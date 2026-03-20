from __future__ import annotations

from urllib.parse import parse_qs
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.responses import HTMLResponse
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app import crud
from app.database import get_db
from app.templating import templates
from app.time_utils import serialize_local_time


router = APIRouter(prefix="/tags", tags=["tags"])


def _wants_json(request: Request) -> bool:
    accept = request.headers.get("accept", "")
    return "application/json" in accept and "text/html" not in accept


def _is_htmx(request: Request) -> bool:
    return request.headers.get("HX-Request", "").lower() == "true"


def _render_tag_list(request: Request, db: Session, *, error_message: str | None = None) -> HTMLResponse:
    tags = crud.list_tags(db)
    return templates.TemplateResponse(
        request=request,
        name="partials/tag_list.html",
        context={
            "tags": tags,
            "error_message": error_message,
        },
    )


async def _extract_tag_name(request: Request) -> str:
    content_type = request.headers.get("content-type", "")
    if "application/json" in content_type:
        payload = await request.json()
        if not isinstance(payload, dict):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid JSON payload.")
        name = str(payload.get("name", "")).strip()
    else:
        raw_body = (await request.body()).decode("utf-8")
        form_data = parse_qs(raw_body)
        name = form_data.get("name", [""])[0].strip()

    if not name:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Tag name is required.")
    return name


@router.get("")
def list_or_page_tags(request: Request, db: Session = Depends(get_db)) -> Any:
    tags = crud.list_tags(db)

    if _wants_json(request):
        return [
            {
                "id": tag.id,
                "name": tag.name,
                "created_at": serialize_local_time(tag.created_at),
            }
            for tag in tags
        ]

    if _is_htmx(request):
        return _render_tag_list(request, db)

    return templates.TemplateResponse(
        request=request,
        name="tags.html",
        context={
            "page_title": "标签管理",
            "tags": tags,
            "error_message": None,
        },
    )


@router.post("")
async def create_tag(request: Request, db: Session = Depends(get_db)) -> Any:
    name = await _extract_tag_name(request)
    existing_tag = crud.get_tag_by_name(db, name)
    if existing_tag:
        if _is_htmx(request):
            return _render_tag_list(request, db, error_message="标签已存在。")
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Tag already exists.")

    try:
        tag = crud.create_tag(db, name)
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Tag already exists.") from exc

    if _is_htmx(request):
        return _render_tag_list(request, db)

    return {
        "id": tag.id,
        "name": tag.name,
        "created_at": serialize_local_time(tag.created_at),
    }


@router.delete("/{tag_id}")
def delete_tag(tag_id: int, request: Request, db: Session = Depends(get_db)) -> Any:
    tag = crud.get_tag(db, tag_id)
    if tag is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Tag not found.")

    crud.delete_tag(db, tag)

    if _is_htmx(request):
        return _render_tag_list(request, db)

    return {"success": True}

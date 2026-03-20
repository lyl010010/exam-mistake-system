from __future__ import annotations

from urllib.parse import parse_qs
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session

from app import crud
from app.database import get_db
from app.templating import templates
from app.time_utils import serialize_local_time


router = APIRouter(prefix="/subjects", tags=["subjects"])


def _wants_json(request: Request) -> bool:
    accept = request.headers.get("accept", "")
    return "application/json" in accept and "text/html" not in accept


def _is_htmx(request: Request) -> bool:
    return request.headers.get("HX-Request", "").lower() == "true"


def _serialize_subject(subject: Any) -> dict[str, Any]:
    return {
        "id": subject.id,
        "name": subject.name,
        "created_at": serialize_local_time(subject.created_at),
    }


def _render_subject_list(
    request: Request,
    db: Session,
    *,
    error_message: str | None = None,
) -> HTMLResponse:
    subjects = crud.list_subjects(db)
    return templates.TemplateResponse(
        request=request,
        name="partials/subject_list.html",
        context={
            "subjects": subjects,
            "error_message": error_message,
        },
    )


async def _extract_subject_name(request: Request) -> str:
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
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Subject name is required.")
    return name


@router.get("")
def list_or_page_subjects(request: Request, db: Session = Depends(get_db)) -> Any:
    subjects = crud.list_subjects(db)

    if _wants_json(request):
        return [_serialize_subject(subject) for subject in subjects]

    if _is_htmx(request):
        return _render_subject_list(request, db)

    return templates.TemplateResponse(
        request=request,
        name="subjects.html",
        context={
            "page_title": "科目管理",
            "subjects": subjects,
            "error_message": None,
        },
    )


@router.post("")
async def create_subject(request: Request, db: Session = Depends(get_db)) -> Any:
    name = await _extract_subject_name(request)
    existing_subject = crud.get_subject_by_name(db, name)
    if existing_subject:
        if _is_htmx(request):
            return _render_subject_list(request, db, error_message="科目已存在。")
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Subject already exists.")

    subject = crud.create_subject(db, name)

    if _is_htmx(request):
        return _render_subject_list(request, db)

    return _serialize_subject(subject)


@router.delete("/{subject_id}")
def delete_subject(subject_id: int, request: Request, db: Session = Depends(get_db)) -> Any:
    subject = crud.get_subject(db, subject_id)
    if subject is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Subject not found.")

    crud.delete_subject(db, subject)

    if _is_htmx(request):
        return _render_subject_list(request, db)

    return {"success": True}

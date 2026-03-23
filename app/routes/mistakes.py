from __future__ import annotations

from datetime import datetime
from pathlib import Path
from shutil import copyfileobj
from uuid import uuid4

from fastapi import APIRouter, Depends, File, Form, HTTPException, Request, UploadFile, status
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session

from app import crud
from app.database import get_db
from app.query_filters import get_optional_int_query
from app.templating import BASE_DIR, templates


router = APIRouter(prefix="/mistakes", tags=["mistakes"])
UPLOADS_DIR = BASE_DIR / "uploads"


def _normalize_text(value: str | None) -> str | None:
    normalized = (value or "").strip()
    return normalized or None


def _save_upload_file(upload: UploadFile) -> str:
    now = datetime.now()
    target_dir = UPLOADS_DIR / now.strftime("%Y") / now.strftime("%m")
    target_dir.mkdir(parents=True, exist_ok=True)

    suffix = Path(upload.filename or "").suffix.lower()
    filename = f"{uuid4().hex}{suffix}"
    destination = target_dir / filename

    with destination.open("wb") as file_object:
        copyfileobj(upload.file, file_object)

    return destination.relative_to(BASE_DIR).as_posix()


def _resolve_upload_path(relative_path: str) -> Path:
    file_path = (BASE_DIR / relative_path).resolve()
    uploads_root = UPLOADS_DIR.resolve()

    try:
        file_path.relative_to(uploads_root)
    except ValueError as exc:
        raise ValueError("Invalid upload path.") from exc

    return file_path


def _delete_upload_file(relative_path: str) -> None:
    file_path = _resolve_upload_path(relative_path)
    if file_path.exists() and file_path.is_file():
        file_path.unlink()


def _render_upload_page(
    request: Request,
    db: Session,
    *,
    error_message: str | None = None,
    form_data: dict[str, object] | None = None,
    status_code: int = status.HTTP_200_OK,
) -> HTMLResponse:
    subjects = crud.list_subjects(db)
    tags = crud.list_tags(db)
    return templates.TemplateResponse(
        request=request,
        name="upload.html",
        context={
            "page_title": "上传错题",
            "subjects": subjects,
            "tags": tags,
            "error_message": error_message,
            "form_data": form_data or {},
        },
        status_code=status_code,
    )


def _render_mistake_list_page(
    request: Request,
    db: Session,
    *,
    subject_id: int | None = None,
    tag_id: int | None = None,
) -> HTMLResponse:
    context = {
        "page_title": "错题列表",
        "mistakes": crud.list_mistakes(db, subject_id=subject_id, tag_id=tag_id),
        "subjects": crud.list_subjects(db),
        "tags": crud.list_tags(db),
        "selected_subject_id": subject_id,
        "selected_tag_id": tag_id,
    }

    if request.headers.get("hx-request") == "true":
        return templates.TemplateResponse(
            request=request,
            name="partials/mistake_list.html",
            context=context,
        )

    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context=context,
    )


def _build_review_entries(mistake) -> list[dict[str, object]]:
    chronological_reviews = sorted(
        mistake.reviews,
        key=lambda review: (review.review_time, review.id),
    )
    entries = [
        {
            "sequence": index,
            "review": review,
        }
        for index, review in enumerate(chronological_reviews, start=1)
    ]
    return list(reversed(entries))


def _validate_mistake_form(
    db: Session,
    *,
    subject_id: int | None,
    tag_ids: list[int],
) -> str | None:
    if subject_id is None:
        return "请选择科目。"

    subject = crud.get_subject(db, subject_id)
    if subject is None:
        return "所选科目不存在。"

    existing_tags = crud.get_tags_by_ids(db, tag_ids)
    if len(existing_tags) != len(set(tag_ids)):
        return "部分标签不存在，请重新选择。"

    return None


def _render_mistake_detail_page(
    request: Request,
    db: Session,
    mistake,
    *,
    error_message: str | None = None,
    form_data: dict[str, object] | None = None,
    edit_error_message: str | None = None,
    edit_form_data: dict[str, object] | None = None,
    edit_mode: bool = False,
    status_code: int = status.HTTP_200_OK,
) -> HTMLResponse:
    return templates.TemplateResponse(
        request=request,
        name="detail.html",
        context={
            "page_title": "错题详情",
            "mistake": mistake,
            "subjects": crud.list_subjects(db),
            "tags": crud.list_tags(db),
            "edit_mode": edit_mode,
            "edit_success_message": "保存成功。" if request.query_params.get("updated") == "1" else None,
            "edit_error_message": edit_error_message,
            "edit_form_data": edit_form_data or {},
            "review_entries": _build_review_entries(mistake),
            "review_error_message": error_message,
            "review_form_data": form_data or {},
        },
        status_code=status_code,
    )


@router.get("", response_class=HTMLResponse)
def list_mistakes(
    request: Request,
    db: Session = Depends(get_db),
) -> HTMLResponse:
    subject_id = get_optional_int_query(request, "subject_id")
    tag_id = get_optional_int_query(request, "tag_id")
    return _render_mistake_list_page(
        request,
        db,
        subject_id=subject_id,
        tag_id=tag_id,
    )


@router.get("/upload", response_class=HTMLResponse)
def upload_page(request: Request, db: Session = Depends(get_db)) -> HTMLResponse:
    return _render_upload_page(request, db)


@router.post("", response_model=None)
async def create_mistake(
    request: Request,
    subject_id: int | None = Form(default=None),
    tag_ids: list[int] = Form(default=[]),
    note: str | None = Form(default=None),
    source: str | None = Form(default=None),
    images: list[UploadFile] | None = File(default=None),
    db: Session = Depends(get_db),
):
    clean_images = [image for image in (images or []) if image.filename]
    validation_error = _validate_mistake_form(db, subject_id=subject_id, tag_ids=tag_ids)
    if validation_error is not None:
        for image in clean_images:
            await image.close()
        return _render_upload_page(
            request,
            db,
            error_message=validation_error,
            form_data={
                "subject_id": subject_id,
                "tag_ids": tag_ids,
                "note": note or "",
                "source": source or "",
            },
            status_code=status.HTTP_400_BAD_REQUEST,
        )

    if not clean_images:
        return _render_upload_page(
            request,
            db,
            error_message="请至少上传一张图片。",
            form_data={
                "subject_id": subject_id,
                "tag_ids": tag_ids,
                "note": note or "",
                "source": source or "",
            },
            status_code=status.HTTP_400_BAD_REQUEST,
        )

    image_paths: list[str] = []
    try:
        for image in clean_images:
            image_paths.append(_save_upload_file(image))
    finally:
        for image in clean_images:
            await image.close()

    try:
        mistake = crud.create_mistake(
            db,
            subject_id=subject_id,
            note=_normalize_text(note),
            source=_normalize_text(source),
            image_paths=image_paths,
            tag_ids=tag_ids,
        )
    except Exception:
        for image_path in image_paths:
            _delete_upload_file(image_path)
        raise

    return RedirectResponse(
        url=request.url_for("mistake_detail", mistake_id=mistake.id),
        status_code=status.HTTP_303_SEE_OTHER,
    )


@router.get("/{mistake_id}", response_class=HTMLResponse, name="mistake_detail")
def mistake_detail(mistake_id: int, request: Request, db: Session = Depends(get_db)) -> HTMLResponse:
    mistake = crud.get_mistake(db, mistake_id)
    if mistake is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Mistake not found.")

    return _render_mistake_detail_page(
        request,
        db,
        mistake,
        edit_mode=request.query_params.get("mode") == "edit",
    )


@router.post("/{mistake_id}", response_model=None)
async def update_mistake(
    mistake_id: int,
    request: Request,
    subject_id: int | None = Form(default=None),
    tag_ids: list[int] = Form(default=[]),
    note: str | None = Form(default=None),
    source: str | None = Form(default=None),
    images: list[UploadFile] | None = File(default=None),
    db: Session = Depends(get_db),
):
    mistake = crud.get_mistake(db, mistake_id)
    if mistake is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Mistake not found.")

    clean_images = [image for image in (images or []) if image.filename]
    validation_error = _validate_mistake_form(db, subject_id=subject_id, tag_ids=tag_ids)
    if validation_error is not None:
        for image in clean_images:
            await image.close()
        return _render_mistake_detail_page(
            request,
            db,
            mistake,
            edit_mode=True,
            edit_error_message=validation_error,
            edit_form_data={
                "subject_id": subject_id,
                "tag_ids": tag_ids,
                "note": note or "",
                "source": source or "",
            },
            status_code=status.HTTP_400_BAD_REQUEST,
        )

    image_paths: list[str] = []
    try:
        for image in clean_images:
            image_paths.append(_save_upload_file(image))
    finally:
        for image in clean_images:
            await image.close()

    try:
        crud.update_mistake(
            db,
            mistake=mistake,
            subject_id=subject_id,
            note=_normalize_text(note),
            source=_normalize_text(source),
            tag_ids=tag_ids,
            image_paths=image_paths,
        )
    except Exception:
        for image_path in image_paths:
            _delete_upload_file(image_path)
        raise

    return RedirectResponse(
        url=f"{request.url_for('mistake_detail', mistake_id=mistake_id)}?updated=1",
        status_code=status.HTTP_303_SEE_OTHER,
    )


@router.delete("/{mistake_id}/images/{image_id}", response_model=None)
def delete_mistake_image(
    mistake_id: int,
    image_id: int,
    db: Session = Depends(get_db),
):
    mistake = crud.get_mistake(db, mistake_id)
    if mistake is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Mistake not found.")

    image = next((item for item in mistake.images if item.id == image_id), None)
    if image is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Image not found.")

    try:
        _delete_upload_file(image.file_path)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid image path.") from exc

    crud.delete_mistake_image(db, image)
    return {"status": "ok"}


@router.delete("/{mistake_id}", response_model=None)
def delete_mistake(
    mistake_id: int,
    request: Request,
    db: Session = Depends(get_db),
):
    mistake = crud.get_mistake(db, mistake_id)
    if mistake is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Mistake not found.")

    image_paths = [image.file_path for image in mistake.images]
    for image_path in image_paths:
        try:
            _delete_upload_file(image_path)
        except ValueError as exc:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid image path.") from exc

    crud.delete_mistake(db, mistake)

    if request.headers.get("hx-request") == "true":
        return HTMLResponse(status_code=status.HTTP_204_NO_CONTENT)

    return RedirectResponse(
        url="/",
        status_code=status.HTTP_303_SEE_OTHER,
    )


@router.post("/{mistake_id}/reviews", response_model=None)
def create_mistake_review(
    mistake_id: int,
    request: Request,
    note: str | None = Form(default=None),
    mastered: str = Form(...),
    db: Session = Depends(get_db),
):
    mistake = crud.get_mistake(db, mistake_id)
    if mistake is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Mistake not found.")

    normalized_note = _normalize_text(note)
    if mastered not in {"0", "1"}:
        return _render_mistake_detail_page(
            request,
            db,
            mistake,
            error_message="请选择本次复习是否已掌握。",
            form_data={
                "note": note or "",
                "mastered": mastered,
            },
            status_code=status.HTTP_400_BAD_REQUEST,
        )

    crud.create_review(
        db,
        mistake_id=mistake_id,
        note=normalized_note,
        mastered=int(mastered),
    )

    return RedirectResponse(
        url=request.url_for("mistake_detail", mistake_id=mistake_id),
        status_code=status.HTTP_303_SEE_OTHER,
    )

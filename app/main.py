from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, Request
from fastapi.responses import HTMLResponse, Response
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session

from app import crud
from app.database import get_db, init_db
from app.query_filters import get_optional_int_query
from app.routes import mistakes, reviews, subjects, tags
from app.templating import BASE_DIR, templates


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="考研错题管理系统",
    version="0.1.0",
    lifespan=lifespan,
)

app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")
app.mount("/uploads", StaticFiles(directory=str(BASE_DIR / "uploads")), name="uploads")
app.include_router(mistakes.router)
app.include_router(tags.router)
app.include_router(subjects.router)
app.include_router(reviews.router)


@app.get("/", response_class=HTMLResponse)
async def index(
    request: Request,
    db: Session = Depends(get_db),
) -> HTMLResponse:
    subject_id = get_optional_int_query(request, "subject_id")
    tag_id = get_optional_int_query(request, "tag_id")
    context = {
        "page_title": "错题列表",
        "mistakes": crud.list_mistakes(db, subject_id=subject_id, tag_id=tag_id),
        "subjects": crud.list_subjects(db),
        "tags": crud.list_tags(db),
        "selected_subject_id": subject_id,
        "selected_tag_id": tag_id,
    }

    template_name = "partials/mistake_list.html" if request.headers.get("hx-request") == "true" else "index.html"
    return templates.TemplateResponse(
        request=request,
        name=template_name,
        context=context,
    )


@app.get("/upload", response_class=HTMLResponse)
async def upload_page(request: Request, db: Session = Depends(get_db)) -> HTMLResponse:
    return templates.TemplateResponse(
        request=request,
        name="upload.html",
        context={
            "page_title": "上传错题",
            "subjects": crud.list_subjects(db),
            "tags": crud.list_tags(db),
            "error_message": None,
            "form_data": {},
        },
    )


@app.get("/health")
async def health_check() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/hybridaction/{_:path}", include_in_schema=False)
async def ignore_embedded_tracker_requests() -> Response:
    # Some embedded browsers/extensions probe this path automatically.
    return Response(status_code=204)

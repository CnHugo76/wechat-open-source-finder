from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, Form, HTTPException, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from wechat_open_source_finder.app.service import SearchService


def create_app(service: SearchService | None = None) -> FastAPI:
    app = FastAPI(title="WeChat Open Source Finder")
    templates = Jinja2Templates(directory=str(Path(__file__).with_name("templates")))
    search_service = service or SearchService()

    static_dir = Path(__file__).with_name("static")
    app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")

    @app.get("/", response_class=HTMLResponse)
    async def index(request: Request) -> HTMLResponse:
        return templates.TemplateResponse(
            request=request,
            name="index.html",
            context={
                "form_data": {"title": "", "content": "", "url": "", "mp_name": ""},
                "outcome": None,
                "error": None,
            },
        )

    @app.post("/search", response_class=HTMLResponse)
    async def search(
        request: Request,
        title: str = Form(default=""),
        content: str = Form(default=""),
        url: str = Form(default=""),
        mp_name: str = Form(default=""),
    ) -> HTMLResponse:
        if not content.strip() and not url.strip():
            raise HTTPException(status_code=422, detail="content or url is required")

        form_data = {
            "title": title,
            "content": content,
            "url": url,
            "mp_name": mp_name,
        }

        try:
            outcome = search_service.run(**form_data)
            error = None
        except Exception as exc:
            outcome = None
            error = str(exc)

        return templates.TemplateResponse(
            request=request,
            name="index.html",
            context={
                "form_data": form_data,
                "outcome": outcome,
                "error": error,
            },
        )

    return app


from __future__ import annotations

from pathlib import Path
from typing import Any

from fastapi import FastAPI, Form, HTTPException, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel

from wechat_open_source_finder.app.service import SearchService
from wechat_open_source_finder.core.result_serializer import outcome_to_dict


class SearchRequest(BaseModel):
    title: str = ""
    content: str = ""
    url: str = ""
    mp_name: str = ""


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

    @app.post("/api/search")
    async def api_search(payload: SearchRequest) -> dict[str, Any]:
        if not payload.content.strip() and not payload.url.strip():
            raise HTTPException(status_code=422, detail="content or url is required")

        try:
            outcome = search_service.run(
                title=payload.title,
                content=payload.content,
                url=payload.url,
                mp_name=payload.mp_name,
            )
        except Exception as exc:
            raise HTTPException(status_code=502, detail=str(exc)) from exc

        return outcome_to_dict(outcome)

    return app


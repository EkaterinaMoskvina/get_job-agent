import os
from contextlib import asynccontextmanager
from pathlib import Path

import psycopg
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from psycopg.rows import dict_row
from starlette.middleware.trustedhost import TrustedHostMiddleware

import messages
from cases import application, evidence, search

ROOT = Path(__file__).parent
templates = Jinja2Templates(directory=ROOT / "templates")


def create_app(
    database_url: str | None = None,
    *,
    source: search.OpeningSource = search.synthetic_openings,
    channel: messages.MessageChannel = messages.simulated_telegram,
    generate_draft: application.DraftGenerator = application.prepared_claims,
) -> FastAPI:
    url = database_url or os.environ["DATABASE_URL"]

    def connect():
        return psycopg.connect(url, row_factory=dict_row)

    @asynccontextmanager
    async def lifespan(app):
        with connect() as conn:
            search.initialize(conn)
            application.initialize(conn)
            messages.initialize(conn)
        yield

    app = FastAPI(lifespan=lifespan)
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=["localhost", "127.0.0.1"])
    app.mount("/static", StaticFiles(directory=ROOT / "static"), name="static")

    @app.get("/")
    def dashboard(request: Request):
        with connect() as conn:
            items = search.openings(conn)
            drafts = application.current_drafts(conn)
        return templates.TemplateResponse(request, "dashboard.html", {
            "openings": items,
            "drafts": drafts,
            "base_resume": evidence.BASE_RESUME,
            "assessments": {
                item.id: evidence.assess(item.requirements) for item in items if item.id in drafts
            },
        })

    @app.post("/openings/{opening_id}/draft")
    def prepare_draft(request: Request, opening_id: str):
        try:
            with connect() as conn:
                opening = search.find_opening(conn, opening_id)
                if not opening:
                    raise HTTPException(404, "Вакансия не найдена")
                application.prepare(conn, opening, generate_draft)
        except evidence.InvalidCitation as error:
            return templates.TemplateResponse(request, "citation_error.html", {
                "opening": opening,
                "claim": str(error),
                "message": "Черновик не сохранён",
            })
        return RedirectResponse(f"/#draft-{opening_id}", status_code=303)

    @app.post("/search")
    def start_search():
        with connect() as conn:
            search.run_search(conn, source)
            channel(conn, messages.Message("search"))
        return RedirectResponse("/", status_code=303)

    @app.get("/telegram")
    def telegram(request: Request):
        with connect() as conn:
            inbox = messages.inbox(conn)
        return templates.TemplateResponse(request, "telegram.html", {"messages": inbox})

    return app

import os
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from pathlib import Path
from uuid import UUID

import psycopg
from fastapi import FastAPI, Form, HTTPException, Request
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from psycopg.rows import dict_row
from starlette.middleware.trustedhost import TrustedHostMiddleware

import messages
from cases import application, evidence, interview, search

ROOT = Path(__file__).parent
templates = Jinja2Templates(directory=ROOT / "templates")


def now() -> datetime:
    return datetime.now(timezone.utc)


def create_app(
    database_url: str | None = None,
    *,
    source: search.OpeningSource = search.synthetic_openings,
    channel: messages.MessageChannel = messages.simulated_telegram,
    generate_draft: application.DraftGenerator = application.prepared_claims,
    generate_plan: interview.PlanGenerator = interview.prepared_practice,
    clock: application.Clock = now,
    deliver: application.Delivery = application.simulate_delivery,
) -> FastAPI:
    url = database_url or os.environ["DATABASE_URL"]

    def connect():
        return psycopg.connect(url, row_factory=dict_row)

    @asynccontextmanager
    async def lifespan(app):
        with connect() as conn:
            search.initialize(conn)
            application.initialize(conn)
            interview.initialize(conn)
            messages.initialize(conn)
        yield

    app = FastAPI(lifespan=lifespan)
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=["localhost", "127.0.0.1"])
    app.mount("/static", StaticFiles(directory=ROOT / "static"), name="static")

    @app.get("/")
    def dashboard(request: Request):
        return show_dashboard(request)

    def show_dashboard(request: Request, invitation_error=None):
        with connect() as conn:
            items = search.openings(conn)
            drafts = application.current_drafts(conn)
            submissions = application.submissions(conn)
            plans = interview.plans(conn)
        return templates.TemplateResponse(request, "dashboard.html", {
            "plans": plans,
            "zones": interview.ZONES,
            "error": invitation_error,
            "priorities": {item.id: interview.priorities(item) for item in items if item.id in plans},
            "now": clock(),
            "submissions": submissions,
            "openings": items,
            "drafts": drafts,
            "base_resume": evidence.BASE_RESUME,
            "assessments": {
                item.id: evidence.assess(item.requirements) for item in items if item.id in drafts
            },
        })

    @app.post("/openings/{opening_id}/invitation")
    def invitation(
        request: Request, opening_id: str,
        date: str = Form(""), time: str = Form(""), zone: str = Form(""),
    ):
        try:
            with connect() as conn:
                submission = application.submissions(conn).get(opening_id)
                if not submission:
                    raise HTTPException(404, "Отправленный отклик не найден")
                opening = search.find_opening(conn, opening_id)
                interview.invite(conn, opening, submission, date, time, zone, clock(), generate_plan)
        except evidence.InvalidCitation as error:
            return templates.TemplateResponse(request, "citation_error.html", {
                "opening": opening,
                "claim": str(error),
                "message": "План не сохранён",
            })
        except interview.InvalidInvitation as error:
            return show_dashboard(request, {
                "opening_id": opening_id, "message": str(error),
                "date": date, "time": time, "zone": zone,
            })
        return RedirectResponse(f"/#interview-{opening_id}", status_code=303)

    @app.post("/openings/{opening_id}/draft")
    def prepare_draft(request: Request, opening_id: str):
        try:
            with connect() as conn:
                opening = search.find_opening(conn, opening_id)
                if not opening:
                    raise HTTPException(404, "Вакансия не найдена")
                if application.prepare(conn, opening, generate_draft):
                    channel(conn, messages.Message("review", opening.id, 1))
        except evidence.InvalidCitation as error:
            return templates.TemplateResponse(request, "citation_error.html", {
                "opening": opening,
                "claim": str(error),
                "message": "Черновик не сохранён",
            })
        return RedirectResponse(f"/#draft-{opening_id}", status_code=303)

    def review_result(opening_id: str | None, version: int):
        anchor = f"#review-{opening_id}-{version}" if opening_id else ""
        return RedirectResponse(f"/telegram{anchor}", status_code=303)

    @app.post("/drafts/{draft_id}/{version}/reject")
    def reject(draft_id: UUID, version: int):
        with connect() as conn:
            opening_id = application.reject(conn, draft_id, version)
        return review_result(opening_id, version)

    @app.post("/drafts/{draft_id}/{version}/approve")
    def approve(draft_id: UUID, version: int):
        with connect() as conn:
            opening_id = application.approve(conn, draft_id, version, clock, deliver)
        return review_result(opening_id, version)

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
            items = search.openings(conn)
            drafts = application.current_drafts(conn)
            submissions = application.submissions(conn)
        return templates.TemplateResponse(request, "telegram.html", {
            "submissions": submissions,
            "utc": timezone.utc,
            "messages": inbox,
            "openings": {item.id: item for item in items},
            "drafts": drafts,
        })

    return app

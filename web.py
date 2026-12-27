import os
import secrets
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from pathlib import Path
from uuid import UUID

import psycopg
from fastapi import FastAPI, Form, Request
from fastapi.responses import PlainTextResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from psycopg.rows import dict_row
from starlette.middleware.trustedhost import TrustedHostMiddleware

import messages
from cases import real_drafts, real_drafts_web, real_interview
from cases import application, application_web, evidence, interview, interview_web
from cases import feeds, feeds_web
from cases import openings, openings_web, resumes, resumes_web, search, search_web

ROOT = Path(__file__).parent
templates = Jinja2Templates(directory=[
    ROOT / "templates",
    ROOT / "cases/job-search/templates",
    ROOT / "cases/job-application/templates",
    ROOT / "cases/interview-preparation/templates",
])
templates.env.filters["requirement_label"] = search.requirement_label


def now() -> datetime:
    return datetime.now(timezone.utc)


def create_app(
    database_url: str | None = None,
    *,
    source: search.OpeningSource = search.synthetic_openings,
    fetch_feed=feeds.fetch,
    channel: messages.MessageChannel = messages.simulated_telegram,
    generate_draft: application.DraftGenerator = application.prepared_claims,
    generate_plan: interview.PlanGenerator = interview.prepared_practice,
    clock: application.Clock = now,
    deliver: application.Delivery = application.simulate_delivery,
) -> FastAPI:
    url = database_url or os.environ["DATABASE_URL"]
    reset_token = secrets.token_urlsafe()

    def connect():
        return psycopg.connect(url, row_factory=dict_row)

    @asynccontextmanager
    async def lifespan(app):
        with connect() as conn:
            search.initialize(conn)
            openings.initialize(conn)
            feeds.initialize(conn)
            openings.expire(conn, clock())
            application.initialize(conn)
            resumes.initialize(conn)
            real_drafts.initialize(conn)
            real_interview.initialize(conn)
            interview.initialize(conn)
            messages.initialize(conn)
        yield

    app = FastAPI(lifespan=lifespan)

    @app.middleware("http")
    async def protect_local_forms(request: Request, call_next):
        if request.method not in {"GET", "HEAD", "OPTIONS"}:
            origin = request.headers.get("origin")
            site = request.headers.get("sec-fetch-site")
            if (origin is not None and origin != str(request.base_url).rstrip("/")) or (
                site is not None and site != "same-origin"
            ):
                return PlainTextResponse("Открой форму в локальном приложении.", status_code=403)
        return await call_next(request)

    app.add_middleware(TrustedHostMiddleware, allowed_hosts=["localhost", "127.0.0.1"])
    app.mount("/static", StaticFiles(directory=ROOT / "static"), name="static")

    @app.get("/")
    def dashboard(request: Request):
        return show_dashboard(request)

    def show_dashboard(
        request: Request, invitation_error=None, *, reset_expired=False, invitation_expired=False,
    ):
        with connect() as conn:
            items = search.openings(conn)
            drafts = application.current_drafts(conn)
            submissions = application.submissions(conn)
            plans = interview.plans(conn)
        return templates.TemplateResponse(request, "dashboard.html", {
            "reset_token": reset_token,
            "reset_expired": reset_expired,
            "invitation_expired": invitation_expired,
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

    @app.post("/reset")
    def reset_demo(request: Request, token: str = Form("")):
        nonlocal reset_token
        if token != reset_token:
            return show_dashboard(request, reset_expired=True)
        with connect() as conn:
            conn.execute("""
                TRUNCATE ONLY interview_plans, ONLY submissions, ONLY approvals,
                         ONLY draft_versions, ONLY drafts, ONLY openings, ONLY messages
            """)
        reset_token = secrets.token_urlsafe()
        return RedirectResponse("/", status_code=303)

    openings_web.register_routes(app, connect, templates)
    feeds_web.register_routes(app, connect, templates, fetch_feed, clock)
    real_drafts_web.register_routes(app, connect, templates, clock)
    resumes_web.register_routes(app, connect, templates)
    search_web.register_routes(app, connect, source, channel)
    application_web.register_routes(app, connect, templates, channel, generate_draft, clock, deliver)
    interview_web.register_routes(app, connect, templates, show_dashboard, generate_plan, clock)

    @app.get("/telegram")
    def telegram(request: Request, unavailable: UUID | None = None):
        with connect() as conn:
            # Keep messages and their version links consistent during concurrent edits.
            conn.isolation_level = psycopg.IsolationLevel.REPEATABLE_READ
            inbox = messages.inbox(conn)
            items = search.openings(conn)
            versions = application.review_versions(conn)
            submissions = application.submissions(conn)
        drafts = {draft.opening_id: draft for draft in versions}
        return templates.TemplateResponse(request, "telegram.html", {
            "unavailable": unavailable,
            "latest": next((d for d in drafts.values() if d.draft_id == unavailable), None),
            "submissions": submissions,
            "utc": timezone.utc,
            "messages": inbox,
            "openings": {item.id: item for item in items},
            "drafts": drafts,
            "versions": {(draft.opening_id, draft.version): draft for draft in versions},
        })

    return app

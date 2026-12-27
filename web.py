import os
import secrets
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
templates.env.filters["requirement_label"] = search.requirement_label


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
    reset_token = secrets.token_urlsafe()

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

    @app.post("/drafts/{draft_id}/invitation")
    def invitation(
        request: Request, draft_id: UUID,
        date: str = Form(""), time: str = Form(""), zone: str = Form(""),
    ):
        try:
            with connect() as conn:
                submission = application.submission_for_draft(conn, draft_id)
                if not submission:
                    return show_dashboard(request, invitation_expired=True)
                opening_id = submission.opening_id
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

    def review_result(draft_id: UUID, opening_id: str | None, version: int):
        if not opening_id:
            return RedirectResponse(f"/telegram?unavailable={draft_id}#review-notice", status_code=303)
        return RedirectResponse(f"/telegram#review-{opening_id}-{version}", status_code=303)

    @app.get("/drafts/{draft_id}/{version}/edit")
    def edit(request: Request, draft_id: UUID, version: int):
        with connect() as conn:
            draft = application.lock_current(conn, draft_id, version)
            if not draft:
                return review_result(draft_id, None, version)
            opening = search.find_opening(conn, draft.opening_id)
        return templates.TemplateResponse(request, "edit.html", {
            "opening": opening,
            "draft": draft,
        })

    @app.post("/drafts/{draft_id}/{version}/edit")
    def save_edit(
        draft_id: UUID, version: int, resume: str = Form(), cover_letter: str = Form()
    ):
        with connect() as conn:
            saved = application.revise(conn, draft_id, version, resume, cover_letter)
            if not saved:
                return review_result(draft_id, None, version)
            opening_id, saved_version = saved
            channel(conn, messages.Message("review", opening_id, saved_version))
        return review_result(draft_id, opening_id, saved_version)

    @app.post("/drafts/{draft_id}/{version}/reject")
    def reject(draft_id: UUID, version: int):
        with connect() as conn:
            opening_id = application.reject(conn, draft_id, version)
        return review_result(draft_id, opening_id, version)

    @app.post("/drafts/{draft_id}/{version}/approve")
    def approve(draft_id: UUID, version: int):
        with connect() as conn:
            opening_id = application.approve(conn, draft_id, version, clock, deliver)
        return review_result(draft_id, opening_id, version)

    @app.post("/search")
    def start_search():
        with connect() as conn:
            search.run_search(conn, source)
            channel(conn, messages.Message("search"))
        return RedirectResponse("/", status_code=303)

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

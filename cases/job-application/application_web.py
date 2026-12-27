from uuid import UUID

from fastapi import FastAPI, Form, HTTPException, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates

import messages
from cases import application, evidence, search


def register_routes(
    app: FastAPI, connect, templates: Jinja2Templates, channel: messages.MessageChannel,
    generate_draft: application.DraftGenerator, clock: application.Clock, deliver: application.Delivery,
):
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

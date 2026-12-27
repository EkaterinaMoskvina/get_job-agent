from uuid import UUID

from fastapi import FastAPI, Form, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates

from cases import application, evidence, interview, search


def register_routes(
    app: FastAPI, connect, templates: Jinja2Templates, show_dashboard,
    generate_plan: interview.PlanGenerator, clock: application.Clock,
):
    @app.post("/drafts/{draft_id}/invitation")
    def invitation(
        request: Request, draft_id: UUID,
        date: str = Form(""), time: str = Form(""), zone: str = Form(""),
    ):
        try:
            with connect() as conn:
                submission = application.submission_for_draft(conn, draft_id)
                if submission:
                    opening = search.find_opening(conn, submission.opening_id)
                    interview.invite(conn, opening, submission, date, time, zone, clock(), generate_plan)
            if not submission:
                return show_dashboard(request, invitation_expired=True)
        except evidence.InvalidCitation as error:
            return templates.TemplateResponse(request, "citation_error.html", {
                "opening": opening,
                "claim": str(error),
                "message": "План не сохранён",
            })
        except interview.InvalidInvitation as error:
            return show_dashboard(request, {
                "opening_id": submission.opening_id, "message": str(error),
                "date": date, "time": time, "zone": zone,
            })
        return RedirectResponse(f"/#interview-{submission.opening_id}", status_code=303)

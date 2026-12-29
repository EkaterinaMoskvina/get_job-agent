from uuid import UUID

from fastapi import FastAPI, Form, HTTPException, Request
from fastapi.responses import RedirectResponse

from cases import interview, real_drafts, real_interview


def plan_context(conn, opening_id, now):
    plan = real_interview.get(conn, opening_id)
    return {
        "plan": plan, "now": now, "zones": interview.ZONES,
        "urgent": plan and (plan.starts_at - now).total_seconds() < 86400,
    }


def register_routes(app: FastAPI, connect, clock, show_receipt):
    @app.post("/jobs/{opening_id:uuid}/invitation")
    def invite(request: Request, opening_id: UUID, date: str = Form(""),
               time: str = Form(""), zone: str = Form("")):
        try:
            with connect() as conn:
                submitted = real_drafts.submission(conn, opening_id)
                if not submitted:
                    raise HTTPException(404, "Отклик ещё не отмечен")
                if not real_interview.get(conn, opening_id):
                    start = interview.interview_time(date, time, zone, clock())
                    real_interview.save(conn, opening_id, start, zone)
        except interview.InvalidInvitation as error:
            return show_receipt(request, opening_id, str(error), {
                "date": date, "time": time, "zone": zone,
            })
        return RedirectResponse(f"/jobs/{opening_id}/submission#interview", status_code=303)

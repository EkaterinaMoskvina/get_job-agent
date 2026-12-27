from uuid import UUID

from fastapi import FastAPI, Form, HTTPException, Request
from fastapi.responses import PlainTextResponse, RedirectResponse

from cases import interview, openings, real_drafts, real_interview, resumes, tailoring


def register_routes(app: FastAPI, connect, templates, clock):
    def lookup(conn, opening_id):
        opening = openings.get(conn, opening_id)
        if not opening:
            raise HTTPException(404, "Вакансия не найдена")
        return opening

    @app.get("/jobs/{opening_id:uuid}/drafts")
    def compare(request: Request, opening_id: UUID):
        with connect() as conn:
            opening = lookup(conn, opening_id)
            latest = real_drafts.get(conn, opening_id)
            profiles = resumes.all_resumes(conn)
        choices = [tailoring.compare(opening, profile) for profile in profiles]
        choices.sort(key=lambda choice: len(choice.shared), reverse=True)
        return templates.TemplateResponse(request, "compare.html", {
            "opening": opening, "focus": tailoring.focus(opening),
            "choices": choices, "latest": latest.version if latest else 0,
        })

    @app.post("/jobs/{opening_id:uuid}/drafts")
    def select(request: Request, opening_id: UUID, resume_id: UUID = Form(), expected: int = Form()):
        with connect() as conn:
            opening = lookup(conn, opening_id)
            if opening.expired:
                raise HTTPException(409, "Срок вакансии истёк")
            profile = resumes.find_resume(conn, resume_id)
            if not profile:
                raise HTTPException(404, "Резюме не найдено")
            resume, letter = tailoring.prepare(opening, tailoring.compare(opening, profile))
            draft = real_drafts.append(conn, opening_id, expected, resume_id, resume, letter)
        return saved(request, opening_id, draft)

    def saved(request, opening_id, draft):
        if not draft:
            return templates.TemplateResponse(request, "draft_conflict.html", {"opening_id": opening_id})
        return RedirectResponse(f"/jobs/{opening_id}/drafts/{draft.version}", status_code=303)

    @app.get("/jobs/{opening_id:uuid}/drafts/{version:int}")
    def review(request: Request, opening_id: UUID, version: int):
        return show(request, opening_id, version)

    def read(conn, opening_id, version):
        draft = real_drafts.get(conn, opening_id, version)
        if not draft:
            raise HTTPException(404, "Версия не найдена")
        return draft

    def show(request, opening_id, version, error="", edits=None):
        with connect() as conn:
            opening = lookup(conn, opening_id)
            draft = read(conn, opening_id, version)
            latest = real_drafts.get(conn, opening_id)
            profile = resumes.find_resume(conn, draft.resume_id)
            submitted = real_drafts.submission(conn, opening_id)
        return templates.TemplateResponse(request, "real_draft.html", {
            "submitted": submitted,
            "opening": opening, "draft": draft, "latest": latest.version,
            "choice": tailoring.compare(opening, profile), "error": error, "edits": edits or draft,
        })

    @app.post("/jobs/{opening_id:uuid}/drafts/{version:int}")
    def edit(request: Request, opening_id: UUID, version: int,
             resume: str = Form(""), letter: str = Form("")):
        if any(not value.strip() or "\0" in value for value in (resume, letter)):
            return show(request, opening_id, version,
                        "Заполни оба документа и удали нулевые символы.",
                        {"resume": resume, "letter": letter})
        with connect() as conn:
            if lookup(conn, opening_id).expired:
                raise HTTPException(409, "Срок вакансии истёк")
            previous = read(conn, opening_id, version)
            draft = real_drafts.append(conn, opening_id, version, previous.resume_id, resume, letter)
        return saved(request, opening_id, draft)

    @app.get("/jobs/{opening_id:uuid}/drafts/{version:int}/submission")
    def confirm(request: Request, opening_id: UUID, version: int):
        with connect() as conn:
            opening = lookup(conn, opening_id)
            draft = read(conn, opening_id, version)
            if real_drafts.submission(conn, opening_id):
                return RedirectResponse(f"/jobs/{opening_id}/submission", status_code=303)
            if opening.expired or real_drafts.get(conn, opening_id) != draft:
                return saved(request, opening_id, None)
        return templates.TemplateResponse(request, "real_submission.html", {
            "opening": opening, "draft": draft,
        })

    @app.post("/jobs/{opening_id:uuid}/drafts/{version:int}/submission")
    def record(request: Request, opening_id: UUID, version: int):
        with connect() as conn:
            opening = lookup(conn, opening_id)
            draft = read(conn, opening_id, version)
            profile = resumes.find_resume(conn, draft.resume_id)
            if opening.expired or not real_drafts.record_submission(
                conn, opening_id, version, clock(), real_interview.topics(opening, draft, profile)
            ):
                return saved(request, opening_id, None)
        return RedirectResponse(f"/jobs/{opening_id}/submission", status_code=303)

    @app.get("/jobs/{opening_id:uuid}/submission")
    def receipt(request: Request, opening_id: UUID):
        return show_receipt(request, opening_id)

    def show_receipt(request, opening_id, error=None, entered=None):
        with connect() as conn:
            opening = lookup(conn, opening_id)
            submitted = real_drafts.submission(conn, opening_id)
            if not submitted:
                raise HTTPException(404, "Отклик ещё не отмечен")
            plan = real_interview.get(conn, opening_id)
        now = clock()
        return templates.TemplateResponse(request, "real_submission.html", {
            "opening": opening, "draft": submitted, "plan": plan, "now": now,
            "zones": interview.ZONES, "error": error, "entered": entered or {},
            "urgent": plan and (plan.starts_at - now).total_seconds() < 86400,
        })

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

    @app.get("/jobs/{opening_id:uuid}/drafts/{version:int}/{document}.txt")
    def download(opening_id: UUID, version: int, document: str):
        if document not in ("resume", "letter"):
            raise HTTPException(404, "Документ не найден")
        with connect() as conn:
            draft = read(conn, opening_id, version)
        return PlainTextResponse(draft.resume if document == "resume" else draft.letter, headers={
            "Content-Disposition": f'attachment; filename="{document}-v{version}.txt"',
            "X-Content-Type-Options": "nosniff",
            "Cache-Control": "no-store",
        })

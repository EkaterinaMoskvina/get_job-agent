from uuid import UUID

from fastapi import FastAPI, Form, HTTPException, Request
from fastapi.responses import RedirectResponse

from cases import openings, real_drafts


def register_routes(app: FastAPI, connect, templates):
    @app.get("/jobs")
    def jobs(request: Request):
        with connect() as conn:
            items = openings.list_openings(conn)
        return templates.TemplateResponse(request, "jobs.html", {"jobs": items})

    def invalid(request, opening, error):
        with connect() as conn:
            items = openings.list_openings(conn)
        return templates.TemplateResponse(request, "jobs.html", {
            "jobs": items, "error": error, "post": opening,
        })

    @app.post("/jobs/review")
    def review(request: Request, source: str = Form(""), original: str = Form(""),
               link: str = Form("")):
        link = link.strip()
        opening = openings.Opening(source, original, link)
        if error := openings.validation_error(opening):
            return invalid(request, opening, error)
        return templates.TemplateResponse(request, "review_job.html", {
            "source": source, "original": original, "link": link,
            "labels": openings.LABELS, "values": openings.extract(original),
        })

    @app.post("/jobs")
    def save(
        request: Request, source: str = Form(""), original: str = Form(""), link: str = Form(""),
        title: str = Form(""), employer: str = Form(""), duties: str = Form(""),
        requirements: str = Form(""), remote: str = Form(""),
        geography: str = Form(""), pay: str = Form(""),
    ):
        opening = openings.Opening(source, original, link.strip(), title, employer, duties,
                                   requirements, remote, geography, pay)
        if error := openings.validation_error(opening):
            return invalid(request, opening, error)
        with connect() as conn:
            opening_id, created = openings.save(conn, opening)
        notice = "" if created else "?duplicate=1"
        return RedirectResponse(f"/jobs/{opening_id}{notice}", status_code=303)

    @app.get("/jobs/{opening_id:uuid}")
    def job(request: Request, opening_id: UUID):
        with connect() as conn:
            opening = openings.get(conn, opening_id)
            submitted = real_drafts.submission(conn, opening_id)
        if not opening:
            raise HTTPException(404, "Вакансия не найдена")
        return templates.TemplateResponse(request, "job.html", {
            "opening": opening, "labels": openings.LABELS,
            "submitted": submitted,
        })

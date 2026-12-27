from uuid import UUID

from fastapi import FastAPI, Form, HTTPException, Request
from fastapi.responses import RedirectResponse

from cases import feeds, openings, real_drafts


def register_routes(app: FastAPI, connect, templates):
    @app.get("/jobs")
    def jobs(request: Request):
        return show_jobs(request)

    def show_jobs(request, opening=None, error=None):
        with connect() as conn:
            items = openings.list_openings(conn)
        return templates.TemplateResponse(request, "jobs.html", {
            "jobs": items, "error": error, "post": opening,
            "sources": {provider.name for provider in feeds.PROVIDERS},
        })

    @app.post("/jobs/review")
    def review(request: Request, source: str = Form(""), original: str = Form(""),
               link: str = Form("")):
        link = link.strip()
        opening = openings.Opening(source=source, original=original, link=link)
        if error := openings.validation_error(opening):
            return show_jobs(request, opening, error)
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
        opening = openings.Opening(
            source=source, original=original, link=link.strip(), title=title, employer=employer,
            duties=duties, requirements=requirements, remote=remote, geography=geography, pay=pay,
        )
        if error := openings.validation_error(opening):
            return show_jobs(request, opening, error)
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

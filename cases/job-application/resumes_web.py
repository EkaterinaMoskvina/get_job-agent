from pathlib import PureWindowsPath

from fastapi import FastAPI, Form, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from starlette.concurrency import run_in_threadpool
from starlette.datastructures import UploadFile
from starlette.formparsers import MultiPartException, MultiPartParser

from cases import resumes


def register_routes(app: FastAPI, connect, templates: Jinja2Templates):
    def show(request, errors=(), name="", text=""):
        with connect() as conn:
            entries = resumes.all_resumes(conn)
        return templates.TemplateResponse(request, "resumes.html", {
            "entries": entries, "errors": errors, "name": name, "text": text,
        })

    @app.get("/resumes")
    def library(request: Request):
        return show(request)

    def store(entries):
        with connect() as conn:
            resumes.save(conn, entries)
        return RedirectResponse("/resumes", status_code=303)

    @app.post("/resumes", max_body_size=2 * 1024**2)
    def paste(request: Request, name: str = Form(""), text: str = Form("")):
        try:
            entry = resumes.profile(name, text)
        except resumes.InvalidResume as error:
            return show(request, [str(error)], name, text)
        return store([entry])

    @app.post("/resumes/upload")
    async def upload(request: Request):
        async def bounded_stream():
            total = 0
            async for chunk in request.stream():
                total += len(chunk)
                if total > 21 * 1024**2:
                    raise MultiPartException("Oversized upload")
                yield chunk

        parser = MultiPartParser(request.headers, bounded_stream(), max_files=10, max_fields=2)
        parser.spool_max_size = 21 * 1024**2  # Keep the bounded upload in memory.
        try:
            form = await parser.parse()
        except (MultiPartException, KeyError, ValueError):
            return await run_in_threadpool(show, request, ["Выбери до 10 файлов общим размером до 20 МБ."])
        try:
            return await run_in_threadpool(import_files, request, form)
        finally:
            await form.close()

    def import_files(request, form):
        files = [f for f in form.getlist("files") if isinstance(f, UploadFile) and f.filename]
        name = form.get("name", "")
        if not files or not isinstance(name, str):
            return show(request, ["Выбери файлы для загрузки."])
        if sum(f.size for f in files) > 20 * 1024**2:
            return show(request, ["Выбери файлы общим размером до 20 МБ."])
        entries, errors = [], []
        for file in files:
            path = PureWindowsPath(file.filename)
            try:
                if file.size > 5 * 1024**2:
                    raise resumes.InvalidResume("Выбери файл до 5 МБ.")
                text = resumes.extract(path.suffix.lower(), file.file)
                title = name if name.strip() and len(files) == 1 else path.stem
                entries.append(resumes.profile(title, text))
            except resumes.InvalidResume as error:
                errors.append(f"{path.name} — {error}")
        if errors:
            return show(request, errors)
        return store(entries)

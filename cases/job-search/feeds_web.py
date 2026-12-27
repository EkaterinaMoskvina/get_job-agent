import re
from dataclasses import dataclass, field
from threading import Lock
from urllib.error import HTTPError
from uuid import uuid4

from fastapi import Form, Request

from cases import feeds, openings


@dataclass
class Collection:
    keywords: str
    geo: str
    country: str
    token: str = field(default_factory=lambda: uuid4().hex)
    step: int = 0
    busy: bool = False
    stopped: bool = False
    added: int = 0
    duplicates: int = 0
    failed: int = 0
    skipped: int = 0
    notes: list[str] = field(default_factory=list)

    @property
    def active(self):
        return not self.stopped and self.step < 2


def register_routes(app, connect, templates, fetch, clock):
    # One candidate, one local server. Never hold the lock over a network call.
    run = None
    lock = Lock()

    def show(request, *, advance=False, error=None):
        return templates.TemplateResponse(request, "find.html", {
            "run": run, "advance": advance, "error": error,
        })

    @app.get("/jobs/find")
    def find(request: Request):
        return show(request)

    @app.post("/jobs/find")
    def start(request: Request, keywords: str = Form(""), geo: str = Form(""),
              country: str = Form("")):
        nonlocal run
        with lock:
            if run and run.active:
                return show(request)
            keywords, geo, country = keywords.strip(), geo.strip().lower(), country.strip().upper()
            if (not 2 <= len(keywords) <= 140 or not keywords.isprintable()
                    or any(len(tag.strip()) < 2 for tag in keywords.split(","))):
                return show(request, error="Введи от 2 до 140 символов. Минимум два на каждый запрос.")
            if geo and not re.fullmatch("[a-z0-9-]{2,60}", geo):
                return show(request, error="Укажи регион Jobicy латиницей, например canada.")
            if country and not re.fullmatch("[A-Z]{2}", country):
                return show(request, error="Укажи две латинские буквы кода страны, например CA.")
            run = Collection(keywords, geo, country)
            return show(request, advance=True)

    @app.post("/jobs/find/stop")
    def stop(request: Request, token: str = Form()):
        with lock:
            if run and run.active and token == run.token:
                run.stopped = True
            return show(request)

    @app.post("/jobs/find/next")
    def next_page(request: Request, token: str = Form(), step: int = Form()):
        with lock:
            current = run
            if (not current or not current.active or current.busy
                    or token != current.token or step != current.step):
                return show(request)
            current.busy = True
        try:
            if step == 0:
                source, url = "Jobicy", feeds.JOBICY
                params = {"count": 10, "tag": current.keywords}
                if current.geo:
                    params["geo"] = current.geo
            else:
                source, url = "Himalayas", feeds.HIMALAYAS
                params = {"q": current.keywords}
                if current.country:
                    params["country"] = current.country
            with connect() as conn:
                retry = feeds.reserve(conn, source, params, clock())
            if retry:
                current.notes.append(f"{source} · Следующий запрос после {retry:%d.%m %H:%M %z}")
            result = {"jobs": []} if retry else fetch(url, params)
            if (not isinstance(result, dict) or result.get("success") is False
                    or not isinstance(result.get("jobs"), list)):
                raise ValueError
            if not retry:
                current.notes.append(f"{source} · Получено для проверки: {len(result['jobs'][:10])}")
            for item in result["jobs"][:10]:
                try:
                    listing = feeds.read_item(source, item, clock())
                except (ValueError, KeyError, TypeError, OSError, OverflowError, AttributeError):
                    current.failed += 1
                    continue
                if not listing:
                    current.skipped += 1
                    continue
                key, opening, expiry = listing
                with lock:
                    if current.stopped:
                        break
                    with connect() as conn:
                        _, created = openings.save(conn, opening, feed_key=key, expires_at=expiry)
                    if created:
                        current.added += 1
                    else:
                        current.duplicates += 1
        except HTTPError as exc:
            current.failed += 1
            current.notes.append(f"{source} · Ошибка HTTP {exc.code}. Попробуй позже.")
            if exc.code in (429, 503):
                with connect() as conn:
                    feeds.backoff(conn, source, clock(), exc.headers.get("retry-after", ""))
        except (feeds.Error, ValueError, OSError):
            current.failed += 1
            current.notes.append(f"{source} · Ошибка загрузки. Попробуй позже.")
        finally:
            with lock:
                current.step += 1
                current.busy = False
        return show(request, advance=current is run)

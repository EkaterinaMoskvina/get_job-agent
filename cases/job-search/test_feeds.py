from datetime import datetime, timedelta, timezone
from urllib.error import HTTPError

from testing import page, press


JOBICY = "https://jobicy.com/api/jobs"
HIMALAYAS = "https://himalayas.app/jobs/api/search"
POST = {
    "id": 123, "url": "https://jobicy.com/jobs/example",
    "jobTitle": "Data Analyst", "companyName": "Example", "jobGeo": "Canada",
    "jobDescription": "<p>Requirements: SQL</p><img src=x>",
    "expiryDate": None,
}


def start(client):
    jobs = page(client.get("/jobs"))
    search = page(client.get(jobs.find("a", string="Найти удалённые вакансии")["href"]))
    return press(client, search, "Начать поиск", keywords="data analyst",
                 geo="canada", country="CA")


def test_stop_after_jobicy_keeps_saved_opening_and_blocks_stale_requests(client_factory):
    def feed(url, params):
        assert url == JOBICY and params == {"count": 10, "tag": "data analyst", "geo": "canada"}
        return {"jobs": [POST]}

    with client_factory(fetch_feed=feed) as client:
        progress = press(client, start(client), "Продолжить поиск")
        assert "Новых: 1" in progress.main.text
        stopped = press(client, progress, "Остановить поиск")
        assert "Поиск остановлен" in stopped.main.text
        stale = press(client, progress, "Продолжить поиск")
        assert "Поиск остановлен" in stale.main.text
        listing = page(client.get("/jobs")).find("a", string="Data Analyst")
        job = page(client.get(listing["href"]))
        assert job.find("a", href=POST["url"]) and "Jobicy" in job.main.text
        assert "Canada" in job.main.text and "SQL" in job.main.text
        assert not job.img


JOB = {
    "guid": "https://himalayas.app/companies/example/jobs/analyst",
    "applicationLink": "https://example.org/careers?id=42&ref=himalayas",
    "title": "Risk Analyst", "companyName": "Example",
    "description": "<p>Review data.</p>", "locationRestrictions": ["Canada"],
    "expiryDate": 4070908800,
}


def finish(client):
    return press(client, press(client, start(client), "Продолжить поиск"), "Продолжить поиск")


def test_two_feeds_repeat_and_cooldown_across_restart(client_factory):
    now = datetime.now(timezone.utc)

    def feed(url, params):
        if url == JOBICY:
            return {"jobs": [POST, dict(POST, url=POST["url"] + "-renamed")]}
        assert url == HIMALAYAS and params == {"q": "data analyst", "country": "CA"}
        return {"jobs": [JOB]}

    with client_factory(fetch_feed=feed, clock=lambda: now) as client:
        result = finish(client)
        assert "Новых: 2" in result.main.text and "Повторов: 1" in result.main.text
        listings = page(client.get("/jobs"))
        assert listings.find("a", href=JOB["guid"], string="Himalayas")
        assert listings.find("a", href=POST["url"], string="Jobicy")
        link = listings.find("a", string="Risk Analyst")
        detail = page(client.get(link["href"]))
        assert detail.find("a", href=JOB["applicationLink"])
        assert detail.find("a", href=JOB["guid"])
        assert "Не указано" in detail.main.text and "Himalayas" in detail.main.text

    with client_factory(fetch_feed=feed, clock=lambda: now) as client:
        assert "Следующий запрос" in finish(client).main.text
        now += timedelta(hours=2)
        assert "Повторов: 3" in finish(client).main.text
        assert len(page(client.get("/jobs")).select("article")) == 2


def test_partial_results_bad_records_and_expiration(client_factory):
    def feed(url, params):
        if url == JOBICY:
            raise TimeoutError("do not display")
        return {"jobs": [
            JOB, None, dict(JOB, applicationLink="javascript:alert(1)"),
            dict(JOB, title="Hybrid analyst"), dict(JOB, description="On-site only"),
            dict(JOB, expiryDate=1234), dict(JOB, status="closed"),
        ]}

    with client_factory(fetch_feed=feed) as client:
        report = finish(client)
        assert "Jobicy · Ошибка" in report.main.text and "do not display" not in report.text
        assert "Ошибок: 3" in report.main.text and "Пропущено: 4" in report.main.text
        assert "Новых: 1" in report.main.text
        detail = page(client.get("/jobs")).find("a", string="Risk Analyst")["href"]

    with client_factory(fetch_feed=feed, clock=lambda: datetime(2101, 1, 1, tzinfo=timezone.utc)) as client:
        expired = page(client.get(detail))
        assert "Срок вакансии истёк" in expired.main.text
        assert "Review data" not in expired.text and not expired.find("a", href=JOB["guid"])


def test_changed_filters_and_salary_units(client_factory):
    def feed(url, params):
        if url == JOBICY:
            if "geo" in params:
                return {"jobs": []}
            return {"jobs": [dict(POST, salaryMin=85000, salaryMax=97000,
                                  salaryCurrency="CAD", salaryPeriod="yearly")]}
        if "country" in params:
            return {"jobs": []}
        return {"jobs": [dict(JOB, maxSalary=50, salaryPeriod="hourly")]}

    with client_factory(fetch_feed=feed) as client:
        first = finish(client)
        run = press(client, first, "Начать поиск", keywords="analyst")
        report = press(client, press(client, run, "Продолжить поиск"), "Продолжить поиск")
        assert "Новых: 2" in report.main.text
        jobs = page(client.get("/jobs"))
        assert "85000–97000 CAD · yearly" in jobs.main.text
        assert "до 50 · hourly" in jobs.main.text and "USD" not in jobs.main.text


def test_invalid_filters_and_provider_backoff(client_factory):
    def feed(url, params):
        if url == JOBICY:
            assert params.get("tag") == "data analyst"
            raise HTTPError(url, 429, "Rate limited", {"retry-after": "7200"}, None)
        return {"jobs": []}

    with client_factory(fetch_feed=feed) as client:
        for invalid in ({"keywords": "  "}, {"keywords": "analyst", "country": "Canada"}):
            assert page(client.post("/jobs/find", data=invalid)).select_one("[role=alert]")
        first = finish(client)
        assert "429" in first.main.text
        other = press(client, first, "Начать поиск", keywords="tester")
        paused = press(client, other, "Продолжить поиск")
        assert "Jobicy · Следующий запрос" in paused.main.text


def test_explicit_work_arrangements_override_remote_feed(client_factory):
    def feed(url, params):
        if url == JOBICY:
            return {"jobs": [dict(POST, jobDescription="Work format: Office")]}
        return {"jobs": [
            dict(JOB, description="This role is 100% onsite."),
            dict(JOB, guid=JOB["guid"] + "-remote", title="Remote Analyst",
                 description="No hybrid work. Fully remote."),
        ]}

    with client_factory(fetch_feed=feed) as client:
        report = finish(client)
        assert "Пропущено: 2" in report.main.text
        listings = page(client.get("/jobs"))
        assert [a.text for a in listings.select("article h2 a")] == ["Remote Analyst"]

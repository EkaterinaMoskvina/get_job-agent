"""One small page per remote jobs API, on explicit request."""

import hashlib
import json
import re
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from urllib.error import HTTPError

from bs4 import BeautifulSoup
from playwright.sync_api import Error, sync_playwright

from cases import openings


PAGE_SIZE = 10


def initialize(conn):
    conn.execute("""
        CREATE TABLE IF NOT EXISTS feed_limits (
            source text PRIMARY KEY, next_request timestamptz NOT NULL
        )
    """)


def reserve(conn, source, params, now):
    digest = hashlib.sha256(json.dumps(params, sort_keys=True).casefold().encode()).hexdigest()
    key = f"{source}:{digest}"
    conn.execute("DELETE FROM feed_limits WHERE next_request <= %s", (now,))
    paused = conn.execute("SELECT next_request FROM feed_limits WHERE source = %s",
                          (source,)).fetchone()
    if paused:
        return paused["next_request"]
    claimed = conn.execute("""
        INSERT INTO feed_limits VALUES (%s, %s)
        ON CONFLICT (source) DO UPDATE SET next_request = excluded.next_request
        WHERE feed_limits.next_request <= %s RETURNING source
    """, (key, now + timedelta(hours=1), now)).fetchone()
    if not claimed:
        return conn.execute("SELECT next_request FROM feed_limits WHERE source = %s",
                            (key,)).fetchone()["next_request"]


def backoff(conn, source, now, retry_after):
    try:
        if retry_after.isdigit():
            until = now + timedelta(seconds=int(retry_after))
        else:
            until = parsedate_to_datetime(retry_after).astimezone(timezone.utc)
    except (ValueError, TypeError, OverflowError):
        until = now + timedelta(hours=1)
    conn.execute("""
        INSERT INTO feed_limits VALUES (%s, %s)
        ON CONFLICT (source) DO UPDATE SET next_request =
            GREATEST(feed_limits.next_request, excluded.next_request)
    """, (source, until))


def fetch(url, params):
    with sync_playwright() as driver:
        context = driver.request.new_context(extra_http_headers={"Accept": "application/json"})
        try:
            response = context.get(url, params=params, timeout=10000, max_redirects=0)
            if response.status != 200:
                raise HTTPError(url, response.status, "Feed unavailable", response.headers, None)
            return response.json()
        finally:
            context.dispose()


NEGATED_FORMAT = re.compile(
    r"\b(?:(?:no|not|without)\s+(?:hybrid|on[- ]?site)|(?:не|без)\s+гибрид\w*)\b", re.I,
)
NON_REMOTE = re.compile(
    r"\b(hybrid|on[- ]?site|in[- ]office only|not (?:fully )?remote|"
    r"office attendance required|гибрид\w*|только в офисе)\b", re.I,
)


def requires_office(text, work_format):
    return (work_format.casefold().rstrip(".") in {"офис", "office", "in-office"}
            or NON_REMOTE.search(NEGATED_FORMAT.sub("", text)))


def salary(low, high, currency, period):
    if low is None and high is None:
        return ""
    if low is None:
        amount = f"до {high}"
    elif high is None:
        amount = f"от {low}"
    else:
        amount = f"{low}–{high}"
    if currency:
        amount += f" {currency}"
    if period:
        amount += f" · {period}"
    return amount


class Jobicy:
    name = "Jobicy"
    url = "https://jobicy.com/api/jobs"
    directory = "https://jobicy.com/jobs"
    coverage = "охватывает последние 7 дней с задержкой в 3 часа."
    location = "geo"
    label = "Регион"
    example = "canada"
    default = "все регионы"

    def params(self, keywords, location):
        params = {"count": PAGE_SIZE, "tag": keywords}
        if location:
            params[self.location] = location
        return params

    def expiry(self, value):
        return datetime.fromisoformat(value).astimezone(timezone.utc)

    def parse(self, item):
        if not isinstance(item["id"], int) or not item["url"].startswith("https://jobicy.com/jobs/"):
            raise ValueError
        return f"jobicy:{item['id']}", opening(
            source=self.name, title=item["jobTitle"], description=item["jobDescription"],
            link=item["url"], employer=item.get("companyName") or "",
            geography=item.get("jobGeo") or "", application_link="",
            pay=salary(item.get("salaryMin"), item.get("salaryMax"), item.get("salaryCurrency"),
                       item.get("salaryPeriod")),
        )


class Himalayas:
    name = "Himalayas"
    url = "https://himalayas.app/jobs/api/search"
    directory = "https://himalayas.app/jobs"
    coverage = "обновляет ответы раз в час или реже."
    location = "country"
    label = "Страна"
    example = "CA"
    default = "все страны"

    def params(self, keywords, location):
        params = {"q": keywords}
        if location:
            params[self.location] = location
        return params

    def expiry(self, value):
        return datetime.fromtimestamp(value, timezone.utc)

    def parse(self, item):
        if not item["guid"].startswith("https://himalayas.app/companies/") or not item["applicationLink"]:
            raise ValueError
        return item["guid"], opening(
            source=self.name, title=item["title"], description=item["description"],
            link=item["guid"], employer=item.get("companyName") or "",
            geography=", ".join(item.get("locationRestrictions") or []),
            application_link=item["applicationLink"],
            pay=salary(item.get("minSalary"), item.get("maxSalary"), item.get("currency"),
                       item.get("salaryPeriod")),
        )


PROVIDERS = (Jobicy(), Himalayas())


def opening(*, source, title, description, link, employer, geography, application_link, pay):
    if not all(isinstance(s, str) for s in (title, description, geography, application_link, employer)):
        raise ValueError
    text = BeautifulSoup(description, "html.parser").get_text("\n", strip=True)
    parsed = openings.extract(text)
    if requires_office(title + "\n" + text, parsed.get("remote", "")):
        return None
    result = openings.Opening(
        source=source, original=text, link=link, title=title, employer=employer,
        duties=parsed.get("duties", ""), requirements=parsed.get("requirements", ""),
        remote="Удалённо по данным источника", geography=geography,
        pay=pay or parsed.get("pay", ""), application_link=application_link,
    )
    if not title.strip() or openings.validation_error(result):
        raise ValueError
    return result


def read_item(provider, item, now):
    if not isinstance(item, dict):
        raise ValueError
    expiry = item.get("expiryDate")
    if expiry is not None:
        expiry = provider.expiry(expiry)
    if ((expiry and expiry <= now) or item.get("status") in ("closed", "expired")
            or item.get("remote") is False or item.get("workplaceType") in ("onsite", "hybrid")):
        return None
    key, result = provider.parse(item)
    return (key, result, expiry) if result else None

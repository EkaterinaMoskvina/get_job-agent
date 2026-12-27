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


JOBICY = "https://jobicy.com/api/jobs"
HIMALAYAS = "https://himalayas.app/jobs/api/search"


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


def salary(item, source):
    if source == "Jobicy":
        low, high, currency = item.get("salaryMin"), item.get("salaryMax"), item.get("salaryCurrency")
    else:
        low, high, currency = item.get("minSalary"), item.get("maxSalary"), item.get("currency")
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
    if item.get("salaryPeriod"):
        amount += f" · {item['salaryPeriod']}"
    return amount


def read_item(source, item, now):
    if not isinstance(item, dict):
        raise ValueError
    expiry = item.get("expiryDate")
    if expiry is not None:
        expiry = (datetime.fromisoformat(expiry).astimezone(timezone.utc) if source == "Jobicy"
                  else datetime.fromtimestamp(expiry, timezone.utc))
    if ((expiry and expiry <= now) or item.get("status") in ("closed", "expired")
            or item.get("remote") is False or item.get("workplaceType") in ("onsite", "hybrid")):
        return None
    if source == "Jobicy":
        title, link, description = item["jobTitle"], item["url"], item["jobDescription"]
        geography = item.get("jobGeo") or ""
        if not isinstance(item["id"], int) or not link.startswith("https://jobicy.com/jobs/"):
            raise ValueError
        key = f"jobicy:{item['id']}"
        application_link = ""
    else:
        title, link, description = item["title"], item["guid"], item["description"]
        geography = ", ".join(item.get("locationRestrictions") or [])
        key = link
        application_link = item["applicationLink"]
        if not link.startswith("https://himalayas.app/companies/") or not application_link:
            raise ValueError
    if not all(isinstance(s, str) for s in (title, description, geography, application_link)):
        raise ValueError
    text = BeautifulSoup(description, "html.parser").get_text("\n", strip=True)
    parsed = openings.extract(text)
    if requires_office(title + "\n" + text, parsed.get("remote", "")):
        return None
    opening = openings.Opening(
        source, text, link, title, item.get("companyName") or "", parsed.get("duties", ""),
        parsed.get("requirements", ""), "Удалённо по данным источника", geography,
        salary(item, source) or parsed.get("pay", ""), application_link=application_link,
    )
    if not isinstance(opening.employer, str) or not title.strip() or openings.validation_error(opening):
        raise ValueError
    return key, opening, expiry

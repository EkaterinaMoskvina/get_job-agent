import re
from zoneinfo import ZoneInfo

from cases import tailoring
from cases.interview import Schedule
from cases.resumes import BaseResume


def excerpt(body, wanted):
    # Keep wrapped statements together, including any leading negation.
    statements = re.split(r"(?<=[.!?])\n+|\n\s*\n", body)
    relevant = [text for text in statements if len(text) <= 500
                and not tailoring.CONTACT.search(text)
                and wanted.keys() & dict(tailoring.terms(text)).keys()]
    return "\n".join(relevant[:3])


def topics(opening, draft):
    # A generated heading can name a technology without describing any experience.
    lines = draft.resume.splitlines()
    if lines and lines[0].startswith(("Вакансия", "Application for ")):
        lines.pop(0)
    if lines and lines[0].startswith(("В фокусе — ", "Relevant areas — ")):
        lines.pop(0)
    body = "\n".join(lines).strip()
    match = tailoring.compare(opening, BaseResume(draft.resume_id, "", body))
    task, _ = tailoring.supporting_detail(opening, match)
    if not task:
        task = next((line.strip() for line in opening.duties.splitlines()
                     if line.strip() and len(line) <= 140), "")
    # Keep practice topics when the source removes an expired listing.
    wanted = dict(tailoring.terms(opening.requirements or tailoring.focus(opening)))
    wanted_words = set(wanted.values())
    missing = [word for word in match.missing if word in wanted_words]
    return {
        "task": task or ", ".join(list(wanted.values())[:4]) or opening.title or "открытая позиция",
        "shared": ", ".join(match.shared[:4]),
        "missing": ", ".join(missing[:8]),
        "evidence": excerpt(body, wanted),
    }


def initialize(conn):
    conn.execute("""
        CREATE TABLE IF NOT EXISTS real_interviews (
            opening_id uuid PRIMARY KEY REFERENCES real_submissions(opening_id),
            starts_at timestamptz NOT NULL,
            zone text NOT NULL
        )
    """)


def save(conn, opening_id, start, zone):
    conn.execute("""
        INSERT INTO real_interviews (opening_id, starts_at, zone)
        VALUES (%s, %s, %s) ON CONFLICT (opening_id) DO NOTHING
    """, (opening_id, start, zone))


def get(conn, opening_id):
    row = conn.execute("SELECT * FROM real_interviews WHERE opening_id = %s",
                       (opening_id,)).fetchone()
    if row:
        zone = row["zone"]
        return Schedule(row["starts_at"].astimezone(ZoneInfo(zone)), zone)

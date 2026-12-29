from zoneinfo import ZoneInfo

from cases import tailoring
from cases.interview import Schedule
from cases.resumes import BaseResume


def excerpt(body, wanted):
    # Keep wrapped statements together, including any leading negation.
    statements = tailoring.passages(body)
    relevant = [text for text in statements if len(text) <= 500
                and not tailoring.CONTACT.search(text)
                and wanted.keys() & dict(tailoring.terms(text)).keys()]
    return "\n".join(relevant[:3])


def topics(opening, draft, profile):
    body = tailoring.candidate_text(opening, profile, draft.resume)
    match = tailoring.compare(opening, BaseResume(draft.resume_id, "", body))
    task, _ = tailoring.supporting_detail(opening, match)
    if not task:
        task = next((line.strip() for line in opening.duties.splitlines()
                     if line.strip() and len(line) <= 140), "")
    # Keep practice topics when the source removes an expired listing.
    wanted = dict(tailoring.terms(opening.requirements or tailoring.focus(opening)))
    if opening.from_feed:
        # Keep derived practice keywords, not a copy of the provider's listing.
        keywords = dict(tailoring.terms(task or opening.duties)).values()
        task = ", ".join(list(keywords)[:4]) or "задачи позиции"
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

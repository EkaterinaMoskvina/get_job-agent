from collections.abc import Callable
from dataclasses import asdict, dataclass
from datetime import datetime
from uuid import UUID

from psycopg import Connection

from cases.evidence import Claim, validate_claims
from cases.search import Opening, find_opening


@dataclass(frozen=True)
class Draft:
    draft_id: UUID
    opening_id: str
    status: str
    version: int
    resume: str
    cover_letter: str
    resume_entry: str
    letter_entry: str

    @property
    def next_version(self) -> int:
        return self.version + 1

    @property
    def pending(self) -> bool:
        return self.status == "pending"

    @property
    def submitted(self) -> bool:
        return self.status == "submitted"

    @property
    def status_label(self) -> str:
        if self.pending:
            return "Ждёт одобрения"
        if self.submitted:
            return "Имитация отправки"
        return "Отклонён"

    @property
    def edited(self) -> bool:
        # Only the initial version is generated.
        return self.version > 1


@dataclass(frozen=True)
class Submission:
    opening_id: str
    employer: str
    title: str
    version: int
    resume: str
    cover_letter: str
    submitted_at: datetime


Delivery = Callable[[Connection, Submission], None]
Clock = Callable[[], datetime]


@dataclass(frozen=True)
class DraftClaims:
    resume: Claim
    cover_letter: Claim


DraftGenerator = Callable[[Opening], DraftClaims]


def prepared_claims(opening: Opening) -> DraftClaims:
    return DraftClaims(
        resume=Claim("Designed data pipelines.", "design"),
        cover_letter=Claim("I have experience designing data pipelines.", "design"),
    )


def initialize(conn: Connection) -> None:
    conn.execute("""
        CREATE TABLE IF NOT EXISTS drafts (
            draft_id uuid UNIQUE NOT NULL DEFAULT gen_random_uuid(),
            opening_id text PRIMARY KEY REFERENCES openings(id),
            status text NOT NULL DEFAULT 'pending'
                CHECK (status IN ('pending', 'rejected', 'submitted'))
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS draft_versions (
            opening_id text REFERENCES drafts(opening_id),
            version integer CHECK (version > 0),
            resume text NOT NULL,
            cover_letter text NOT NULL,
            resume_entry text NOT NULL,
            letter_entry text NOT NULL,
            PRIMARY KEY (opening_id, version)
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS approvals (
            opening_id text,
            version integer,
            PRIMARY KEY (opening_id, version),
            FOREIGN KEY (opening_id, version) REFERENCES draft_versions(opening_id, version)
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS submissions (
            opening_id text PRIMARY KEY,
            version integer NOT NULL,
            employer text NOT NULL,
            title text NOT NULL,
            resume text NOT NULL,
            cover_letter text NOT NULL,
            submitted_at timestamptz NOT NULL,
            FOREIGN KEY (opening_id, version) REFERENCES approvals(opening_id, version)
        )
    """)


def current_drafts(conn: Connection) -> dict[str, Draft]:
    rows = conn.execute("""
        SELECT DISTINCT ON (opening_id) *
        FROM drafts JOIN draft_versions USING (opening_id)
        ORDER BY opening_id, version DESC
    """)
    return {row["opening_id"]: Draft(**row) for row in rows}


def review_versions(conn: Connection) -> list[Draft]:
    rows = conn.execute("""
        SELECT * FROM drafts JOIN draft_versions USING (opening_id)
        ORDER BY opening_id, version
    """)
    return [Draft(**row) for row in rows]


def prepare(conn: Connection, opening: Opening, generate: DraftGenerator) -> bool:
    created = conn.execute("""
        INSERT INTO drafts (opening_id) VALUES (%s)
        ON CONFLICT DO NOTHING RETURNING opening_id
    """, (opening.id,)).fetchone()
    if not created:
        return False
    claims = generate(opening)
    validate_claims(claims.resume, claims.cover_letter)
    resume = f"{opening.title}\n\n{claims.resume.text}"
    letter = (
        f"Dear {opening.employer} team,\n\n"
        f"I am applying for the {opening.title} role. "
        f"{claims.cover_letter.text}\n\n"
        "Thank you for considering my application."
    )
    conn.execute("""
        INSERT INTO draft_versions (
            opening_id, version, resume, cover_letter, resume_entry, letter_entry
        ) VALUES (%s, 1, %s, %s, %s, %s)
    """, (opening.id, resume, letter, claims.resume.citation, claims.cover_letter.citation))
    return True


def lock_current(conn: Connection, draft_id: UUID, version: int) -> Draft | None:
    locked = conn.execute(
        "SELECT opening_id FROM drafts WHERE draft_id = %s FOR UPDATE", (draft_id,)
    ).fetchone()
    if not locked:
        return None
    # A concurrent edit can commit while we wait. Read versions in a new statement.
    row = conn.execute("""
        SELECT * FROM drafts JOIN draft_versions USING (opening_id)
        WHERE draft_id = %s ORDER BY version DESC LIMIT 1
    """, (draft_id,)).fetchone()
    draft = Draft(**row)
    return draft if draft.pending and draft.version == version else None


def revise(
    conn: Connection, draft_id: UUID, version: int, resume: str, cover_letter: str
) -> tuple[str, int] | None:
    draft = lock_current(conn, draft_id, version)
    if not draft:
        return None
    saved_version = draft.next_version
    conn.execute("""
        INSERT INTO draft_versions (
            opening_id, version, resume, cover_letter, resume_entry, letter_entry
        ) VALUES (%s, %s, %s, %s, '', '')
    """, (draft.opening_id, saved_version, resume, cover_letter))
    return draft.opening_id, saved_version


def reject(conn: Connection, draft_id: UUID, version: int) -> str | None:
    draft = lock_current(conn, draft_id, version)
    if not draft:
        return None
    conn.execute("UPDATE drafts SET status = 'rejected' WHERE draft_id = %s", (draft_id,))
    return draft.opening_id


def approve(
    conn: Connection, draft_id: UUID, version: int, clock: Clock, deliver: Delivery
) -> str | None:
    draft = lock_current(conn, draft_id, version)
    if not draft:
        return None
    opening = find_opening(conn, draft.opening_id)
    conn.execute(
        "INSERT INTO approvals (opening_id, version) VALUES (%s, %s)",
        (draft.opening_id, version),
    )
    deliver(conn, Submission(
        opening.id, opening.employer, opening.title, version,
        draft.resume, draft.cover_letter, clock(),
    ))
    conn.execute("UPDATE drafts SET status = 'submitted' WHERE draft_id = %s", (draft_id,))
    return draft.opening_id


def simulate_delivery(conn: Connection, submission: Submission) -> None:
    conn.execute("""
        INSERT INTO submissions (
            opening_id, employer, title, version, resume, cover_letter, submitted_at
        ) VALUES (
            %(opening_id)s, %(employer)s, %(title)s, %(version)s,
            %(resume)s, %(cover_letter)s, %(submitted_at)s
        )
    """, asdict(submission))


def submissions(conn: Connection) -> dict[str, Submission]:
    rows = conn.execute("SELECT * FROM submissions")
    return {row["opening_id"]: Submission(**row) for row in rows}


def submission_for_draft(conn: Connection, draft_id: UUID) -> Submission | None:
    row = conn.execute("""
        SELECT submissions.* FROM submissions JOIN drafts USING (opening_id)
        WHERE draft_id = %s
    """, (draft_id,)).fetchone()
    return Submission(**row) if row else None

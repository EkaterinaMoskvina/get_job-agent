from collections.abc import Callable
from dataclasses import dataclass

from psycopg import Connection

from cases.evidence import Claim, validate_claims
from cases.search import Opening


@dataclass(frozen=True)
class Draft:
    opening_id: str
    status: str
    version: int
    resume: str
    cover_letter: str
    resume_entry: str
    letter_entry: str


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


def current_drafts(conn: Connection) -> dict[str, Draft]:
    rows = conn.execute("""
        SELECT DISTINCT ON (opening_id) *
        FROM drafts JOIN draft_versions USING (opening_id)
        ORDER BY opening_id, version DESC
    """)
    return {row["opening_id"]: Draft(**row) for row in rows}


def prepare(conn: Connection, opening: Opening, generate: DraftGenerator) -> None:
    created = conn.execute("""
        INSERT INTO drafts (opening_id) VALUES (%s)
        ON CONFLICT DO NOTHING RETURNING opening_id
    """, (opening.id,)).fetchone()
    if not created:
        return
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

from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True)
class Draft:
    opening_id: UUID
    version: int
    resume_id: UUID
    resume: str
    letter: str


def initialize(conn):
    conn.execute("""
        CREATE TABLE IF NOT EXISTS real_draft_versions (
            opening_id uuid REFERENCES real_openings(id),
            version integer NOT NULL,
            resume_id uuid NOT NULL REFERENCES base_resumes(id),
            resume text NOT NULL,
            letter text NOT NULL,
            PRIMARY KEY (opening_id, version)
        )
    """)


def get(conn, opening_id: UUID, version: int | None = None) -> Draft | None:
    if version is not None and not 0 < version <= 2**31 - 1:
        return None
    row = conn.execute("""
        SELECT * FROM real_draft_versions WHERE opening_id = %s
        AND (%s::bigint IS NULL OR version = %s)
        ORDER BY version DESC LIMIT 1
    """, (opening_id, version, version)).fetchone()
    return Draft(**row) if row else None


def append(conn, opening_id, expected, resume_id, resume, letter) -> Draft | None:
    # Serialize edits and submission checks for the same opening.
    conn.execute("SELECT id FROM real_openings WHERE id = %s FOR UPDATE", (opening_id,))
    current = get(conn, opening_id)
    if expected != (current.version if current else 0):
        return None
    row = conn.execute("""
        INSERT INTO real_draft_versions (opening_id, version, resume_id, resume, letter)
        VALUES (%s, %s, %s, %s, %s) RETURNING *
    """, (opening_id, expected + 1, resume_id, resume, letter)).fetchone()
    return Draft(**row)

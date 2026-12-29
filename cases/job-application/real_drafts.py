from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from psycopg.types.json import Jsonb


@dataclass(frozen=True)
class Draft:
    opening_id: UUID
    version: int
    resume_id: UUID
    resume: str
    letter: str


@dataclass(frozen=True)
class Submission(Draft):
    recorded_at: datetime
    topics: dict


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
    conn.execute("""
        CREATE TABLE IF NOT EXISTS real_submissions (
            opening_id uuid PRIMARY KEY,
            version integer NOT NULL,
            recorded_at timestamptz NOT NULL,
            topics jsonb NOT NULL,
            FOREIGN KEY (opening_id, version) REFERENCES real_draft_versions(opening_id, version)
        )
    """)


def submission(conn, opening_id: UUID) -> Submission | None:
    # Pin the immutable materials by version, even if a newer draft exists.
    row = conn.execute("""
        SELECT d.*, s.recorded_at, s.topics FROM real_submissions s
        JOIN real_draft_versions d USING (opening_id, version)
        WHERE opening_id = %s
    """, (opening_id,)).fetchone()
    return Submission(**row) if row else None


def lock_opening(conn, opening_id):
    # Serialize edits and submission checks for the same opening.
    conn.execute("SELECT id FROM real_openings WHERE id = %s FOR UPDATE", (opening_id,))


def record_submission(conn, opening_id, version, now, topics) -> bool:
    lock_opening(conn, opening_id)
    if recorded := submission(conn, opening_id):
        return recorded.version == version
    latest = get(conn, opening_id)
    if not latest or latest.version != version:
        return False
    conn.execute("""
        INSERT INTO real_submissions (opening_id, version, recorded_at, topics)
        VALUES (%s, %s, %s, %s)
    """, (opening_id, version, now, Jsonb(topics)))
    return True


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
    lock_opening(conn, opening_id)
    current = get(conn, opening_id)
    if expected != (current.version if current else 0):
        return None
    row = conn.execute("""
        INSERT INTO real_draft_versions (opening_id, version, resume_id, resume, letter)
        VALUES (%s, %s, %s, %s, %s) RETURNING *
    """, (opening_id, expected + 1, resume_id, resume, letter)).fetchone()
    return Draft(**row)

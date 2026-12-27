from collections.abc import Callable
from dataclasses import dataclass

from psycopg import Connection


@dataclass(frozen=True)
class Message:
    kind: str
    opening_id: str | None = None
    version: int | None = None


MessageChannel = Callable[[Connection, Message], None]


def initialize(conn: Connection) -> None:
    conn.execute("""
        CREATE TABLE IF NOT EXISTS messages (
            id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
            kind text NOT NULL,
            opening_id text,
            version integer
        )
    """)


def simulated_telegram(conn: Connection, message: Message) -> None:
    conn.execute(
        "INSERT INTO messages (kind, opening_id, version) VALUES (%s, %s, %s)",
        (message.kind, message.opening_id, message.version),
    )


def inbox(conn: Connection) -> list[Message]:
    rows = conn.execute("SELECT kind, opening_id, version FROM messages ORDER BY id DESC")
    return [Message(**row) for row in rows]

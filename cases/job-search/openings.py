"""Real job openings from pasted posts and public feeds."""

import hashlib
import re
from dataclasses import asdict, dataclass, field
from urllib.parse import urlsplit
from uuid import UUID, uuid4


@dataclass(frozen=True)
class Opening:
    source: str
    original: str
    link: str = ""
    title: str = ""
    employer: str = ""
    duties: str = ""
    requirements: str = ""
    remote: str = ""
    geography: str = ""
    pay: str = ""
    id: UUID = field(default_factory=uuid4)


LABELS = {
    "title": "Должность", "employer": "Компания", "duties": "Обязанности",
    "requirements": "Требования", "remote": "Формат работы",
    "geography": "География", "pay": "Зарплата",
}
HEADINGS = {
    **{label.casefold(): key for key, label in LABELS.items()},
    "job title": "title", "role": "title",
    "employer": "employer", "duties": "duties", "qualifications": "requirements",
    "что предстоит делать": "duties", "что ожидаем": "requirements",
    "compensation": "pay", "регион": "geography",
    "вакансия": "title", "позиция": "title", "роль": "title", "title": "title",
    "работодатель": "employer", "company": "employer",
    "задачи": "duties", "что делать": "duties", "responsibilities": "duties",
    "что нужно": "requirements", "requirements": "requirements",
    "формат": "remote", "work format": "remote",
    "локация": "geography", "location": "geography",
    "оплата": "pay", "зп": "pay", "оклад": "pay", "salary": "pay",
}


def extract(original: str) -> dict[str, str]:
    values = {}
    section = None
    for line in original.splitlines():
        heading, separator, value = line.strip().partition(":")
        label = re.sub(r"^[^\w]+", "", heading).strip().casefold()
        key = HEADINGS.get(label)
        if label in {"remote", "удалённо", "удаленно", "удаленка", "удалёнка",
                     "гибрид", "офис", "fully remote", "hybrid", "полностью удалённо"} and not separator:
            values["remote"] = line.strip()
            section = None
        elif key and (separator or key in ("duties", "requirements")):
            values[key] = value.strip()
            section = key if key in ("duties", "requirements") else None
        elif not line.strip() or (separator and not value.strip()):
            section = None
        elif section:
            values[section] = (values[section] + "\n" + line.strip()).strip()
    first = next((s.strip() for s in original.splitlines() if s.strip() and not s.startswith("#")), "")
    if len(first) <= 90 and ":" not in first and re.search(
        r"\b(аналитик|разработчик|инженер|менеджер|дизайнер|тестировщик|"
        r"analyst|engineer|developer|manager|designer|scientist|specialist)\b", first, re.I
    ):
        values.setdefault("title", first)
    return values


def safe_link(link: str) -> bool:
    if "\\" in link or any(c.isspace() or not c.isprintable() for c in link):
        return False
    try:
        parts = urlsplit(link)
        return bool(parts.scheme in ("https", "http") and parts.hostname
                    and parts.username is None and parts.port != 0)
    except ValueError:
        return False


def validation_error(opening: Opening) -> str | None:
    if not opening.source.strip() or not opening.original.strip():
        return "Заполни источник и текст объявления."
    if opening.link and not safe_link(opening.link):
        return "Укажи ссылку http:// или https:// без логина и пароля или оставь поле пустым."
    if any("\0" in str(value) for value in asdict(opening).values()):
        return "Удали нулевые символы из текста."


def initialize(conn):
    conn.execute("""
        CREATE TABLE IF NOT EXISTS real_openings (
            id uuid PRIMARY KEY, identity_key bytea UNIQUE NOT NULL,
            created_at timestamptz NOT NULL DEFAULT now(),
            source text NOT NULL, original text NOT NULL, link text NOT NULL,
            title text NOT NULL, employer text NOT NULL, duties text NOT NULL,
            requirements text NOT NULL, remote text NOT NULL, geography text NOT NULL,
            pay text NOT NULL
        )
    """)


COLUMNS = "id, source, original, link, title, employer, duties, requirements, remote, geography, pay"


def list_openings(conn) -> list[Opening]:
    rows = conn.execute(f"SELECT {COLUMNS} FROM real_openings ORDER BY created_at DESC, id")
    return [Opening(**row) for row in rows]


def get(conn, opening_id: UUID) -> Opening | None:
    row = conn.execute(f"SELECT {COLUMNS} FROM real_openings WHERE id = %s", (opening_id,)).fetchone()
    return Opening(**row) if row else None


def save(conn, opening: Opening) -> tuple[UUID, bool]:
    if error := validation_error(opening):
        raise ValueError(error)
    # A provider may reuse a description for multiple positions with distinct URLs.
    identity = "url:" + opening.link if opening.link else "text:" + " ".join(opening.original.split())
    key = hashlib.sha256(identity.encode()).digest()
    inserted = conn.execute(f"""
        INSERT INTO real_openings ({COLUMNS}, identity_key) VALUES (
            %(id)s, %(source)s, %(original)s, %(link)s, %(title)s, %(employer)s, %(duties)s,
            %(requirements)s, %(remote)s, %(geography)s, %(pay)s, %(key)s
        ) ON CONFLICT (identity_key) DO NOTHING RETURNING id
    """, asdict(opening) | {"key": key}).fetchone()
    if inserted:
        return inserted["id"], True
    existing = conn.execute("SELECT id FROM real_openings WHERE identity_key = %s", (key,))
    return existing.fetchone()["id"], False

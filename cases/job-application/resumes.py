from dataclasses import dataclass
from uuid import UUID, uuid4
from zipfile import ZipFile

from defusedxml import ElementTree
from pypdf import PdfReader


@dataclass(frozen=True)
class BaseResume:
    id: UUID
    name: str
    text: str


def initialize(conn):
    conn.execute("""
        CREATE TABLE IF NOT EXISTS base_resumes (
            id uuid PRIMARY KEY,
            name text NOT NULL,
            text text NOT NULL
        )
    """)


def all_resumes(conn) -> list[BaseResume]:
    return [BaseResume(**row) for row in conn.execute(
        "SELECT id, name, text FROM base_resumes ORDER BY name, id"
    )]


def find_resume(conn, resume_id: UUID) -> BaseResume | None:
    row = conn.execute("SELECT id, name, text FROM base_resumes WHERE id = %s",
                       (resume_id,)).fetchone()
    return BaseResume(**row) if row else None


def save(conn, entries: list[BaseResume]):
    for entry in entries:
        conn.execute("INSERT INTO base_resumes (id, name, text) VALUES (%s, %s, %s)",
                     (entry.id, entry.name, entry.text))


class InvalidResume(ValueError):
    pass


def profile(name: str, text: str) -> BaseResume:
    if not name.strip() or len(name) > 120 or "\x00" in name:
        raise InvalidResume("Укажи название до 120 символов.")
    if not text.strip() or "\x00" in text:
        raise InvalidResume("Нет читаемого текста. Для скана вставь текст вручную.")
    if len(text) > 100_000:
        raise InvalidResume("Сократи текст до 100 000 символов.")
    return BaseResume(uuid4(), name.strip(), text)


def extract(suffix, file):
    try:
        if suffix == ".txt":
            return file.read().decode("utf-8-sig")
        if suffix == ".pdf":
            reader = PdfReader(file, strict=True)
            if reader.is_encrypted or len(reader.pages) > 50:
                raise InvalidResume("Выбери PDF без пароля, не более 50 страниц.")
            return "\n".join(page.extract_text() for page in reader.pages)
        if suffix == ".docx":
            with ZipFile(file) as archive:
                if archive.getinfo("word/document.xml").file_size > 5 * 1024**2:
                    raise InvalidResume("Слишком большой документ, вставь текст вручную.")
                document = ElementTree.fromstring(archive.read("word/document.xml"))
            ns = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
            markers = {ns + "tab": "\t", ns + "br": "\n", ns + "cr": "\n"}
            return "\n".join(
                "".join((node.text or "") if node.tag == ns + "t" else markers.get(node.tag, "")
                        for node in paragraph.iter())
                for paragraph in document.iter(ns + "p")
            )
    except InvalidResume:
        raise
    except Exception:
        # Malformed documents may trigger many parser errors containing private content.
        raise InvalidResume("Не удалось прочитать. Проверь формат или вставь текст вручную.") from None
    raise InvalidResume("Выбери текстовый PDF, DOCX или TXT в UTF-8.")

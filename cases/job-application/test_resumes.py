from io import BytesIO
from zipfile import ZipFile

from pypdf import PdfWriter
from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject

from testing import page, press


def library(client):
    link = page(client.get("/")).find("a", string="Резюме")
    assert link
    return page(client.get(link["href"]))


def test_pasted_base_resumes_survive_restart_and_demo_reset(client_factory):
    with client_factory() as client:
        first = press(client, library(client), "Добавить резюме",
                      name="Аналитик", text="Работаю с SQL\n<script>alert(1)</script>")
        second = press(client, first, "Добавить резюме", name="Редактор", text="中文 & English")
        assert len(second.select("article")) == 2

    with client_factory() as client:
        press(client, page(client.get("/")), "Подтвердить сброс")
        saved = library(client)
        assert not saved.select("article script")
        assert {item.h3.text: item.select_one(".resume").text for item in saved.select("article")} == {
            "Аналитик": "Работаю с SQL\n<script>alert(1)</script>",
            "Редактор": "中文 & English",
        }


def pdf(text):
    stream = BytesIO()
    writer = PdfWriter()
    sheet = writer.add_blank_page(width=400, height=800)
    font = DictionaryObject({
        NameObject("/Type"): NameObject("/Font"),
        NameObject("/Subtype"): NameObject("/Type1"),
        NameObject("/BaseFont"): NameObject("/Helvetica"),
    })
    sheet["/Resources"][NameObject("/Font")] = DictionaryObject({NameObject("/F1"): font})
    content = DecodedStreamObject()
    content.set_data(f"BT /F1 14 Tf 50 700 Td ({text}) Tj ET".encode())
    sheet[NameObject("/Contents")] = content
    writer.write(stream)
    return stream.getvalue()


def docx():
    stream = BytesIO()
    with ZipFile(stream, "w") as archive:
        archive.writestr("word/document.xml", """
            <w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
              <w:body>
                <w:p><w:r><w:t>Я пишу</w:t></w:r><w:r><w:t> код</w:t></w:r></w:p>
                <w:tbl><w:tr><w:tc><w:p><w:r><w:t>Python</w:t></w:r></w:p></w:tc></w:tr></w:tbl>
              </w:body>
            </w:document>
        """)
    return stream.getvalue()


def upload(client, *files, name=""):
    field = library(client).select_one("input[type=file][multiple]")
    assert field
    form = field.find_parent("form")
    assert form["enctype"] == "multipart/form-data"
    data = {x["name"]: x.get("value", "") for x in form.select("input[type=hidden]")}
    data[form.select_one("input[type=text]")["name"]] = name
    return page(client.post(form["action"], data=data, files=[(field["name"], f) for f in files]))


def test_each_uploaded_document_creates_its_own_profile(client):
    result = upload(client, ("Аналитик.txt", "Отчёты <b>SQL</b>".encode("utf-8-sig")),
                    ("Editor.pdf", pdf("Copy editing")), ("Backend.docx", docx()))
    assert {item.h3.text: item.select_one(".resume").text for item in result.select("article")} == {
        "Аналитик": "Отчёты <b>SQL</b>",
        "Editor": "Copy editing",
        "Backend": "Я пишу код\nPython",
    }


def test_invalid_batch_shows_recovery_without_partial_import(client):
    result = upload(client, ("valid.txt", b"Valid input"),
                    ("bad.docx", b"broken"), ("unknown.rtf", b"unsupported"),
                    ("bad.pdf", b"broken"), ("scan.pdf", pdf("")),
                    ("bad.txt", b"\xff"), ("null.txt", b"\x00"),
                    ("empty.txt", b"   "), ("big.txt", b"x" * (5 * 1024**2 + 1)))
    message = result.select_one("[role=alert]").text
    for name in ("bad.docx", "unknown.rtf", "bad.pdf", "scan.pdf", "bad.txt",
                 "null.txt", "empty.txt", "big.txt"):
        assert name in message
    assert "5 МБ" in message and "UTF-8" in message and "вставь текст" in message
    assert not library(client).select("article")
    corrected = upload(client, ("valid.txt", b"Valid input"), name="Новый профиль")
    assert corrected.select_one("article h3").text == "Новый профиль"


def test_recover_from_invalid_paste_without_saving_it(client):
    for name, text, hint in [("", "Текст", "название"), ("Тест", " ", "текста"),
                             ("Тест", "x" * 100001, "100 000")]:
        result = press(client, library(client), "Добавить резюме", name=name, text=text)
        assert hint in result.select_one("[role=alert]").text
    assert not library(client).select("article")

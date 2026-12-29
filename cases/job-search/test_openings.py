from testing import page, press


def test_pasted_post_can_be_checked_and_corrected_without_a_link(client):
    dashboard = page(client.get("/"))
    jobs = page(client.get(dashboard.select_one("a[href='/jobs']")["href"]))
    post = """Вакансия: Аналитик
Компания: Пример
Обязанности:
• Строить отчёты
• Изучать данные
Требования: SQL
Формат: Полностью удалённо
География: Грузия
Зарплата: от 100 000 ₽"""
    review = press(client, jobs, "Проверить вакансию", source="Telegram", original=post)
    assert review.select_one("[name=original]").text == post
    assert review.select_one("[name=title]")["value"] == "Аналитик"
    assert review.select_one("[name=employer]")["value"] == "Пример"
    assert "Изучать данные" in review.select_one("[name=duties]").text
    assert review.select_one("[name=requirements]").text == "SQL"
    assert review.select_one("[name=remote]")["value"] == "Полностью удалённо"
    assert review.select_one("[name=geography]")["value"] == "Грузия"
    assert review.select_one("[name=pay]")["value"] == "от 100 000 ₽"
    assert "Аналитик" not in page(client.get("/jobs")).get_text()
    job = press(client, review, "Сохранить вакансию", title="Аналитик данных")
    assert job.h1.text == "Аналитик данных"
    assert job.select_one(".original").text == post
    assert "Telegram" in job.main.get_text()
    assert "Аналитик данных" in page(client.get("/jobs")).get_text()


def test_repeated_posts_and_distinct_links_survive_reset_and_restart(client_factory):
    with client_factory() as client:
        jobs = page(client.get("/jobs"))
        for link, title in [("", "Первый"), ("", "Повтор"), ("https://example.org/a", "Второй"),
                            ("https://example.org/a", "Повтор"), ("https://example.org/b", "Третий")]:
            review = press(client, jobs, "Проверить вакансию", original="Общий текст", link=link)
            saved = press(client, review, "Сохранить вакансию", title=title)
            assert ("уже сохранена" in saved.get_text()) == (title == "Повтор")
        press(client, page(client.post("/search")), "Подтвердить сброс")
    with client_factory() as client:
        links = page(client.get("/jobs")).select("article h2 a")
        assert {link.text for link in links} == {"Первый", "Второй", "Третий"}
        assert len(links) == 3
        for link in links:
            job = page(client.get(link["href"]))
            assert job.h1.text == link.text
            assert "Не указано" in job.get_text()
            assert "USD" not in job.get_text()


def test_invalid_posts_are_rejected_on_review_and_save(client):
    for changes in ({"link": "javascript:alert(1)"}, {"link": "//remote.example"},
                    {"link": "https://name:password@example.org"},
                    {"link": "https://example.org:bad"}, {"link": "https://[bad"},
                    {"original": "\0"}, {"source": ""}, {"original": "   "}):
        data = {"source": "Telegram", "original": "Объявление"} | changes
        for action in ("/jobs/review", "/jobs"):
            assert page(client.post(action, data=data)).select_one("[role=alert]")
    assert not page(client.get("/jobs")).select("article")


def test_foreign_origins_cannot_change_local_data(client):
    data = {"source": "Telegram", "original": "Новая должность"}
    for headers in ({"Origin": "http://127.0.0.1:8001"}, {"Origin": "null"},
                    {"Sec-Fetch-Site": "cross-site"}, {"Sec-Fetch-Site": "same-site"}):
        assert client.post("/jobs", data=data, headers=headers).status_code == 403
        assert client.post("/search", headers=headers).status_code == 403
    assert not page(client.get("/jobs")).select("article")
    headers = {"Origin": "http://127.0.0.1:8000", "Sec-Fetch-Site": "same-origin"}
    page(client.post("http://127.0.0.1:8000/jobs", data=data, headers=headers))
    assert page(client.get("/jobs")).select("article")


def test_public_post_is_rendered_as_text_without_inferring_geography(client):
    post = "Data Analyst\n#remote\nRequirements: SQL\n</textarea><img src=x>"
    review = press(client, page(client.get("/jobs")), "Проверить вакансию",
                   link="https://t.me/example/200", original=post)
    assert not review.img
    assert review.select_one("[name=title]")["value"] == "Data Analyst"
    assert review.select_one("[name=remote]")["value"] == "#remote"
    assert not review.select_one("[name=geography]")["value"]
    saved = press(client, review, "Сохранить вакансию")
    assert saved.select_one(".original").text == post
    assert saved.main.select_one("a[href='https://t.me/example/200']")
    assert not saved.img
    assert not page(client.get("/jobs")).img

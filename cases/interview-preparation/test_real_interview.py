from datetime import datetime, timezone

import pytest

from testing import page, press


def save_job(client, original):
    review = press(client, page(client.get("/jobs")), "Проверить вакансию",
                   source="Telegram", original=original)
    return press(client, review, "Сохранить вакансию")


def follow(client, scope, label):
    link = scope.find("a", string=label)
    assert link, f"Missing link: {label}"
    return page(client.get(link["href"]))


def prepare(client):
    for name, text in [("Банк", "SQL, Python, Excel. Работаю в банке."),
                       ("Продажи", "Делаю отчёты в SQL.")]:
        press(client, page(client.get("/resumes")), "Добавить резюме", name=name, text=text)
    job = save_job(client, "Аналитик\nКомпания: Маяк\nЗадачи: Сверять продажи\n"
                           "Требования: SQL, Python и Excel")
    comparison = follow(client, job, "Сравнить резюме")
    return press(client, comparison.select("article")[1], "Выбрать резюме")


def test_only_manual_action_records_exact_saved_version(client_factory):
    with client_factory(clock=lambda: datetime(2030, 1, 1, tzinfo=timezone.utc)) as client:
        draft = prepare(client)
        resume = "Сверяла продажи через SQL.\nPython не использую."
        letter = "  Хочу в Маяк! <script>1</script>  "
        edited = press(client, draft, "Сохранить новую версию", resume=resume, letter=letter)
        assert client.get(edited.find("a", string="Скачать резюме")["href"]).content == resume.encode()
        confirm = follow(client, edited, "Проверить отправленную версию")
        assert confirm.select_one(".cover-letter").text == letter and not confirm.main.script
        job = follow(client, confirm, "К вакансии")
        assert "Мой отклик и собеседование" not in job.text
        receipt = press(client, confirm, "Я откликнулась")
        assert "Версия 2" in receipt.text and "01.01.2030" in receipt.time.text
        assert receipt.select_one(".resume").text == resume
        assert receipt.select_one(".cover-letter").text == letter
        assert "банке" not in receipt.text
        reopened = follow(client, follow(client, receipt, "К вакансии"), "Мой отклик и собеседование")
        assert receipt.main == reopened.main


def test_stale_confirmation_and_new_edits_cannot_replace_the_submission(client):
    first = prepare(client)
    stale = follow(client, first, "Проверить отправленную версию")
    second = press(client, first, "Сохранить новую версию", resume="Верные данные.")
    assert "устарела" in press(client, stale, "Я откликнулась").select_one("[role=alert]").text
    current = follow(client, second, "Проверить отправленную версию")
    receipt = press(client, current, "Я откликнулась")
    third = press(client, second, "Сохранить новую версию", resume="Другие данные.")
    assert not third.find("a", string="Проверить отправленную версию")
    assert receipt.main == press(client, current, "Я откликнулась").main
    assert receipt.main == follow(client, third, "Мой отклик и собеседование").main
    assert receipt.select_one(".resume").text == "Верные данные."


NOW = datetime(2030, 1, 1, 10, tzinfo=timezone.utc)
MEETING = {"date": "2030-01-02", "time": "14:30", "zone": "Europe/Moscow"}


def test_invitation_requires_submission_and_valid_future_time(client_factory):
    with client_factory(clock=lambda: NOW) as client:
        confirm = follow(client, prepare(client), "Проверить отправленную версию")
        job = confirm.find("a", string="К вакансии")["href"]
        assert client.post(job + "/invitation", data=MEETING).status_code == 404
        receipt = press(client, confirm, "Я откликнулась")
        for change in ({"zone": "Nowhere"}, {"date": "2029-12-30"}, {"time": "99:00"}):
            result = press(client, receipt, "Отметить приглашение", **(MEETING | change))
            assert result.select_one("form.invitation") and result.select_one("[role=alert]")
            assert not result.select(".plan")
        result = press(client, receipt, "Отметить приглашение", **MEETING)
        assert "02.01.2030 14:30" in result.select_one(".plan time").text
        assert result.select_one(".remaining").text == "1 дн. 1 ч 30 мин"


def test_practice_follows_sent_evidence_across_reset_and_restart(client_factory):
    with client_factory(clock=lambda: NOW) as client:
        resume = "Сверяла продажи через SQL.\nPython не использую."
        edited = press(client, prepare(client), "Сохранить новую версию", resume=resume)
        confirm = follow(client, edited, "Проверить отправленную версию")
        receipt = press(client, confirm, "Я откликнулась")
        press(client, edited, "Сохранить новую версию", resume="Работаю с Python.")
        press(client, page(client.get("/resumes")), "Добавить резюме", name="Новое", text="Знаю Excel.")
        result = press(client, receipt, "Отметить приглашение", **MEETING)
        plan = result.select_one(".plan")
        assert "Сверять продажи" in plan.select_one(".exercise").text
        assert "SQL" in plan.select_one(".question").text
        assert "Excel" in plan.select_one(".missing").text
        assert resume in plan.select_one(".answer").text
        assert "Работаю с Python" not in plan.text and "Знаю Excel" not in plan.text
        press(client, page(client.get("/")), "Подтвердить сброс")

    with client_factory(clock=lambda: NOW.replace(day=2)) as client:
        other = save_job(client, "Менеджер\nТребования: CRM")
        assert "Мой отклик и собеседование" not in other.text
        repeated = press(client, receipt, "Отметить приглашение", **dict(MEETING, date="2030-01-03"))
        assert "1 ч 30 мин" == repeated.select_one(".remaining").text
        assert repeated.select_one(".answer") == plan.select_one(".answer")
        assert repeated.select_one(".resume").text == resume
        assert "Сверять продажи" in repeated.select_one(".plan").text


def test_feed_expiry_keeps_the_plan_and_wrapped_negative_evidence(client_factory):
    def feed(url, params):
        if "jobicy.com" in url:
            return {"jobs": []}
        return {"jobs": [{
            "guid": "https://himalayas.app/companies/example/jobs/designer",
            "applicationLink": "https://example.org/careers",
            "title": "Designer", "companyName": "Example",
            "description": "<p>Unique post identifier.</p><p>Requirements: Figma</p>"
                           "<p>Duties: Design bespoke onboarding workflows.</p>",
            "expiryDate": 4070908800,
        }]}

    with client_factory(fetch_feed=feed, clock=lambda: NOW) as client:
        press(client, page(client.get("/resumes")), "Добавить резюме",
              name="Writer", text="Without experience in\nFigma.")
        search = follow(client, page(client.get("/jobs")), "Найти удалённые вакансии")
        started = press(client, search, "Начать поиск", keywords="design")
        press(client, press(client, started, "Продолжить поиск"), "Продолжить поиск")
        job = follow(client, page(client.get("/jobs")), "Designer")
        comparison = follow(client, job, "Сравнить резюме")
        draft = press(client, comparison.article, "Выбрать резюме")
        receipt = press(client, follow(client, draft, "Проверить отправленную версию"), "Я откликнулась")
        plan = press(client, receipt, "Отметить приглашение", **MEETING).select_one(".plan")
        assert "Without experience in\nFigma." in plan.select_one(".answer").text
        assert "Figma" in plan.select_one(".missing").text

    with client_factory(fetch_feed=feed, clock=lambda: NOW.replace(year=2101)) as client:
        expired = follow(client, page(client.get("/jobs")), "Срок вакансии истёк")
        result = follow(client, expired, "Мой отклик и собеседование")
        assert "Unique post identifier" not in result.text
        assert "Design bespoke onboarding workflows" not in result.select_one(".plan").text
        assert "onboarding" in result.select_one(".question").text
        assert "Without experience in\nFigma." in result.select_one(".answer").text
        assert result.select_one(".question") == plan.select_one(".question")
        assert result.select_one(".cover-letter") == receipt.select_one(".cover-letter")
        assert result.select_one(".resume") == receipt.select_one(".resume")


@pytest.mark.parametrize("negative", [
    "I have never\nbuilt applications using Python.",
    "No experience:\n- SQL.\n- Python in production.",
    "No experience:\n1. SQL.\n2. Python in production.",
    "No experience\n- SQL.\n- Python in production.",
    "Нет опыта\n1. SQL.\n2. Python в проектах.",
    "Я никогда\nне писала на Python.",
    "Нет опыта:\n• SQL.\n• Python в проектах.",
])
def test_unedited_submission_keeps_negative_statements_together(client_factory, negative):
    with client_factory(clock=lambda: NOW) as client:
        press(client, page(client.get("/resumes")), "Добавить резюме",
              name="Developer", text=negative)
        job = save_job(client, "Developer\nRequirements: Python")
        comparison = follow(client, job, "Сравнить резюме")
        assert "Python" in comparison.select_one(".missing").text
        draft = press(client, comparison.article, "Выбрать резюме")
        assert negative in draft.select_one("[name=resume]").text
        assert "Python" not in draft.select_one("[name=letter]").text
        receipt = press(client, follow(client, draft, "Проверить отправленную версию"), "Я откликнулась")
        plan = press(client, receipt, "Отметить приглашение", **MEETING).select_one(".plan")
        assert "Python" in plan.select_one(".missing").text
        assert negative in plan.select_one(".answer").text


def test_edited_first_line_is_candidate_evidence(client_factory):
    with client_factory(clock=lambda: NOW) as client:
        resume = "Вакансия в банке дала мне опыт SQL."
        edited = press(client, prepare(client), "Сохранить новую версию", resume=resume)
        confirm = follow(client, edited, "Проверить отправленную версию")
        receipt = press(client, confirm, "Я откликнулась")
        plan = press(client, receipt, "Отметить приглашение", **MEETING).select_one(".plan")
        assert resume in plan.select_one(".answer").text

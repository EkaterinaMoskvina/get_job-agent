from datetime import datetime, timezone

from testing import page


def press(client, scope, label, **fields):
    button = scope.find("button", string=label)
    assert button, f"Missing button: {label}"
    form = button.find_parent("form")
    data = {field["name"]: field.get("value", "") for field in form.select("input[name]")}
    data.update({field["name"]: field.text for field in form.select("textarea[name]")})
    assert fields.keys() <= data.keys()
    return page(client.request(form["method"], form["action"], data=data | fields))


def step_1_reset_and_search(client):
    dashboard = page(client.get("/"))
    reset = press(client, dashboard, "Подтвердить сброс")
    assert not reset.select(".opening")
    telegram = page(client.get(reset.find("a", string="Telegram")["href"]))
    assert "Здесь пока нет сообщений" in telegram.text
    assert not telegram.select("article")
    results = press(client, reset, "Начать поиск")
    northwind, harbor = results.select(".opening")
    assert "Example Northwind Data" in northwind.text
    assert "Example Harbor Analytics" in harbor.text
    assert "по убыванию дохода за час" in results.text
    assert "Правила работы в поездках не указаны" in harbor.text
    assert not results.select(".draft, .interview")
    return northwind


def step_2_select_northwind(client, opening):
    dashboard = press(client, opening, "Подготовить отклик")
    draft, = dashboard.select(".draft")
    assert "Example Northwind Data" in draft.text
    assert "Designed data pipelines." in draft.select_one(".resume").text
    gap = draft.find("dt", string="Pipeline implementation")
    assert "Пробел в навыках" in gap.parent.text
    return draft


def step_3_edit_letter(client, draft, letter):
    inbox = page(client.get(draft.find("a", string="Проверить в Telegram")["href"]))
    review, = inbox.select(".review")
    editor = press(client, review, "Изменить")
    updated = press(client, editor, "Сохранить версию 2", cover_letter=letter)
    assert not updated.select(".receipt")
    current = updated.select_one("#review-northwind-2")
    assert "Версия 2" in current.text and "Ждёт одобрения" in current.text
    assert current.select_one(".cover-letter").text == letter
    return updated.select_one("#review-northwind-1")


def step_4_check_stale_approval(client, old_review, previous_run):
    if previous_run:
        # A tab from the first run still shows the same opening and version number.
        stale = press(client, previous_run, "Одобрить и отправить")
        assert "Черновик больше недоступен" in stale.select_one("[role=status]").text
        assert not stale.select(".receipt")
    inbox = press(client, old_review, "Одобрить и отправить")
    assert not inbox.select(".receipt")
    notice = inbox.select_one("[role=status]")
    assert "Ничего не отправлено" in notice.text
    current = inbox.select_one(notice.a["href"])
    assert "Версия 2" in current.text and "Ждёт одобрения" in current.text
    return current


def step_5_approve_revision(client, current, letter):
    inbox = press(client, current, "Одобрить и отправить")
    receipt, = inbox.select(".receipt")
    assert "Имитация отправки · Версия 2" in receipt.text
    assert "Example Northwind Data" in receipt.text
    assert receipt.select_one(".cover-letter").text == letter
    assert receipt.select_one(".resume").text == current.select_one(".resume").text
    return receipt


def step_6_prepare_for_interview(client, receipt):
    dashboard = page(client.get(receipt.find("a", string="Перейти к собеседованию")["href"]))
    result = press(
        client, dashboard.select_one("#opening-northwind"), "Отметить приглашение",
        date="2027-01-03", time="15:45", zone="Europe/Moscow",
    )
    plan, = result.select(".plan")
    assert "Example Northwind Data" in plan.text and "Data Pipeline Engineer" in plan.text
    assert "Отправленное резюме · Версия 2" in plan.text
    assert plan.select_one(".resume").text == receipt.select_one(".resume").text
    assert plan.select_one(".remaining").text == "2 дн. 2 ч 45 мин"
    question = plan.select_one(".question").text
    assert "Прогноз" in question and "?" in question
    assert "Реализуй конвейер" in plan.select_one(".exercise").text
    answer = plan.select_one(".answer")
    assert "опыт проектирования" in answer.text and "опыта реализации пока нет" in answer.text
    assert [result.select_one(link["href"]).text for link in answer.select("a")] == [
        "I designed data pipelines.", "I have no experience implementing data pipelines."
    ]
    return result


def step_7_check_harbor(dashboard):
    harbor = dashboard.select_one("#opening-harbor")
    assert "Example Harbor Analytics" in harbor.text
    assert "Подготовить отклик" in harbor.text
    assert "Имитация отправки" not in harbor.text
    assert not harbor.select(".draft, .interview, .plan")


def test_search_to_interview_twice_across_demo_reset(client_factory):
    now = datetime(2027, 1, 1, 10, tzinfo=timezone.utc)
    with client_factory(clock=lambda: now) as client:
        previous_run = None
        for run in (1, 2):
            letter = f"Dear Northwind team, I would like to discuss pipeline design. (Run {run})"
            opening = step_1_reset_and_search(client)
            draft = step_2_select_northwind(client, opening)
            old_review = step_3_edit_letter(client, draft, letter)
            current = step_4_check_stale_approval(client, old_review, previous_run)
            previous_run = current
            receipt = step_5_approve_revision(client, current, letter)
            result = step_6_prepare_for_interview(client, receipt)
            step_7_check_harbor(result)


def test_stale_reset_form_keeps_progress_and_offers_fresh_confirmation(client_factory):
    with client_factory() as client:
        results = press(client, page(client.get("/")), "Начать поиск")
    with client_factory() as restarted:
        unchanged = press(restarted, results, "Подтвердить сброс")
        assert "Подтверди сброс ещё раз" in unchanged.select_one("[role=alert]").text
        assert len(unchanged.select(".opening")) == 2
        reset = press(restarted, unchanged, "Подтвердить сброс")
        assert not reset.select(".opening")

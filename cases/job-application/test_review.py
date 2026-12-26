from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from threading import Barrier

import pytest

from testing import page


def review_northwind(client):
    results = page(client.post("/search"))
    form = results.select_one("#opening-northwind .prepare")
    dashboard = page(client.request(form["method"], form["action"]))
    link = dashboard.select_one("#draft-northwind a[href^='/telegram']")
    return page(client.get(link["href"])).select_one(".review")


def test_reading_a_review_keeps_the_application_pending(client):
    review = review_northwind(client)
    assert "Example Northwind Data" in review.text and "Data Pipeline Engineer" in review.text
    assert "Версия 1" in review.text and "Ждёт одобрения" in review.text
    assert "Designed data pipelines." in review.select_one(".resume").text
    assert "Dear Example Northwind Data team," in review.select_one(".cover-letter").text
    assert review.find("button", string="Одобрить и отправить")
    assert review.find("button", string="Отклонить")

    telegram = page(client.get("/telegram"))
    assert "Имитация Telegram" in telegram.text
    assert "Ждёт одобрения" in telegram.select_one(".review").text
    assert not telegram.select(".receipt")
    assert "Ждёт одобрения" in page(client.get("/")).select_one("#draft-northwind").text


def action(review, label):
    form = review.find("button", string=label).find_parent("form")
    return form["method"], form["action"]


def edit_form(client, review):
    editor = page(client.request(*action(review, "Изменить")))
    form = editor.select_one("main form")
    assert form.select_one("[name=resume]").text == review.select_one(".resume").text
    assert form.select_one("[name=cover_letter]").text == review.select_one(".cover-letter").text
    return form["method"], form["action"]


def test_candidate_revision_awaits_approval_after_restart(client_factory):
    with client_factory() as client:
        original = review_northwind(client)
        edit = edit_form(client, original)
        resume = "  Data Pipeline Engineer\n\nDesigned A & B.  "
        letter = "Dear Northwind,\n\nI designed <pipelines>.\n"
        response = client.request(*edit, data={"resume": resume, "cover_letter": letter})
        revised = page(response).select_one("#review-northwind-2")
        assert response.url.fragment == revised["id"]
        assert "Ждёт одобрения" in revised.text
        assert "Изменено тобой" in revised.text
        assert not revised.select(".materials a")

    with client_factory() as restarted:
        telegram = page(restarted.get("/telegram"))
        assert not telegram.select(".receipt")
        dashboard = page(restarted.get("/"))
        revision = telegram.select_one("#review-northwind-2")
        for draft in (revision, dashboard.select_one("#draft-northwind")):
            assert "Версия 2" in draft.text and "Ждёт одобрения" in draft.text
            assert draft.select_one(".resume").text == resume
            assert draft.select_one(".cover-letter").text == letter
            assert "Изменено тобой" in draft.text
            assert not draft.select(".materials a")
        previous = telegram.select_one("#review-northwind-1")
        for selector in (".resume", ".cover-letter"):
            document = previous.select_one(selector)
            assert document.text == original.select_one(selector).text
            citation = document.parent.find("a", href=True)
            source = dashboard.select_one(citation["href"].removeprefix("/"))
            assert "I designed data pipelines." in source.text


def test_outdated_actions_link_to_the_correct_revision_and_only_it_can_send(client):
    original = review_northwind(client)
    edit = edit_form(client, original)
    resume = original.select_one(".resume").text
    letter = "  Dear Northwind,\n\nI enjoy design & analysis.\n"
    page(client.request(*edit, data={"resume": resume, "cover_letter": letter}))
    form = page(client.get("/")).select_one("#opening-harbor .prepare")
    page(client.request(form["method"], form["action"]))
    previous = page(client.get("/telegram")).select_one("#review-northwind-1")

    def check_outdated(response):
        telegram = page(response)
        assert not telegram.select(".receipt, textarea")
        notice = telegram.find(id=response.url.fragment)
        assert "Действие не выполнено" in notice.text
        link = notice.find("a", href=True)
        current = telegram.select_one(link["href"])
        assert current["id"] == "review-northwind-2"
        assert "Ждёт одобрения" in current.text
        assert current.select_one(".cover-letter").text == letter
        assert len(telegram.select(".review")) == 3

    for label in ("Одобрить и отправить", "Изменить", "Отклонить"):
        check_outdated(client.request(*action(previous, label)))
    check_outdated(client.request(*edit, data={"resume": "stale", "cover_letter": "stale"}))

    current = page(client.get("/telegram")).select_one("#review-northwind-2")
    sent = page(client.request(*action(current, "Одобрить и отправить")))
    receipt, = sent.select(".receipt")
    assert "Example Northwind Data" in receipt.text and "Версия 2" in receipt.text
    assert "Изменено тобой" in receipt.text
    assert receipt.select_one(".resume").text == resume
    assert receipt.select_one(".cover-letter").text == letter
    assert "Ждёт одобрения" in sent.select_one("#review-harbor-1").text


@pytest.mark.parametrize("decision, status, receipts", [
    ("Отклонить", "Отклонён", 0),
    ("Одобрить и отправить", "Имитация отправки", 1),
])
def test_opening_and_saving_edits_cannot_reopen_a_final_draft(client, decision, status, receipts):
    review = review_northwind(client)
    edit = edit_form(client, review)
    page(client.request(*action(review, decision)))
    for response in (
        client.request(*action(review, "Изменить")),
        client.request(*edit, data={"resume": "replacement", "cover_letter": "replacement"}),
    ):
        telegram = page(response)
        assert not telegram.select("textarea, #review-northwind-2")
        notice = telegram.find(id=response.url.fragment)
        assert status in notice.text
        current = telegram.select_one(notice.a["href"])
        assert status in current.text
        assert len(telegram.select(".receipt")) == receipts
        assert current.select_one(".resume").text == review.select_one(".resume").text
        assert current.select_one(".cover-letter").text == review.select_one(".cover-letter").text
    dashboard = page(client.get("/")).select_one("#draft-northwind")
    assert "Версия 1" in dashboard.text and status in dashboard.text


def test_rejected_draft_cannot_be_approved_from_an_open_tab(client):
    review = review_northwind(client)
    approve = action(review, "Одобрить и отправить")
    rejected = page(client.request(*action(review, "Отклонить")))
    assert "Отклонён" in rejected.select_one(".review").text
    assert not rejected.select(".receipt")

    retry = page(client.request(*approve))
    assert "Отклонён" in retry.select_one(".review").text
    assert not retry.select(".receipt")
    assert "Отклонён" in page(client.get("/")).select_one("#draft-northwind").text


def test_concurrent_approvals_leave_one_exact_receipt_after_restart(client_factory):
    sent = datetime(2026, 12, 26, 13, 30, tzinfo=timezone.utc)
    with client_factory(clock=lambda: sent) as client:
        review = review_northwind(client)
        approve = action(review, "Одобрить и отправить")
        reject = action(review, "Отклонить")
        ready = Barrier(2)

        def submit():
            ready.wait(timeout=5)
            return page(client.request(*approve))

        with ThreadPoolExecutor(max_workers=2) as pool:
            responses = [pool.submit(submit) for _ in range(2)]
            for response in responses:
                assert len(response.result().select(".receipt")) == 1
        assert len(page(client.request(*reject)).select(".receipt")) == 1

    with client_factory() as restarted:
        telegram = page(restarted.get("/telegram"))
        receipt, = telegram.select(".receipt")
        assert "Имитация отправки" in receipt.text
        assert "Example Northwind Data" in receipt.text
        assert "Data Pipeline Engineer" in receipt.text
        assert "Версия 1" in receipt.text
        assert datetime.fromisoformat(receipt.time["datetime"]) == sent
        assert "26.12.2026 13:30:00 UTC" in receipt.time.text
        for selector in (".resume", ".cover-letter"):
            assert receipt.select_one(selector).text == review.select_one(selector).text
        results = page(restarted.get("/"))
        assert "Имитация отправки" in results.select_one("#opening-northwind").text
        assert "Имитация отправки" not in results.select_one("#opening-harbor").text


def test_approval_leads_to_its_receipt_when_another_draft_is_newer(client):
    northwind = review_northwind(client)
    form = page(client.get("/")).select_one("#opening-harbor .prepare")
    page(client.request(form["method"], form["action"]))

    response = client.request(*action(northwind, "Одобрить и отправить"))
    telegram = page(response)
    receipt = telegram.select_one(".receipt")
    assert "Example Northwind Data" in receipt.text
    assert response.url.fragment == receipt["id"]
    pending = telegram.select_one(".review")
    assert "Example Harbor Analytics" in pending.text and "Ждёт одобрения" in pending.text

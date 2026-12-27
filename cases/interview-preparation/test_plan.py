from datetime import datetime, timezone

import pytest

from cases.evidence import Claim
from cases.interview import Practice
from testing import page, press


def submit(client, opening_id="northwind"):
    results = page(client.post("/search"))
    form = results.select_one(f"#opening-{opening_id} .prepare")
    pending = page(client.request(form["method"], form["action"]))
    assert not pending.select(".invitation")
    telegram = page(client.get("/telegram"))
    approval = telegram.find("button", string="Одобрить и отправить").find_parent("form")
    receipt = page(client.request(approval["method"], approval["action"])).select_one(".receipt")
    return page(client.get(receipt.a["href"])), receipt


def test_only_submitted_opening_offers_invitation(client):
    dashboard, _ = submit(client)
    form, = dashboard.select("form.invitation")
    assert form in dashboard.select("#opening-northwind form")
    assert form.select_one("input[type=date][name=date]")
    assert form.select_one("input[type=time][name=time]")
    assert form.select_one("[name=zone]")
    assert not dashboard.select(".plan")


NOW = datetime(2026, 12, 26, 13, 30, tzinfo=timezone.utc)


def invite(client, dashboard, **changes):
    data = {"date": "2026-12-27", "time": "17:45", "zone": "Europe/Moscow"}
    return press(client, dashboard, "Отметить приглашение", **(data | changes))


def test_invitation_from_before_reset_cannot_schedule_a_new_interview(client_factory):
    with client_factory(clock=lambda: NOW) as client:
        previous, _ = submit(client)
        press(client, previous, "Подтвердить сброс")
        current, _ = submit(client)

        stale = invite(client, previous)
        assert not stale.select(".plan")
        assert "Приглашение не сохранено" in stale.select_one("[role=alert]").text
        plan, = invite(client, current, date="2026-12-29").select(".plan")
        assert "29.12.2026 17:45" in plan.time.text


def test_plan_for_submitted_resume_prioritizes_implementation(client_factory):
    with client_factory(clock=lambda: NOW) as client:
        dashboard, receipt = submit(client)
        result = invite(client, dashboard)
        assert not result.select("#opening-harbor .plan")
        plan, = result.select(".plan")
        assert "Example Northwind Data" in plan.text and "Data Pipeline Engineer" in plan.text
        assert "Версия 1" in plan.text
        assert plan.select_one(".resume").text == receipt.select_one(".resume").text
        assert "27.12.2026 17:45" in plan.time.text and "Europe/Moscow" in plan.time.text
        assert "1 дн. 1 ч 15 мин" in plan.select_one(".remaining").text
        assert [row.text for row in plan.select(".requirements dt")] == [
            "Pipeline implementation", "SQL performance tuning", "Pipeline design"
        ]
        assert [row.text for row in plan.select(".requirements dd")] == [
            "Пробел в навыках", "Нет данных в резюме", "Опыт подтверждён"
        ]
        assert "Прогноз" in plan.select_one(".question").text
        assert "?" in plan.select_one(".question").text
        assert "Реализуй" in plan.select_one(".exercise").text
        assert "конвейер" in plan.select_one(".exercise").text
        answer = plan.select_one(".answer")
        assert "опыт проектирования" in answer.text
        assert "опыта реализации пока нет" in answer.text
        sources = [result.select_one(link["href"]).text for link in answer.select("a")]
        assert sources == ["I designed data pipelines.", "I have no experience implementing data pipelines."]


@pytest.mark.parametrize(("changes", "message"), [
    ({"date": "2026-12-26", "time": "16:29"}, "Укажи будущее время"),
    ({"date": "0001-01-01", "time": "00:00"}, "Проверь дату и время"),
    ({"zone": "Europe/Unknown"}, "Выбери часовой пояс"),
    ({"date": "2027-02-29"}, "Проверь дату и время"),
    ({"date": "2027-03-28", "time": "02:30", "zone": "Europe/Berlin"}, "перевода часов"),
    ({"date": "2027-10-31", "time": "02:30", "zone": "Europe/Berlin"}, "перевода часов"),
])
def test_invalid_interview_time_keeps_form_open(client_factory, changes, message):
    with client_factory(clock=lambda: NOW) as client:
        dashboard, _ = submit(client)
        result = invite(client, dashboard, **changes)
        assert message in result.select_one("[role=alert]").text
        assert result.select_one("form.invitation")
        assert not page(client.get("/")).select(".plan")


@pytest.mark.parametrize("citation", [None, "unknown"])
def test_invalid_answer_source_stops_plan_and_identifies_claim(client_factory, citation):
    unsupported = "I implemented data pipelines."

    def invalid_plan(opening, submission):
        return Practice("Как реализовать конвейер?", "Реализуй конвейер.", [
            Claim("I designed data pipelines.", "design"),
            Claim(unsupported, citation),
        ])

    with client_factory(clock=lambda: NOW, generate_plan=invalid_plan) as client:
        dashboard, _ = submit(client)
        result = invite(client, dashboard)
        assert "План не сохранён" in result.text
        assert unsupported in result.select_one("blockquote").text
        assert not page(client.get("/")).select(".plan")


def test_repeat_after_restart_keeps_one_original_plan_and_updates_time_left(client_factory):
    with client_factory(clock=lambda: NOW) as client:
        dashboard, _ = submit(client)
        first = invite(client, dashboard).select_one(".plan")

    with client_factory(clock=lambda: NOW.replace(day=27)) as restarted:
        retry = invite(restarted, dashboard, date="2026-12-29")
        plan, = retry.select(".plan")
        assert plan.time["datetime"] == first.time["datetime"]
        assert "1 ч 15 мин" == plan.select_one(".remaining").text
        assert not retry.select("form.invitation")
        assert len(page(restarted.get("/")).select(".plan")) == 1


def test_design_only_opening_does_not_invent_an_implementation_gap(client_factory):
    with client_factory(clock=lambda: NOW) as client:
        dashboard, receipt = submit(client, "harbor")
        plan, = invite(client, dashboard).select(".plan")
        assert "Example Harbor Analytics" in plan.text and "Data Pipelines Engineer" in plan.text
        assert plan.select_one(".resume").text == receipt.select_one(".resume").text
        assert "Спроектируй" in plan.select_one(".exercise").text
        assert "опыт проектирования" in plan.select_one(".answer").text
        assert "реализации" not in plan.select_one(".answer").text
        assert "Пробел в навыках" not in plan.text

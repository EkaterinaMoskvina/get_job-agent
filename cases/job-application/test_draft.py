import pytest

from cases.application import DraftClaims
from cases.evidence import Claim
from testing import page


def select_opening(client, opening_id):
    results = page(client.post("/search"))
    card = results.select_one(f"#opening-{opening_id}")
    form = card.find("button", string="Подготовить отклик").find_parent("form")
    return page(client.request(form["method"], form["action"]))


def test_selected_opening_keeps_its_pending_draft_after_restart(client_factory):
    with client_factory() as client:
        dashboard = select_opening(client, "northwind")
        draft = dashboard.select_one("#opening-northwind #draft-northwind")
        assert "Версия 1" in draft.text and "Ждёт одобрения" in draft.text
        assert "Data Pipeline Engineer" in draft.select_one(".resume").text
        assert "Designed data pipelines." in draft.select_one(".resume").text
        assert "Dear Example Northwind Data team," in draft.select_one(".cover-letter").text
        assert "I have experience designing data pipelines." in draft.select_one(".cover-letter").text
        assert not dashboard.select_one("#opening-harbor .draft")
        assert dashboard.select_one("#opening-harbor").find("button", string="Подготовить отклик")

    with client_factory() as restarted:
        saved = page(restarted.get("/")).select_one("#draft-northwind")
        assert saved.get_text(strip=True) == draft.get_text(strip=True)


def test_harbor_resume_and_letter_link_to_the_actual_base_resume_entry(client):
    results = select_opening(client, "harbor")
    draft = results.select_one("#draft-harbor")
    assert "Data Pipelines Engineer" in draft.select_one(".resume").text
    assert "Dear Example Harbor Analytics team," in draft.select_one(".cover-letter").text
    for document in (".resume", ".cover-letter"):
        citation = draft.select_one(document).parent.find("a", href=True)
        assert "I designed data pipelines." in results.select_one(citation["href"]).text


@pytest.mark.parametrize("generated, failed_claim", [
    (
        DraftClaims(Claim("Implemented data pipelines."), Claim("I designed pipelines.", "design")),
        "Implemented data pipelines.",
    ),
    (
        DraftClaims(Claim("Designed pipelines.", "design"), Claim("I tuned SQL queries.", "sql")),
        "I tuned SQL queries.",
    ),
])
def test_invalid_citation_identifies_the_claim_and_leaves_no_draft(
    client_factory, generated, failed_claim
):
    with client_factory(generate_draft=lambda opening: generated) as client:
        failure = select_opening(client, "northwind")
        assert failed_claim in failure.select_one("[role=alert]").text
        assert not failure.select(".draft")
        assert not page(client.get("/")).select(".draft")

    with client_factory() as restarted:
        assert select_opening(restarted, "northwind").select_one("#draft-northwind")


def test_missing_evidence_is_distinct_from_a_skill_gap_for_each_opening(client):
    select_opening(client, "northwind")
    results = select_opening(client, "harbor")

    def assessments(opening_id):
        return {
            row.dt.get_text(strip=True): row.dd.get_text(strip=True)
            for row in results.select(f"#draft-{opening_id} .requirements > div")
        }

    assert assessments("northwind") == {
        "Pipeline design": "Опыт подтверждён",
        "Pipeline implementation": "Пробел в навыках",
        "SQL performance tuning": "Нет данных в резюме",
    }
    assert assessments("harbor") == {"Pipeline design": "Опыт подтверждён"}

from cases.search import synthetic_openings
from testing import page


def test_search_shows_both_remote_openings_and_unknown_travel_policy(client):
    dashboard = page(client.get("/"))
    assert not dashboard.select("article[id^=opening-]")
    form = dashboard.find("button", string="Начать поиск").find_parent("form")
    results = page(client.request(form["method"], form["action"]))
    assert len(results.select("article[id^=opening-]")) == 2

    northwind = results.select_one("#opening-northwind").get_text(" ", strip=True)
    assert "Example Northwind Data" in northwind
    assert "Data Pipeline Engineer" in northwind
    assert "Полностью удалённо" in northwind
    assert "USD 6,000" in northwind
    assert "Проектировать" in northwind
    assert "Pipeline implementation" in northwind
    assert "SQL performance tuning" in northwind
    assert "Грузия" in northwind

    harbor = results.select_one("#opening-harbor").get_text(" ", strip=True)
    assert "Example Harbor Analytics" in harbor
    assert "Data Pipelines Engineer" in harbor
    assert "Полностью удалённо" in harbor
    assert "USD 4,800" in harbor
    assert "Pipeline design" in harbor
    assert "Правила работы в поездках не указаны" in harbor


def test_repeated_search_and_restart_keep_two_distinct_openings(client_factory):
    def identities(results):
        return sorted(
            (card["id"], card.h2.get_text(strip=True))
            for card in results.select("article[id^=opening-]")
        )

    expected = [
        ("opening-harbor", "Data Pipelines Engineer"),
        ("opening-northwind", "Data Pipeline Engineer"),
    ]
    with client_factory() as client:
        results = page(client.post("/search"))
        assert identities(results) == expected
        again = results.find("button", string="Повторить поиск").find_parent("form")
        repeated = page(client.request(again["method"], again["action"]))
        assert identities(repeated) == expected

    with client_factory() as restarted:
        assert identities(page(restarted.get("/"))) == expected


def test_search_explains_the_temporary_ranking_and_both_estimates(client_factory):
    with client_factory(source=lambda: reversed(synthetic_openings())) as client:
        results = page(client.post("/search"))
    assert "Временно сортируем вакансии по убыванию дохода за час личной работы" in results.get_text()
    cards = results.select("article[id^=opening-]")
    assert [card["id"] for card in cards] == ["opening-northwind", "opening-harbor"]
    for card, earnings in zip(cards, ["USD 6,000 / 40 ч = USD 150", "USD 4,800 / 40 ч = USD 120"]):
        text = card.get_text(" ", strip=True)
        assert "75%" in text
        assert "40 ч в неделю" in text
        assert "10 ч с учётом проверки" in text
        assert "10 ч × 4 недели = 40 ч" in text
        assert earnings in text


def test_search_notifications_link_to_the_same_ranked_results_without_running_search(client):
    def cards(results):
        return [card.get_text(" ", strip=True) for card in results.select("article[id^=opening-]")]

    def notifications(dashboard):
        link = dashboard.find("a", string="Telegram")
        telegram = page(client.get(link["href"]))
        assert "Имитация Telegram" in telegram.get_text()
        return telegram.find_all("a", string="Посмотреть вакансии")

    assert not notifications(page(client.get("/")))
    first = page(client.post("/search"))
    assert len(notifications(first)) == 1
    again = page(client.post("/search"))
    assert len(cards(again)) == 2
    assert cards(again) == cards(first)
    links = notifications(again)
    assert len(links) == 2
    for link in links:
        linked = page(client.get(link["href"]))
        assert cards(linked) == cards(again)
        assert len(notifications(linked)) == 2

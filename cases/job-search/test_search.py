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

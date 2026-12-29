from bs4 import BeautifulSoup


def page(response):
    assert response.status_code == 200
    return BeautifulSoup(response.text, "html.parser")


def press(client, scope, label, **fields):
    button = scope.find("button", string=label)
    assert button, f"Missing button: {label}"
    form = button.find_parent("form")
    data = {field["name"]: field.get("value", "") for field in form.select("input[name]")}
    data.update({field["name"]: field.text for field in form.select("textarea[name]")})
    assert fields.keys() <= data.keys()
    return page(client.request(form["method"], form["action"], data=data | fields))


def save_job(client, original):
    review = press(client, page(client.get("/jobs")), "Проверить вакансию",
                   source="Telegram", original=original)
    return press(client, review, "Сохранить вакансию")


def advance_feeds(client, started):
    progress = press(client, started, "Продолжить поиск")
    return press(client, progress, "Продолжить поиск")

from testing import page, press


def compare(client, original):
    review = press(client, page(client.get("/jobs")), "Проверить вакансию",
                   source="Telegram", original=original)
    job = press(client, review, "Сохранить вакансию")
    return page(client.get(job.find("a", string="Сравнить резюме")["href"]))


def add_resume(client, name, text):
    press(client, page(client.get("/resumes")), "Добавить резюме", name=name, text=text)


def test_comparison_explains_recommendation_and_keeps_negations_in_context(client):
    add_resume(client, "Бэкенд", "Без опыта в SQL и Excel.\nNo Python experience.\nПишу на C++.")
    add_resume(client, "Отчёты", "Готовлю отчеты в Excel и SQL.\nPython не использую.")
    comparison = compare(client, "Аналитик\nТребования: SQL, Excel, Python, C#, C++, отчёты")
    first, second = comparison.select("article")
    assert first.h2.text == "Отчёты" and "Рекомендация" in first.text
    assert "Готовлю отчеты в Excel и SQL." in first.text
    assert first.select_one(".missing").text.strip() == "Python, C#, C++"
    assert second.h2.text == "Бэкенд" and "Рекомендация" not in second.text
    assert "Без опыта в SQL и Excel." in second.text
    assert second.select_one(".missing").text.strip() == "SQL, Excel, Python, C#, отчёты"


def test_override_uses_only_chosen_profile_and_preserves_original(client):
    original = "Лена Примерова\nМосква\nПишу запросы на SQL.\nPython не использую.\nИзучаю дизайн."
    add_resume(client, "Разработка", "Пишу на Python, SQL, Java. Работала в Банке.")
    add_resume(client, "Аналитика", original)
    comparison = compare(client, "Аналитик\nКомпания: Маяк\nТребования: SQL, Python, Java")
    draft = press(client, comparison.select("article")[1], "Выбрать резюме")
    assert draft.select_one(".original").text == original
    assert "Банке" not in draft.text
    resume = draft.select_one("textarea[name=resume]").text
    letter = draft.select_one("textarea[name=letter]").text
    assert "Аналитик" in resume and original in resume
    assert "SQL" in resume.split(original)[0] and "Python" not in resume.split(original)[0]
    assert "Пишу запросы на SQL." in letter and "Маяк" in letter and "Аналитик" in letter
    assert "дизайн" not in letter and "Python" not in letter and "Java" not in letter
    assert "Аналитика" in draft.text and "Версия 1" in draft.text


def download(client, draft, label):
    response = client.get(draft.find("a", string=label)["href"])
    assert response.status_code == 200
    assert response.headers["content-type"] == "text/plain; charset=utf-8"
    assert response.headers["content-disposition"].startswith("attachment;")
    assert response.headers["x-content-type-options"] == "nosniff"
    return response.content


def test_edits_downloads_stale_forms_and_profile_changes_are_versioned_per_opening(client):
    add_resume(client, "Автор", "Пишу статьи")
    add_resume(client, "Продажи", "Опыт B2B")
    original = "Редактор\nТребования: статьи"
    comparison = compare(client, original)
    first = press(client, comparison.article, "Выбрать резюме")
    before = download(client, first, "Скачать резюме")
    assert before == first.select_one("[name=resume]").text.encode()
    invalid = press(client, first, "Сохранить новую версию", letter=" ")
    assert invalid.select_one("[role=alert]")
    resume, letter = "  Новая версия\n</textarea><script>1</script>  ", "Письмо — №2\n💬"
    second = press(client, first, "Сохранить новую версию", resume=resume, letter=letter)
    assert not second.main.script and "Версия 2" in second.text
    assert download(client, second, "Скачать резюме") == resume.encode()
    assert download(client, second, "Скачать письмо") == letter.encode()
    assert download(client, first, "Скачать резюме") == before
    for stale in (press(client, first, "Сохранить новую версию"),
                  press(client, comparison.article, "Выбрать резюме")):
        assert "устарела" in stale.select_one("[role=alert]").text

    other = compare(client, "Дизайнер\nТребования: Figma")
    assert "Рекомендация" not in other.text and "Открыть черновик" not in other.text
    no_match = press(client, other.article, "Выбрать резюме")
    assert "Версия 1" in no_match.text and "Без подтверждения" in no_match.text
    assert "Figma" not in no_match.select_one("[name=letter]").text
    reopened = compare(client, original)
    assert reopened.find("a", string="Открыть черновик · версия 2")
    third = press(client, reopened.select("article")[1], "Выбрать резюме")
    assert "Версия 3" in third.text and "B2B" in third.text
    old = page(client.get(third.find("a", string="Версия 2")["href"]))
    assert download(client, old, "Скачать резюме") == resume.encode()
    assert not old.select("form") and "B2B" not in old.text


def test_english_free_text_highlights_achievements_in_place_without_contact_details(client):
    add_resume(client, "Writer", "Developer documentation")
    add_resume(client, "Backend", "Alex Sample\nalex.python@example.org\n2024 — Example Ltd\n"
               "• Supported customers.\n• Built Python dashboards.\n• No Docker experience.")
    comparison = compare(client, "Developer\nBuild dashboards with Python and Docker.\n" +
                         " ".join(f"term{i}" for i in range(120)))
    assert comparison.article.h2.text == "Backend"
    assert len(comparison.article.select_one(".missing").text) < 300
    draft = press(client, comparison.article, "Выбрать резюме")
    resume = draft.select_one("[name=resume]").text
    letter = draft.select_one("[name=letter]").text
    assert "2024 — Example Ltd\n• Built Python dashboards.\n• Supported customers." in resume
    assert resume.count("Built Python dashboards.") == 1 and "No Docker experience." in resume
    assert "Developer" in letter and "Built Python dashboards." in letter and "Docker" not in letter
    assert "@" not in letter and "Здравствуйте" not in letter and "Вакансия" not in resume


def test_letter_connects_a_supported_task_with_its_evidence_and_respects_wrapped_negation(client):
    add_resume(client, "Опыт", "Яна Пример\nПишу программы на Python.\nСобираю витрины в SQL.\n"
               "Нет опыта с\nKubernetes и Docker.")
    comparison = compare(client, "Инженер\nТребования: Python, SQL, Docker\n"
                                  "Задачи:\nВнедрить Kubernetes\nРазвивать витрины в SQL")
    assert "Docker" in comparison.article.select_one(".missing").text
    draft = press(client, comparison.article, "Выбрать резюме")
    letter = draft.select_one("[name=letter]").text
    assert "Развивать витрины в SQL" in letter and "Собираю витрины в SQL." in letter
    assert "Docker" not in letter and "Kubernetes" not in letter


def test_full_evidence_for_a_long_comparison_is_expandable(client):
    skills = [f"skill{n}" for n in range(18)]
    lines = [" ".join(skills[n:n+3]) for n in range(0, 18, 3)]
    add_resume(client, "Developer", "\n".join(lines))
    focus = "required " * 100 + " ".join(skills) + " additional"
    comparison = compare(client, "Developer\nRequirements: " + focus)
    assert focus in comparison.section.details.text
    assert "skill17" not in comparison.article.select_one(".supported").text
    assert "skill17" in comparison.article.select_one("details .supported").text
    assert lines[-1] in comparison.article.select_one("details .evidence").text

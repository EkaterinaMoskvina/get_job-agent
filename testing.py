from bs4 import BeautifulSoup


def page(response):
    assert response.status_code == 200
    return BeautifulSoup(response.text, "html.parser")

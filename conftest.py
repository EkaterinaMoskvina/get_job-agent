import os
from uuid import uuid4

import psycopg
import pytest
from fastapi.testclient import TestClient
from psycopg import sql
from psycopg.conninfo import make_conninfo

from start import local_database
from web import create_app


@pytest.fixture(scope="session")
def postgres(tmp_path_factory):
    if url := os.getenv("TEST_DATABASE_URL"):
        yield url
    else:
        with local_database(tmp_path_factory.mktemp("postgres"), 58473) as url:
            yield url


@pytest.fixture
def database_url(postgres):
    url = postgres
    schema = f"test_{uuid4().hex}"
    name = sql.Identifier(schema)
    with psycopg.connect(url, autocommit=True) as conn:
        conn.execute(sql.SQL("CREATE SCHEMA {}").format(name))
        try:
            yield make_conninfo(url, options=f"-c search_path={schema}")
        finally:
            conn.execute(sql.SQL("DROP SCHEMA {} CASCADE").format(name))


@pytest.fixture
def client_factory(database_url):
    def create_client(**dependencies):
        return TestClient(create_app(database_url, **dependencies), base_url="http://127.0.0.1")

    return create_client


@pytest.fixture
def client(client_factory):
    with client_factory() as browser:
        yield browser

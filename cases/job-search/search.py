from collections.abc import Callable, Iterable
from dataclasses import asdict, dataclass

from psycopg import Connection


@dataclass(frozen=True)
class Opening:
    id: str
    employer: str
    title: str
    duties: str
    requirements: list[str]
    monthly_pay: int
    countries: list[str] | None
    baseline_hours: int = 40
    remaining_hours: int = 10


OpeningSource = Callable[[], Iterable[Opening]]


def synthetic_openings() -> list[Opening]:
    return [
        Opening(
            id="northwind",
            employer="Example Northwind Data",
            title="Data Pipeline Engineer",
            duties="Проектировать и внедрять конвейеры данных, ускорять SQL-запросы.",
            requirements=["Pipeline design", "Pipeline implementation", "SQL performance tuning"],
            monthly_pay=6000,
            countries=["Грузия", "Армения", "Турция"],
        ),
        Opening(
            id="harbor",
            employer="Example Harbor Analytics",
            title="Data Pipelines Engineer",
            duties="Проектировать конвейеры данных для аналитики и описывать схемы потоков.",
            requirements=["Pipeline design"],
            monthly_pay=4800,
            countries=None,
        ),
    ]


def initialize(conn: Connection) -> None:
    conn.execute("""
        CREATE TABLE IF NOT EXISTS openings (
            id text PRIMARY KEY,
            employer text NOT NULL,
            title text NOT NULL,
            duties text NOT NULL,
            requirements text[] NOT NULL,
            monthly_pay integer NOT NULL,
            countries text[],
            baseline_hours integer NOT NULL,
            remaining_hours integer NOT NULL
        )
    """)


def run_search(conn: Connection, source: OpeningSource) -> None:
    for item in source():
        conn.execute("""
            INSERT INTO openings (
                id, employer, title, duties, requirements, monthly_pay,
                countries, baseline_hours, remaining_hours
            ) VALUES (
                %(id)s, %(employer)s, %(title)s, %(duties)s, %(requirements)s,
                %(monthly_pay)s, %(countries)s, %(baseline_hours)s, %(remaining_hours)s
            ) ON CONFLICT (id) DO NOTHING
        """, asdict(item))


def openings(conn: Connection) -> list[Opening]:
    return [Opening(**row) for row in conn.execute("SELECT * FROM openings")]


def find_opening(conn: Connection, opening_id: str) -> Opening | None:
    row = conn.execute("SELECT * FROM openings WHERE id = %s", (opening_id,)).fetchone()
    return Opening(**row) if row else None

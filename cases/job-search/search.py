from collections.abc import Callable, Iterable
from dataclasses import asdict, dataclass
from typing import ClassVar

from psycopg import Connection

PIPELINE_DESIGN = "pipeline_design"
PIPELINE_IMPLEMENTATION = "pipeline_implementation"
SQL_TUNING = "sql_tuning"

_REQUIREMENT_LABELS = {
    PIPELINE_DESIGN: "Pipeline design",
    PIPELINE_IMPLEMENTATION: "Pipeline implementation",
    SQL_TUNING: "SQL performance tuning",
}
# Earlier demo runs stored the English labels in the requirements array.
_LEGACY_IDS = {label: key for key, label in _REQUIREMENT_LABELS.items()}


def requirement_label(key: str) -> str:
    return _REQUIREMENT_LABELS.get(key, key)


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
    weeks_per_month: ClassVar[int] = 4

    @property
    def automation_rate(self) -> float:
        return 100 * (self.baseline_hours - self.remaining_hours) / self.baseline_hours

    @property
    def monthly_hours(self) -> int:
        return self.remaining_hours * self.weeks_per_month

    @property
    def effective_hourly_earnings(self) -> float:
        return self.monthly_pay / self.monthly_hours


OpeningSource = Callable[[], Iterable[Opening]]


def synthetic_openings() -> list[Opening]:
    return [
        Opening(
            id="northwind",
            employer="Example Northwind Data",
            title="Data Pipeline Engineer",
            duties="Проектировать и внедрять конвейеры данных, ускорять SQL-запросы.",
            requirements=[PIPELINE_DESIGN, PIPELINE_IMPLEMENTATION, SQL_TUNING],
            monthly_pay=6000,
            countries=["Грузия", "Армения", "Турция"],
        ),
        Opening(
            id="harbor",
            employer="Example Harbor Analytics",
            title="Data Pipelines Engineer",
            duties="Проектировать конвейеры данных для аналитики и описывать схемы потоков.",
            requirements=[PIPELINE_DESIGN],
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


def _from_row(row: dict) -> Opening:
    row["requirements"] = [_LEGACY_IDS.get(key, key) for key in row["requirements"]]
    return Opening(**row)


def openings(conn: Connection) -> list[Opening]:
    items = (_from_row(row) for row in conn.execute("SELECT * FROM openings"))
    return sorted(items, key=lambda item: item.effective_hourly_earnings, reverse=True)


def find_opening(conn: Connection, opening_id: str) -> Opening | None:
    row = conn.execute("SELECT * FROM openings WHERE id = %s", (opening_id,)).fetchone()
    return _from_row(row) if row else None

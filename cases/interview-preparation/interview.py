from collections.abc import Callable
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from zoneinfo import ZoneInfo, available_timezones

from psycopg import Connection
from psycopg.types.json import Jsonb

from cases.application import Submission
from cases.evidence import Claim, Support, assess, validate_claims
from cases.search import PIPELINE_IMPLEMENTATION, Opening

ZONES = sorted(available_timezones())


class InvalidInvitation(ValueError):
    pass


def interview_time(date: str, time: str, zone: str, now: datetime) -> datetime:
    if zone not in ZONES:
        raise InvalidInvitation("Выбери часовой пояс из списка.")
    try:
        local = datetime.strptime(f"{date} {time}", "%Y-%m-%d %H:%M")
        zoned = local.replace(tzinfo=ZoneInfo(zone))
        start = zoned.astimezone(timezone.utc)
    except (ValueError, OverflowError):
        raise InvalidInvitation("Проверь дату и время собеседования.") from None
    # A clock change can skip a local minute or give it two different UTC offsets.
    if zoned.utcoffset() != zoned.replace(fold=1).utcoffset():
        raise InvalidInvitation("Из-за перевода часов время неоднозначно или отсутствует. Укажи его в UTC.")
    if start <= now:
        raise InvalidInvitation("Укажи будущее время собеседования.")
    return start


@dataclass(frozen=True)
class Practice:
    question: str
    exercise: str
    answer: list[Claim]


PlanGenerator = Callable[[Opening, Submission], Practice]


def prepared_practice(opening: Opening, submission: Submission) -> Practice:
    design = Claim("У меня есть опыт проектирования конвейеров данных.", "design")
    if PIPELINE_IMPLEMENTATION not in opening.requirements:
        return Practice(
            "Есть ли у тебя опыт проектирования конвейеров для обработки данных?",
            "Спроектируй конвейер для отчёта о продажах. Нарисуй схему от источника "
            "до отчёта и отметь, где стоит проверять качество данных.",
            [design],
        )
    return Practice(
        "Какой у тебя опыт проектирования и реализации конвейеров данных?",
        "Реализуй конвейер загрузки CSV в таблицу. Запусти его дважды с одним файлом "
        "и проверь, что повторный запуск не добавляет дубликаты.",
        [
            design,
            Claim("А вот опыта реализации пока нет.", "implementation"),
        ],
    )


@dataclass(frozen=True)
class Schedule:
    starts_at: datetime
    zone: str

    def remaining(self, now: datetime) -> str:
        seconds = (self.starts_at.astimezone(timezone.utc) - now).total_seconds()
        minutes = int(seconds // 60)
        if not minutes:
            return "меньше минуты"
        days, rest = divmod(minutes, 1440)
        hours, minutes = divmod(rest, 60)
        return (f"{days} дн. " if days else "") + f"{hours} ч {minutes} мин"


@dataclass(frozen=True)
class Plan(Schedule):
    practice: Practice


def priorities(opening: Opening) -> dict[str, Support]:
    requirements = assess(opening.requirements)
    order = [Support.GAP, Support.MISSING, Support.SUPPORTED]
    return dict(sorted(requirements.items(), key=lambda item: order.index(item[1])))


def initialize(conn: Connection) -> None:
    conn.execute("""
        CREATE TABLE IF NOT EXISTS interview_plans (
            opening_id text PRIMARY KEY REFERENCES submissions(opening_id),
            starts_at timestamptz NOT NULL,
            zone text NOT NULL,
            practice jsonb NOT NULL
        )
    """)


def invite(
    conn: Connection, opening: Opening, submission: Submission,
    date: str, time: str, zone: str, now: datetime, generate: PlanGenerator,
) -> None:
    if conn.execute(
        "SELECT 1 FROM interview_plans WHERE opening_id = %s", (submission.opening_id,)
    ).fetchone():
        return
    starts_at = interview_time(date, time, zone, now)
    practice = generate(opening, submission)
    validate_claims(*practice.answer)
    conn.execute("""
        INSERT INTO interview_plans (opening_id, starts_at, zone, practice)
        VALUES (%s, %s, %s, %s)
        ON CONFLICT (opening_id) DO NOTHING
    """, (submission.opening_id, starts_at, zone, Jsonb(asdict(practice))))


def plans(conn: Connection) -> dict[str, Plan]:
    result = {}
    for row in conn.execute("SELECT * FROM interview_plans"):
        practice = row["practice"]
        practice["answer"] = [Claim(**claim) for claim in practice["answer"]]
        zone = row["zone"]
        starts_at = row["starts_at"].astimezone(ZoneInfo(zone))
        result[row["opening_id"]] = Plan(starts_at, zone, Practice(**practice))
    return result

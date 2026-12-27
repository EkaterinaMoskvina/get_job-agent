from dataclasses import dataclass
from enum import Enum

from cases.search import PIPELINE_DESIGN, PIPELINE_IMPLEMENTATION


@dataclass(frozen=True)
class Claim:
    text: str
    citation: str | None = None


@dataclass(frozen=True)
class Entry:
    requirement: str
    text: str
    has_experience: bool


BASE_RESUME = {
    "design": Entry(PIPELINE_DESIGN, "I designed data pipelines.", True),
    "implementation": Entry(
        PIPELINE_IMPLEMENTATION, "I have no experience implementing data pipelines.", False
    ),
}


class InvalidCitation(ValueError):
    pass


def validate_claims(*claims: Claim) -> None:
    for claim in claims:
        if claim.citation not in BASE_RESUME:
            raise InvalidCitation(claim.text)


class Support(Enum):
    GAP = "Пробел в навыках"
    MISSING = "Нет данных в резюме"
    SUPPORTED = "Опыт подтверждён"


def assess(requirements: list[str]) -> dict[str, Support]:
    known = {
        entry.requirement: Support.SUPPORTED if entry.has_experience else Support.GAP
        for entry in BASE_RESUME.values()
    }
    return {name: known.get(name, Support.MISSING) for name in requirements}

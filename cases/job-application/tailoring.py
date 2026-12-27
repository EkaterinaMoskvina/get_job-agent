"""Local lexical comparison. A shared term alone never establishes proficiency."""

import re
from dataclasses import dataclass

from cases.openings import Opening
from cases.resumes import BaseResume

WORD = re.compile(r"\.?\w+(?:[.-]\w+)*(?:\+\+|#)?")
NEGATIVE = re.compile(
    r"\b(?:не|нет|без|никогда|отсутству\w*|никако\w*|no|not|never|lack\w*|"
    r"without|none|cannot|\w+n['’]t)\b", re.I
)
SKIP = set("""
    a an and about for more you all will that team who this your remote include our job position
    role us looking have their has can are as at be by from in is it of on or the to we with
    need must required requirements experience years year skills knowledge work working ability
    как ищем роль команду команда компания вакансия работа удаленно тебя вас нам будет быть
    и или на в с со для из по от до у во о а к за что это я мы ты вы
    опыт опыта лет года год знание знания навыки умение работы работа работать требуется
    требования владение нужен нужна нужно
""".split())


def terms(text):
    for word in WORD.findall(text):
        key = word.casefold().replace("ё", "е")
        if key not in SKIP and not key.isnumeric():
            yield key, word


@dataclass(frozen=True)
class Comparison:
    profile: BaseResume
    shared: list[str]
    missing: list[str]
    evidence: list[str]


CONTACT = re.compile(r"@|https?://|www\.|\+?\d[\d ()-]{6,}\d", re.I)
BULLET = re.compile(r"^\s*[-•*–]\s+")
DEPENDENT = re.compile(r"^(?:это|также|затем|после|что|this|then|also|which|and)\b", re.I)


def focus(opening: Opening) -> str:
    fields = [opening.requirements, opening.duties]
    return "\n".join(filter(None, fields)) or opening.original or opening.title


def compare(opening: Opening, profile: BaseResume) -> Comparison:
    wanted = {}
    for key, word in terms(focus(opening)):
        wanted.setdefault(key, word)
    found = set()
    evidence = []
    wrapped = False
    for line in profile.text.splitlines():
        negative = NEGATIVE.search(line) or wrapped
        wrapped = negative and not line.rstrip().endswith((".", "!", "?")) and bool(
            re.search(r"[:,]$|\b(?:с|в|на|и|не|без|with|in|no|or|and|using)$", line.rstrip(), re.I)
        )
        if negative or CONTACT.search(line):
            continue
        overlap = wanted.keys() & dict(terms(line)).keys()
        if overlap:
            evidence.append(line)
            found.update(overlap)
    return Comparison(profile, [v for k, v in wanted.items() if k in found],
                      [v for k, v in wanted.items() if k not in found], evidence)


def emphasize(choice: Comparison) -> str:
    """Promote complete bullets within their original role, never across jobs."""
    lines = choice.profile.text.splitlines(keepends=True)
    evidence = set(choice.evidence)
    start = 0
    for i, line in enumerate(lines + [""]):
        if (BULLET.match(line) and line.rstrip().endswith((".", "!"))
                and not DEPENDENT.match(BULLET.sub("", line))
                and not NEGATIVE.search(line) and not re.search(r"\b(?:19|20)\d\d\b", line)):
            continue
        if i - start > 1:
            block = lines[start:i]
            ordered = sorted((s.rstrip("\r\n") for s in block), key=lambda s: s not in evidence)
            lines[start:i] = [s + original[len(original.rstrip("\r\n")):]
                              for s, original in zip(ordered, block)]
        start = i + 1
    return "".join(lines)


def supporting_detail(opening: Opening, choice: Comparison) -> tuple[str, str]:
    shared = dict(terms(" ".join(choice.shared)))

    def overlap(line):
        return len(shared.keys() & dict(terms(line)).keys())

    tasks = [BULLET.sub("", line).strip() for line in opening.duties.splitlines()
             if len(line) <= 140 and not CONTACT.search(line) and not NEGATIVE.search(line)]
    task = max(tasks, key=overlap, default="")
    if not overlap(task):
        task = ""
    if task:
        shared = dict(terms(task))
    examples = [BULLET.sub("", line).strip() for line in choice.evidence
                if len(line) <= 300 and len(line.split()) >= 3
                and line.strip() != choice.profile.text.strip()]
    detail = max(examples, key=overlap, default="")
    return task, detail if overlap(detail) else ""


def prepare(opening: Opening, choice: Comparison) -> tuple[str, str]:
    english = not re.search("[а-яё]", opening.original + choice.profile.text, re.I)
    title = opening.title.strip()
    company = opening.employer.strip()
    highlights = ", ".join(choice.shared[:6])
    task, detail = supporting_detail(opening, choice)
    if english:
        role = f"the {title} role" if title else "the advertised position"
        target = role + (f" at {company}" if company else "")
        heading = f"Application for {target}"
        letter = f"Hello,\n\nI am applying for {target}."
        if highlights:
            heading += f"\nRelevant areas — {highlights}"
        if task:
            letter += f'\n\nI am interested in the task “{task}”.'
        if detail:
            letter += f"\n\n{detail}"
        letter += "\n\nI would welcome a conversation about your team's priorities. Thank you for your time."
    else:
        target = (f" «{title}»" if title else "") + (f" в компании «{company}»" if company else "")
        heading = f"Вакансия{target}"
        letter = f"Здравствуйте!\n\nОткликаюсь на вакансию{target}."
        if highlights:
            heading += f"\nВ фокусе — {highlights}"
        if task:
            letter += f"\n\nМеня заинтересовала задача «{task}»."
        if detail:
            letter += f"\n\n{detail}"
        letter += "\n\nПредлагаю обсудить задачи команды на встрече. С удовольствием отвечу на ваши вопросы."
    return heading + "\n\n" + emphasize(choice), letter

"""Build an ordered chapter practice plan from actual textbook source rows."""
from __future__ import annotations

from dataclasses import dataclass
import json
import re
from typing import Any, Iterable
from unicodedata import normalize

_BOOK = re.compile(r"數學B[1-4]")
_CHAPTER = re.compile(r"^(?:第\s*)?([0-9]+)(?=\s|章|$)")
_ASSESSMENT = re.compile(r"^(?:CH\s*([0-9]+)\s*)?(?:本章)?(?:綜合|自我)評量\s*(?:第|題)?\s*([0-9]+)(?:\s*題)?$", re.I)
_EXAM = re.compile(r"\b([0-9]{2,3})\s*統測\s*([A-Z])?", re.I)
_SECTION = re.compile(r"^([0-9]+)-([0-9]+)")
_SPACE = re.compile(r"\s+")


@dataclass(frozen=True)
class PlannedQuestion:
    row: Any
    source: str
    label: str


@dataclass(frozen=True)
class ChapterPlan:
    questions: tuple[PlannedQuestion, ...]
    missing_textbook_numbers: tuple[int, ...]
    ambiguous_textbook_numbers: tuple[int, ...]

    @property
    def total(self) -> int:
        return len(self.questions)


def _norm(value: object) -> str:
    return normalize("NFKC", str(value or "")).strip()


def _chapter(value: object) -> int | None:
    match = _CHAPTER.match(_norm(value))
    return int(match[1]) if match else None


def _anchor(row: Any) -> dict:
    notes = getattr(row, "notes", None)
    try:
        notes = json.loads(notes) if isinstance(notes, str) else notes
    except (ValueError, TypeError):
        return {}
    value = notes.get("question_anchor") if isinstance(notes, dict) else None
    return value if isinstance(value, dict) else {}


def build_chapter_plan(
    rows: Iterable[Any], *, volume: str, chapter: str,
    active_b4_ids: frozenset[int] | None = None, textbook_limit: int | None = None,
    exam_chapter_by_skill: dict[str, str] | None = None,
) -> ChapterPlan:
    chapter_no = _chapter(chapter)
    if not _BOOK.fullmatch(volume) or not chapter_no:
        return ChapterPlan((), (), ())
    books: dict[int, dict[str, Any]] = {}
    exams: dict[str, tuple[tuple, PlannedQuestion]] = {}
    for row in rows:
        if row.source_curriculum != "vocational" or row.source_volume != volume:
            continue
        source_chapter = row.source_chapter
        if row.problem_type == "exam_practice" and exam_chapter_by_skill:
            source_chapter = exam_chapter_by_skill.get(getattr(row, "skill_id", ""), source_chapter)
        if _chapter(source_chapter) != chapter_no:
            continue
        if volume == "數學B4" and (active_b4_ids is None or row.id not in active_b4_ids):
            continue
        stem_key = _SPACE.sub("", _norm(row.problem_text))
        if not stem_key:
            continue
        source_label = _norm(row.source_description)
        anchor = _anchor(row)
        if row.problem_type == "self_assessment":
            match = _ASSESSMENT.fullmatch(source_label)
            if not match:
                continue
            if match[1] and int(match[1]) != chapter_no:
                # Legacy B1 chapter 2/3 imports reused a CH1 label. The actual
                # source chapter is stored separately; chapter scope was checked above.
                if not (volume == "數學B1" and not anchor and match[1] == "1"):
                    continue
            number = int(match[2])
            anchor_number = _norm(anchor.get("question_number"))
            if number < 1 or (anchor_number and anchor_number != str(number)):
                continue
            if textbook_limit is not None and number > textbook_limit:
                continue
            books.setdefault(number, {}).setdefault(stem_key, row)
        elif row.problem_type == "exam_practice":
            match = _EXAM.search(source_label)
            if not match:
                continue
            section = _SECTION.match(_norm(row.source_section))
            section_no = int(section[2]) if section else 999
            source_order = _norm(anchor.get("source_order"))
            order = int(source_order) if source_order.isdecimal() else 999
            key = (section_no, order, -int(match[1]), match[2] or "", stem_key)
            # A textbook source order is not an official exam question number.
            label = match[1] + " 統測" + (f" {match[2].upper()}" if match[2] else "")
            entry = (key, PlannedQuestion(row, "exam", label))
            if stem_key not in exams or key < exams[stem_key][0]:
                exams[stem_key] = entry
    last = max(books, default=0)
    missing = tuple(i for i in range(1, last + 1) if i not in books)
    ambiguous = tuple(i for i in sorted(books) if len(books[i]) > 1)
    questions = [
        PlannedQuestion(next(iter(books[i].values())), "textbook", f"課本第 {i} 題")
        for i in sorted(books) if len(books[i]) == 1
    ]
    textbook_stems = {k for same_number in books.values() for k in same_number}
    questions.extend(entry[1] for k, entry in sorted(exams.items(), key=lambda pair: pair[1][0])
                     if k not in textbook_stems)
    return ChapterPlan(tuple(questions), missing, ambiguous)

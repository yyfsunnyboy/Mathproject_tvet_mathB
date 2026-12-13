"""Opt-in B4 textbook choice contracts bound to the exact reviewed stem."""
from __future__ import annotations

import hashlib
import json
import re

from core.gencode.single_choice_contract import build_single_choice_contract
from core.gencode.v3_presentation_inference import split_question_stem_and_abcd_choices


def resolve_reviewed_b4_choice(row, presentation_stem: str) -> tuple[bool, dict | None]:
    """Return (review_required, contract). An explicit but stale review fails closed."""
    if getattr(row, "source_curriculum", None) != "vocational" or getattr(row, "source_volume", None) != "數學B4":
        return False, None
    if getattr(row, "problem_type", None) not in {"self_assessment", "advanced_exercise", "exam_practice", "textbook_example", "in_class_practice", "textbook_exercise"}:
        return False, None
    raw = getattr(row, "notes", None)
    try:
        notes = json.loads(raw) if isinstance(raw, str) and raw.strip() else raw
    except (TypeError, ValueError):
        return False, None
    if not isinstance(notes, dict) or "b4_reviewed_choice" not in notes:
        return False, None
    review = notes["b4_reviewed_choice"]
    if not isinstance(review, dict) or review.get("mode") not in {"single_choice", "multi_choice"}:
        return True, None
    source = getattr(row, "problem_text", "") or ""
    if review.get("source_sha256") != hashlib.sha256(source.encode("utf-8")).hexdigest():
        return True, None
    stem, options, _ = split_question_stem_and_abcd_choices(presentation_stem)
    label = review.get("correct_label")
    source_count = review.get("source_choice_count", 4)
    if source_count not in (3, 4) or (source_count == 3 and review["mode"] != "single_choice"):
        return True, None
    if not stem or [option["key"] for option in options] != list("ABCD"[:source_count]):
        return True, None
    # Printed hints following option D belong to the prompt, not to that choice.
    last = options[-1]
    trailing = re.search(r"[（(]\s*(?:提示|說明)\s*[：:]", last["text"])
    if trailing and trailing.start() > 0:
        stem += "\n" + last["text"][trailing.start():].strip()
        last["text"] = last["text"][:trailing.start()].rstrip("。．.,，;； ")
    if review["mode"] == "multi_choice":
        labels = review.get("correct_labels")
        if not isinstance(labels, list) or not labels or any(not isinstance(x, str) or x not in "ABCD" or len(x) != 1 for x in labels):
            return True, None
        if len(set(labels)) != len(labels):
            return True, None
        # A source-format marker after D belongs in the prompt and must not
        # become part of option D.
        last["text"] = re.sub(r"\s*[（(]可複選[）)]\s*$", "", last["text"]).rstrip("。 ")
        stem += "\n（可複選）"
        return True, {
            "stem": stem, "choices": options, "answer_type": "multi_choice",
            "correct_answer": ",".join(sorted(labels)),
            "checker_key": "b4_reviewed_choice_set", "equivalence_type": "unordered_solution_set",
        }
    if getattr(row, "problem_type", None) not in {"self_assessment", "exam_practice", "textbook_example", "in_class_practice", "textbook_exercise"}:
        return True, None
    if getattr(row, "problem_type", None) == "exam_practice":
        # Source citation at the end is provenance, not part of choice D.
        last["text"] = re.sub(r"[〔【]\s*\d{2,3}\s*統測\s*[A-Z]?\s*[〕】]\s*$", "", last["text"]).rstrip("。 ")
    canonical = next((option["text"] for option in options if option["key"] == label), None)
    if not canonical:
        return True, None
    try:
        contract = build_single_choice_contract(
            canonical,
            source_choices=options,
            source_answer_label=label,
            preserve_source_choices=True,
            curriculum_profile="vocational" if source_count == 4 else None,
        )
    except ValueError:
        return True, None
    contract["stem"] = stem
    return True, contract


def reviewed_choice_set_matches(submitted: object, canonical: object) -> bool:
    """Compare exactly the selected A–D labels. Reject duplicate/malformed tokens."""
    def parse(value: object) -> frozenset[str] | None:
        if not isinstance(value, str):
            return None
        clean = value.strip().upper()
        if not re.fullmatch(r"[A-D](\s*[,，、]\s*[A-D]){0,3}", clean):
            return None
        labels = re.findall(r"[A-D]", clean)
        return frozenset(labels) if len(set(labels)) == len(labels) else None

    expected = parse(canonical)
    return expected is not None and parse(submitted) == expected

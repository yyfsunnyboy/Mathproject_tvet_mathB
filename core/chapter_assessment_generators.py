"""Chapter worksheet routing: an original's position is a syllabus anchor, not its prompt."""
from dataclasses import dataclass
from importlib import import_module

from core.b1_practice_stages import is_staged_skill
from core.legacy_generator_adapter import invoke_skill_generate, normalize_runtime_value
from core.practice_type_mastery import get_skill_type_progress, normalize_type_id
from core.practice_type_rotation import get_practice_type_pool


@dataclass(frozen=True)
class GeneratorSlot:
    skill_id: str
    mastery_id: str
    runtime_type: str
    component_id: str | None = None
    recovered: bool = False
    b4_variant: bool = False
    source_id: int | None = None
    b4_source: tuple | None = None
    source_position: int | None = None


def _assessment_types(skill_id):
    if not is_staged_skill(skill_id):
        return ()
    return next((s["types"] for s in get_skill_type_progress(0, skill_id)["stages"]
                 if s["id"] == "assessment"), ())


def _b4_slot(row, assessment, skill_id):
    from core.b4_curriculum_variants import is_assessment_variant
    from core.b4_practice_policy import b4_staged_originals, b4_staged_route

    originals=b4_staged_originals(skill_id)
    for mastery_id in assessment:
        is_variant = is_assessment_variant(skill_id, mastery_id, include_existing=True)
        if mastery_id in originals:
            if row.id in originals[mastery_id][1] and is_variant:
                return GeneratorSlot(skill_id, mastery_id, mastery_id, b4_variant=True)
            continue
        runtime_type, components=b4_staged_route(skill_id, mastery_id)
        cid=f"src_{row.id}"
        if cid in components:
            if is_variant:
                return GeneratorSlot(skill_id, mastery_id, mastery_id, b4_variant=True)
            return GeneratorSlot(skill_id, mastery_id, components[cid], cid)
    return None


def resolve_slot(row):
    """Resolve only a proven assessment route. Never substitute nearby or fixed textbook content."""
    metadata=getattr(row, "assessment", None)
    if metadata:
        skill_id=metadata["skill_id"]
        mastery_id=metadata["type_id"]
        if mastery_id in _assessment_types(skill_id):
            return GeneratorSlot(skill_id, mastery_id, mastery_id, recovered=True, source_position=-row.id)
        return None
    skill_id=str(getattr(row, "skill_id", "") or "")
    from core.chapter_assessment_registry import b4_owner, b4_source
    from core.legacy_chapter_source_variants import FIXED, MISSING

    row_id=getattr(row,"id",None)
    if row_id in MISSING and not skill_id.startswith("vh_數學B4_"):
        suffix,kind=MISSING[row_id]
        skill_id=f"vh_{row.source_volume}_{suffix}"
        if kind in _assessment_types(skill_id):
            return GeneratorSlot(skill_id, kind, kind, source_id=row_id)
        return None
    if skill_id.startswith("vh_數學B4_"):
        src=b4_source(row)
        owner=b4_owner(row,src)
        assessment=_assessment_types(owner)
        if src:
            kind,chapter,position=src
            if kind in assessment:
                return GeneratorSlot(owner,kind,kind,b4_source=(chapter,position))
            return None
        return _b4_slot(row,assessment,owner) if assessment else None
    assessment=_assessment_types(skill_id)
    if not assessment:
        return None
    for runtime_type, candidates in get_practice_type_pool(skill_id).items():
        mastery_id=normalize_type_id(runtime_type)
        if mastery_id not in assessment:
            continue
        for candidate in candidates:
            if candidate.get("textbook_example_id") == row.id:
                if row_id in FIXED:
                    return GeneratorSlot(skill_id,mastery_id,runtime_type,source_id=row_id)
                return GeneratorSlot(skill_id, mastery_id, runtime_type, candidate["component_id"])
    return None


# If there is no exam-specific generator, use this reviewed existing assessment
# exercise instead. The UI labels such entries as same-Skill, not as exam variants.
_B4_RELATED_ASSESSMENTS = {
    13298: "chapter_assess_product_of_independent_categories_choice",
    13323: "chapter_assess_order_with_country_blocks_choice",
    13362: "chapter_assess_meal_mixed_selection_choice",
    13381: "chapter_assess_binomial_mixed_coefficient_choice",
    13500: "chapter_assess_dice_sum_lower_bound_probability_choice",
    13446: "chapter_assess_transformed_mean_choice",
}


def resolve_exam_slots(questions, originals, volume):
    """Select only published assessment generators, without using scanned content."""
    from types import SimpleNamespace
    from core.b1_practice_stages import VERIFIED_EXAM_COMPONENT_SKILLS
    from core.chapter_assessment_registry import b4_assessment_routes

    rows_by_id = {row.id: row for row in originals if row.problem_type == "exam_practice"}
    result = {}
    for q in questions:
        if q.source != "exam":
            continue
        row = q.row
        source = rows_by_id.get(getattr(row, "historical_source_id", row.id))
        if source is None or source.source_volume != volume:
            continue
        slot = resolve_slot(source)
        if not slot and source.id in VERIFIED_EXAM_COMPONENT_SKILLS:
            owning_source = SimpleNamespace(
                id=source.id, source_volume=volume,
                skill_id=VERIFIED_EXAM_COMPONENT_SKILLS[source.id],
            )
            slot = resolve_slot(owning_source)
        if slot:
            result[row.id] = (slot, True)
            continue
        related = _B4_RELATED_ASSESSMENTS.get(source.id) if volume == "數學B4" else None
        if related and related in _assessment_types(source.skill_id):
            routes = b4_assessment_routes(source.skill_id).get(related, ())
            if routes:
                chapter, pos = routes[0]
                result[row.id] = (GeneratorSlot(source.skill_id, related, related,
                                               b4_source=(chapter, pos)), False)
    return result


def generate_slot(slot, seed, *, shared_seed=None):
    if slot.b4_source:
        from core.b4_chapter_assessment_variants import generate
        data=generate(slot.skill_id,*slot.b4_source,seed,shared_seed=shared_seed)
    elif slot.source_id:
        from core.legacy_chapter_source_variants import generate
        data=generate(slot.skill_id,slot.mastery_id,slot.source_id,seed,shared_seed=shared_seed)
    elif slot.recovered:
        from core.recovered_chapter_assessment_variants import generate
        data=generate(slot.skill_id, slot.mastery_id, seed, position=slot.source_position)
    elif slot.b4_variant:
        from core.b4_curriculum_variants import generate
        data=generate(slot.skill_id, slot.mastery_id, seed)
    else:
        mod=import_module(f"skills.{slot.skill_id}")
        data=normalize_runtime_value(invoke_skill_generate(
            mod, level=1, seed=seed, component_id=slot.component_id,
            problem_type_id=slot.runtime_type, skill_id=slot.skill_id,
        ))
    if not isinstance(data, dict):
        raise ValueError("Assessment generator did not return a question")
    actual_component=data.get("component_id", data.get("generator_key"))
    if slot.component_id and actual_component != slot.component_id:
        raise ValueError("Assessment generator returned a different component")
    return {**data, "mastery_problem_type_id":slot.mastery_id,
            "practice_stage":"assessment", "practice_stage_review":True}



def legacy_source_by_number(original, originals):
    """Use official source position and reviewed statement; never map by title alone."""
    import re
    from difflib import SequenceMatcher
    from unicodedata import normalize
    from core.chapter_self_practice import _ASSESSMENT, _chapter

    def stem(value):
        value=normalize("NFKC",value)
        value=re.sub(r"\(A\).*","",value,flags=re.S)
        value=re.sub(r"\\(?:left|right|overline|quad|mathrm)","",value)
        return re.sub(r"[\\(){}\s。，．,；;.!_=]","",value)

    ranked=[]
    source=stem(original.problem_text)
    for row in originals:
        if (row.problem_type!="self_assessment" or row.source_volume!=original.source_volume
                or _chapter(row.source_chapter)!=original.chapter_number):
            continue
        label=_ASSESSMENT.fullmatch(normalize("NFKC",row.source_description or "").strip())
        if not label or int(label[2]) != -original.id:
            continue
        score=SequenceMatcher(None,source,stem(row.problem_text)).ratio()
        if score>=0.79:
            ranked.append((score,row))
    verified_low_similarity = {(2, 3, 10): 11807, (2, 4, 8): 11892,
                               (3, 1, 10): 11952, (3, 3, 4): 12119,
                               (3, 3, 18): 12116, (3, 3, 19): 12125}
    known_id=verified_low_similarity.get((int(original.source_volume[-1]),original.chapter_number,-original.id))
    if known_id is not None:
        found=[r for r in originals if r.id==known_id and r.source_volume==original.source_volume
               and _chapter(r.source_chapter)==original.chapter_number and r.problem_type=="self_assessment"]
        if len(found)==1:
            return found[0]
    ranked.sort(key=lambda entry: entry[0],reverse=True)
    if ranked and (len(ranked)==1 or ranked[0][0]-ranked[1][0]>=0.04):
        return ranked[0][1]
    return None


def variant_signature(prepared, *, ignore_choice_order=False):
    """Compare displayed content, excluding answers, runtime IDs and grading data."""
    if not prepared:
        return None
    _, candidate = prepared
    choices = candidate.get("choices")
    if ignore_choice_order and choices:
        from core.routes.practice import _choice_item_label_text

        choices = tuple(sorted(_choice_item_label_text(item, index)[1] for index, item in enumerate(choices)))
    return (candidate.get("question_text"), choices, *(candidate.get(field) for field in (
        "image_base64", "visual_spec", "diagram_spec", "image_assets", "table_data",
    )))


def build_variant(row, *, round_id, key, position, revision=0, slot=None):
    """Keep the shared data seed stable; vary only the chosen item's seed."""
    import hashlib

    from flask import current_app
    from core.routes.practice import (
        _canonicalize_route_payload, _choice_item_label_text,
        _prepare_runtime_session_payload, _question_delivery_errors,
    )

    slot = slot or resolve_slot(row)
    if not slot:
        return None
    item_key = f"{key}:{position}:{round_id}"
    if revision:
        item_key += f":revision:{revision}"
    token = hashlib.sha256(item_key.encode()).hexdigest()
    seed = int(token[:8], 16) % 1_000_000_000
    shared_seed = int(hashlib.sha256(f"{key}:{round_id}".encode()).hexdigest()[:8], 16)
    for retry in range(5):
        try:
            raw = generate_slot(slot, seed + 7919 * retry, shared_seed=shared_seed)
            candidate = _prepare_runtime_session_payload(_canonicalize_route_payload(raw), slot.skill_id, [])
            choices = [_choice_item_label_text(option, index)
                       for index, option in enumerate(candidate.get("choices") or ())]
            if (not _question_delivery_errors(candidate) and len(choices) == 4
                    and len({text for _, text in choices}) == 4):
                if (key == "B1-3" and 8 <= position <= 14 and
                        slot.component_id == f"src_{(4721, 4722, 4707, 4708, 4709, 4710, 4711)[position - 8]}"):
                    steps = raw.get("explanation_steps") or raw.get("solution_steps")
                    if isinstance(steps, (list, tuple)) and steps:
                        candidate["reference_solution"] = list(steps)
                return slot.skill_id, candidate
        except (ValueError, RuntimeError, LookupError, ImportError, TypeError):
            current_app.logger.warning("Rejected a chapter variant for %s/%s (try %s)", key, position, retry+1)
    return None

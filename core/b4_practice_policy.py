"""Verified B4 staged-practice types; legacy/manual routes stay outside mastery."""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path


_PREFIX = "vh_數學B4_"
_STAGE_IDS = ("basic", "advanced", "assessment")

B4_REFERENCE_ONLY_SKILLS = frozenset(_PREFIX + suffix for suffix in (
    "TreeDiagramCounting", "PascalTriangle", "HistogramsAndFrequencyPolygons",
))


@lru_cache(maxsize=1)
def _skill_rows() -> dict[str, dict[str, tuple[str, str, dict[str, str]]]]:
    raw = json.loads(Path(__file__).with_name("b4_practice_stage_sources.json").read_text(encoding="utf-8"))
    skills: dict[str, dict[str, tuple[str, str, dict[str, str]]]] = {}
    for skill_id, stages in raw["skills"].items():
        if not skill_id.startswith(_PREFIX) or set(stages) != set(_STAGE_IDS):
            raise ValueError(f"Invalid B4 stage map for {skill_id}")
        types: dict[str, tuple[str, str, dict[str, str]]] = {}
        components_seen: set[str] = set()
        for stage in _STAGE_IDS:
            for row in stages[stage]:
                if isinstance(row, str):
                    mastery_id = runtime_id = row
                    components: dict[str, str] = {}
                else:
                    mastery_id = row["id"]
                    runtime_id = row["runtime_type"]
                    components = {cid: runtime_id for cid in row["components"]}
                    for cid, route_type in row.get("component_routes", {}).items():
                        if cid not in components or not route_type:
                            raise ValueError(f"Invalid B4 component route: {skill_id}/{mastery_id}/{cid}")
                        components[cid] = route_type
                    if not components or not all(c.startswith("src_") and c[4:].isdigit() for c in components):
                        raise ValueError(f"Invalid B4 component map: {skill_id}/{mastery_id}")
                if not mastery_id or mastery_id in types or components_seen.intersection(components):
                    raise ValueError(f"Repeated B4 task or component: {skill_id}/{mastery_id}")
                components_seen.update(components)
                types[mastery_id] = (stage, runtime_id, components)
        if types:
            skills[skill_id] = types
    return skills


def b4_staged_types(skill_id: str) -> dict[str, str]:
    """Return confirmed mastery IDs and stages, in prescribed order."""
    generated = {key: row[0] for key, row in _skill_rows().get(skill_id, {}).items()}
    originals = {key: row[0] for key, row in b4_staged_originals(skill_id).items()}
    if set(generated).intersection(originals):
        raise ValueError(f"Duplicate generated and original B4 mastery IDs: {skill_id}")
    from core.chapter_assessment_registry import b4_assessment_routes

    configured = {**generated, **originals}
    for kind in b4_assessment_routes(skill_id):
        configured.setdefault(kind, 'assessment')
    return {key: value for stage in _STAGE_IDS for key, value in configured.items() if value == stage}


def b4_staged_route(skill_id: str, mastery_id: str) -> tuple[str, dict[str, str]]:
    """Return the underlying runtime type and explicitly verified V3 sources."""
    from core.b4_curriculum_variants import is_assessment_variant, is_variant

    if is_variant(skill_id, mastery_id) or is_assessment_variant(skill_id, mastery_id):
        return mastery_id, {}
    from core.chapter_assessment_registry import b4_assessment_routes

    configured = _skill_rows().get(skill_id, {})
    if mastery_id not in configured and mastery_id in b4_assessment_routes(skill_id):
        return mastery_id, {}
    _, runtime_id, components = configured[mastery_id]
    return runtime_id, dict(components)


def is_b4_staged_skill(skill_id: str) -> bool:
    return skill_id in _skill_rows() or bool(b4_staged_originals(skill_id))


def b4_default_completed_review_stage(skill_id: str, stages: list[dict]) -> str:
    """Ordinary next-question continues basic practice after completing all stages."""
    if not skill_id.startswith(_PREFIX):
        return ""
    actual = [stage for stage in stages if stage["total"]]
    if actual and all(stage["complete"] for stage in actual):
        return "basic" if any(stage["id"] == "basic" for stage in actual) else actual[0]["id"]
    return ""


def b4_next_completed_review_component(
    skill_id: str, stage_types: list[str], previous_component: str,
) -> tuple[str, str] | None:
    """Rotate through generated and original types; handle componentless generators."""
    from core.b4_curriculum_variants import is_variant

    choices = []
    originals = b4_staged_originals(skill_id)
    for mastery in stage_types:
        if mastery in originals and not is_variant(skill_id, mastery):
            keys = [f"original:{row_id}" for row_id in originals[mastery][1]]
        else:
            keys = list(b4_staged_route(skill_id, mastery)[1]) or [f"runtime:{mastery}"]
        choices.extend((mastery, key) for key in keys)
    if not choices:
        return None
    order = [component for _, component in choices]
    return choices[(order.index(previous_component) + 1) % len(choices)] if previous_component in order else choices[0]


@lru_cache(maxsize=1)
def _original_specs() -> dict:
    from core.b4_reference_grade_specs import load_reference_grade_specs

    specs = json.loads(Path(__file__).with_name("b4_original_mastery_sources.json").read_text(encoding="utf-8"))
    for anchor, new in load_reference_grade_specs().items():
        group = specs.setdefault(new["skill_id"], {}).setdefault(new["stage"], {})
        anchors = group.setdefault(new["mastery_id"], [])
        if anchor not in anchors:
            anchors.append(anchor)
    return specs


def b4_staged_originals(skill_id: str) -> dict:
    """Map mandatory types to usable originals in the active, reviewed B4 bank."""
    from flask import g, has_request_context

    specs = _original_specs().get(skill_id, {})
    if not specs or not has_request_context():
        return {}
    cache = g.setdefault("_b4_staged_originals", {})
    if skill_id in cache:
        return cache[skill_id]

    from flask_login import current_user
    from sqlalchemy import text
    from core.b4_reviewed_textbook_choice import resolve_reviewed_b4_choice
    from core.b4_reviewed_textbook_written import resolve_b4_written_entry
    from core.b4_textbook_catalog import active_b4_textbook_ids
    from core.textbook_source_dependency import compose_practice_stem, resolve_for_model_row, standalone_blocked
    from models import TextbookExample, db

    result = cache[skill_id] = {}
    if not current_user.is_authenticated:
        return result
    if "_b4_active_reviewed_ids" not in g:
        g._b4_active_reviewed_ids = active_b4_textbook_ids(db.session)
    active = g._b4_active_reviewed_ids
    if not active:
        return result
    membership = db.session.execute(text(
        "SELECT m.anchor_id, m.textbook_example_id FROM b4_textbook_catalog_members m "
        "JOIN b4_textbook_catalog_versions v ON v.version = m.version "
        "JOIN textbook_examples t ON t.id = m.textbook_example_id "
        "WHERE v.active = 1 AND t.skill_id = :skill"
    ), {"skill": skill_id}).all()
    anchors = {anchor: row_id for anchor, row_id in membership if row_id in active}
    for stage in _STAGE_IDS:
        for mastery_type, expected in specs.get(stage, {}).items():
            accepted = []
            for anchor in expected:
                row_id = anchors.get(anchor)
                row = db.session.get(TextbookExample, row_id) if row_id is not None else None
                if row is None:
                    continue
                dependency = resolve_for_model_row(row)
                if standalone_blocked(dependency):
                    continue
                stem = compose_practice_stem(dependency, row.problem_text or "")
                written = resolve_b4_written_entry(row)
                _, choice = resolve_reviewed_b4_choice(row, stem)
                if choice is not None or written and written["mode"] == "graded":
                    accepted.append(row_id)
            if accepted:
                result[mastery_type] = (stage, tuple(accepted))
    return result

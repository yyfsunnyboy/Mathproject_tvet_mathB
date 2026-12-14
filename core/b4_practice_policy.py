"""Verified B4 staged-practice types; legacy/manual routes stay outside mastery."""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path


_PREFIX = "vh_數學B4_"
_STAGE_IDS = ("basic", "advanced", "assessment")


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
    return {key: row[0] for key, row in _skill_rows().get(skill_id, {}).items()}


def b4_staged_route(skill_id: str, mastery_id: str) -> tuple[str, dict[str, str]]:
    """Return the underlying runtime type and explicitly verified V3 sources."""
    _, runtime_id, components = _skill_rows()[skill_id][mastery_id]
    return runtime_id, dict(components)


def is_b4_staged_skill(skill_id: str) -> bool:
    return skill_id in _skill_rows()


def b4_default_completed_review_stage(skill_id: str, stages: list[dict]) -> str:
    """After mastery, avoid the single fixed assessment on these verified cards."""
    if skill_id not in {_PREFIX + suffix for suffix in (
        "AdditionPrinciple", "PermutationOfNonDistinctObjects", "DispersionMeasures",
    )}:
        return ""
    actual = [stage for stage in stages if stage["total"]]
    if actual and all(stage["complete"] for stage in actual):
        return "basic"
    return ""


def b4_next_completed_review_component(
    skill_id: str, stage_types: list[str], previous_component: str,
) -> tuple[str, str] | None:
    """Cycle only through verified sources when the stage specifies components."""
    choices = [
        (mastery, component)
        for mastery in stage_types
        for component in b4_staged_route(skill_id, mastery)[1]
    ]
    if not choices:
        return None
    order = [component for _, component in choices]
    return choices[(order.index(previous_component) + 1) % len(choices)] if previous_component in order else choices[0]

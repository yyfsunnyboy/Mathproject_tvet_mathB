"""Staged practice for explicitly released general-high units.

One declared pool serves both routing and denominators. This module
owns no mathematical operation and never uses a vocational domain.
"""
from __future__ import annotations

import json
import os
from functools import lru_cache
from pathlib import Path

from flask import has_app_context

STAGE_KEYS = ("basic", "advanced", "assessment")


@lru_cache(maxsize=1)
def _profiles():
    p = Path(__file__).resolve().parent.parent / "configs/general_high_stage_preview.json"
    data = json.loads(p.read_text(encoding="utf8"))
    if data["schema"] != 1:
        raise ValueError("Unsupported general-high preview schema")
    units = list(data["units"])
    # The Math 2 trial is loaded only in a separately started preview process.
    if os.environ.get("MATHPROJECT_MATH2_ISOLATED_PREVIEW") == "1":
        trial = json.loads(p.with_name("general_high_math2_unit1_isolated_preview.json").read_text(encoding="utf8"))
        if trial.get("schema") != 1 or any(u.get("volume") != "數學2" for u in trial.get("units", [])):
            raise ValueError("Invalid Math 2 isolated preview")
        units.extend(trial["units"])
    seen = set()
    for unit in units:
        if unit["curriculum"] != "general" or unit["status"] != "released":
            raise ValueError("Invalid general-high release profile")
        for skill, entry in unit["skills"].items():
            if not skill.startswith("gh_") or skill in seen:
                raise ValueError(f"Duplicate or non-general-high Skill: {skill}")
            seen.add(skill)
        worksheet = unit["worksheet"]
        if len({row["example"] for row in worksheet}) != len(worksheet):
            raise ValueError("Duplicate worksheet position")
        if any(row["skill"] not in unit["skills"] for row in worksheet):
            raise ValueError("Worksheet points outside its unit")
    return tuple(units)


@lru_cache(maxsize=1)
def _catalog():
    return {key: value for unit in _profiles() for key, value in unit["skills"].items()}


def general_high_chapter_preview(volume: str, chapter: str):
    for unit in _profiles():
        if unit["volume"] == volume and unit["unit"] == chapter and any(
            general_high_preview_enabled(sid) for sid in unit["skills"]
        ):
            return unit
    return None


def checked_general_high_worksheet(unit):
    """Check coverage, provenance and active routes before exposing any worksheet."""
    import re
    from models import TextbookExample

    rows = TextbookExample.query.filter_by(
        source_curriculum=unit["curriculum"], source_volume=unit["volume"], source_chapter=unit["unit"]
    ).all()
    labels = {}
    for row in rows:
        match = re.match(r"^\s*\d+\s*習題\s*(觀念澄清|觀念題|基礎題|進階題)\s*(\d+)", row.source_description or "")
        if match:
            kind, number = match.groups()
            labels[row.id] = ({"觀念澄清": 0, "觀念題": 0, "基礎題": 1, "進階題": 2}[kind], int(number), row.skill_id)
    slots = unit["worksheet"]
    if [row["example"] for row in slots] != sorted(labels, key=labels.get):
        raise ValueError("Workbook order differs from verified textbook scope")
    reference_sources = {(row["example"], row["skill"]): row["reason"]
                         for row in unit.get("reference_only", [])}
    for row in slots:
        number, skill = row["example"], row["skill"]
        if labels[number][2] != skill:
            raise ValueError("Worksheet Skill ownership changed")
        if row.get("reference_only"):
            if (reference_sources.get((number, skill)) != row["reference_only"]
                    or "type" in row or "mastery_type" in row):
                raise ValueError("Unreviewed reference-only worksheet slot")
            continue
        kind = row["type"]
        declared = general_high_stage_routes(skill).get(row.get("mastery_type", kind))
        if not declared or declared[0] != "assessment" or f"src_{number}" not in declared[1]:
            raise ValueError("Worksheet assessment component is not routable")
    return tuple(slots)


def general_high_preview_enabled(skill_id: str) -> bool:
    from core.guest_demo import is_guest_demo

    return bool(
        str(skill_id).startswith("gh_") and has_app_context() and not is_guest_demo()
        and skill_id in _catalog() and not _catalog()[skill_id].get("reference_only_skill")
    )


@lru_cache(maxsize=16)
def _validated_routes(skill_id: str):
    from core.gencode.skill_fixed_domain_authority import resolve_domain_authority
    from core.gencode.services.generator_problem_type_inventory import normalize_problem_type_id
    from core.practice_type_rotation import get_practice_type_pool

    entry = _catalog()[skill_id]
    root = Path(__file__).resolve().parent.parent
    providers = json.loads((root / "configs/gencode_promoted_capabilities.json").read_text(encoding="utf8"))["domains"]
    bindings = providers[entry["domain"]]["skill_bindings"]
    if skill_id not in bindings or any(
        not bound.startswith("gh_") or info.get("default_curriculum_profile") != "general_high"
        for bound, info in bindings.items()
    ):
        raise ValueError(f"General-high Domain is shared across curricula: {entry['domain']}")
    pool = get_practice_type_pool(skill_id)
    worksheet = next(unit["worksheet"] for unit in _profiles() if skill_id in unit["skills"])
    # Learning groups and assessment slots have independent mastery identifiers,
    # even when they share a mathematical Domain operation.
    assessment = {}
    worksheet_ids = {row["example"] for row in worksheet}
    for row in worksheet:
        if row["skill"] == skill_id and not row.get("reference_only"):
            mastery = row.get("mastery_type", row["type"])
            if mastery in assessment:
                raise ValueError("Each worksheet position requires its own mastery type")
            assessment[mastery] = {"operation": row["type"], "examples": [row["example"]]}
    stages = {}
    operations = {}
    used = set()
    for stage in STAGE_KEYS:
        planning = assessment if stage == "assessment" else entry[stage]
        for kind, group in planning.items():
            examples, operation = group["examples"], group["operation"]
            if stage != "assessment" and worksheet_ids.intersection(examples):
                raise ValueError("Worksheet source leaked into a learning stage")
            if (kind in stages or not examples or len(set(examples)) != len(examples)
                    or normalize_problem_type_id(kind) != kind):
                raise ValueError(f"Duplicate or empty staged type: {skill_id}:{kind}")
            resolved = resolve_domain_authority(skill_id, selected_operation=operation)
            if (
                resolved.binding_status != "confirmed"
                or resolved.curriculum_profile != "general_high"
                or resolved.fixed_domain_key != entry["domain"]
                or resolved.selected_operation != operation
            ):
                raise ValueError(f"Unverified general-high Domain: {skill_id}:{kind}")
            allowed = {item["component_id"] for item in pool.get(operation, [])}
            projection = group.get("projection")
            projection_rules = {
                "half_plane_foundation": ("gh_LinearInequalityInTwoVariables", "graph_inequality_system", "basic",
                                          {12425, 12426, 12428, 12429}, "_foundation"),
                "reflected_path": ("gh_ParallelAndPerpendicularLines", "solve_line_constructions", "advanced",
                                   {12418}, "_reflection_path"),
                "guided_quotient_reconstruction": ("gh_RemainderTheorem", "solve_polynomial_from_remainder_congruences",
                                                   "advanced", {12539}, "_reconstruction"),
            }
            suffix = ""
            if projection is not None:
                rule = projection_rules.get(projection)
                if rule is None or rule[:3] != (skill_id, operation, stage) or not set(examples) <= rule[3]:
                    raise ValueError(f"Unverified stage projection: {skill_id}:{kind}")
                suffix = rule[4]
            routes = tuple(f"src_{value}{suffix}" for value in examples)
            if not set(routes) <= allowed or used.intersection(routes):
                raise ValueError(f"Unverified stage route: {skill_id}:{kind}")
            used.update(routes)
            stages[kind] = (stage, routes)
            operations[kind] = operation
    return stages, operations


def general_high_stage_routes(skill_id: str):
    if not general_high_preview_enabled(skill_id):
        return {}
    return dict(_validated_routes(skill_id)[0])


def general_high_stage_generator_type(skill_id: str, mastery_type: str) -> str:
    if not general_high_preview_enabled(skill_id):
        return mastery_type
    return _validated_routes(skill_id)[1].get(mastery_type, mastery_type)

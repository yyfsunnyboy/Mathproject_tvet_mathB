"""Opt-in staged practice for isolated general-high rehearsals, never production.

One declared pool serves both routing and denominators. This module
owns no mathematical operation and never uses a vocational domain.
"""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

from flask import current_app, has_app_context

STAGE_KEYS = ("basic", "advanced", "assessment")
PREVIEW_CONFIG = "GENERAL_HIGH_STAGED_PREVIEW"

def general_high_rehearsal_access() -> bool:
    """Testing instances may opt in; a live site defaults closed, with one explicit student allowlist."""
    if not has_app_context():
        return False
    if current_app.testing and current_app.config.get(PREVIEW_CONFIG) is True:
        return True
    from flask import has_request_context
    from flask_login import current_user

    allowed = str(current_app.config.get("GENERAL_HIGH_REHEARSAL_STUDENT") or "").strip()
    return bool(
        allowed and has_request_context() and current_user.is_authenticated
        and current_user.role == "student" and str(current_user.username) == allowed
    )



@lru_cache(maxsize=1)
def _profiles():
    p = Path(__file__).resolve().parent.parent / "configs/general_high_stage_preview.json"
    data = json.loads(p.read_text(encoding="utf8"))
    if data["schema"] != 1:
        raise ValueError("Unsupported general-high preview schema")
    seen = set()
    for unit in data["units"]:
        if unit["curriculum"] != "general" or unit["status"] != "isolated_preview":
            raise ValueError("Invalid general-high rehearsal profile")
        for skill, entry in unit["skills"].items():
            if not skill.startswith("gh_") or skill in seen:
                raise ValueError(f"Duplicate or non-general-high Skill: {skill}")
            seen.add(skill)
        worksheet = unit["worksheet"]
        if len({row["example"] for row in worksheet}) != len(worksheet):
            raise ValueError("Duplicate worksheet position")
        if any(row["skill"] not in unit["skills"] for row in worksheet):
            raise ValueError("Worksheet points outside its unit")
    return tuple(data["units"])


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
        match = re.match(r"^\s*\d+\s*習題\s*(觀念澄清|基礎題|進階題)\s*(\d+)", row.source_description or "")
        if match:
            kind, number = match.groups()
            labels[row.id] = (("觀念澄清", "基礎題", "進階題").index(kind), int(number), row.skill_id)
    slots = unit["worksheet"]
    if [row["example"] for row in slots] != sorted(labels, key=labels.get):
        raise ValueError("Workbook order differs from verified textbook scope")
    for row in slots:
        number, skill, kind = row["example"], row["skill"], row["type"]
        if labels[number][2] != skill:
            raise ValueError("Worksheet Skill ownership changed")
        declared = general_high_stage_routes(skill).get(row.get("mastery_type", kind))
        if not declared or declared[0] != "assessment" or f"src_{number}" not in declared[1]:
            raise ValueError("Worksheet assessment component is not routable")
    return tuple(slots)


def general_high_preview_enabled(skill_id: str) -> bool:
    return bool(
        str(skill_id).startswith("gh_") and has_app_context()
        and general_high_rehearsal_access()
        and skill_id in _catalog()
    )


@lru_cache(maxsize=16)
def _validated_routes(skill_id: str):
    from core.gencode.skill_fixed_domain_authority import resolve_domain_authority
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
    assessment = {}
    generator_kind = {}
    worksheet_ids = {row["example"] for row in worksheet}
    for row in worksheet:
        if row["skill"] == skill_id:
            mastery = row.get("mastery_type", row["type"])
            if generator_kind.setdefault(mastery, row["type"]) != row["type"]:
                raise ValueError("One workbook mastery type maps to different generators")
            assessment.setdefault(mastery, []).append(row["example"])
    stages = {}
    used = set()
    for stage in STAGE_KEYS:
        planning = assessment if stage == "assessment" else entry[stage]
        for kind, examples in planning.items():
            if stage != "assessment":
                if kind in assessment:
                    # One mathematical task counts once. Its reviewed workbook type
                    # belongs to assessment; the preceding examples remain source practice.
                    continue
                if worksheet_ids.intersection(examples):
                    raise ValueError("Worksheet source leaked into a learning stage")
            if kind in stages or not examples or len(set(examples)) != len(examples):
                raise ValueError(f"Duplicate or empty staged type: {skill_id}:{kind}")
            operation = generator_kind.get(kind, kind) if stage == "assessment" else kind
            resolved = resolve_domain_authority(skill_id, selected_operation=operation)
            if (
                resolved.binding_status != "confirmed"
                or resolved.curriculum_profile != "general_high"
                or resolved.fixed_domain_key != entry["domain"]
                or resolved.selected_operation != operation
            ):
                raise ValueError(f"Unverified general-high Domain: {skill_id}:{kind}")
            allowed = {item["component_id"] for item in pool.get(operation, [])}
            routes = tuple(f"src_{value}" for value in examples)
            if not set(routes) <= allowed or used.intersection(routes):
                raise ValueError(f"Unverified stage route: {skill_id}:{kind}")
            used.update(routes)
            stages[kind] = (stage, routes)
    return stages


def general_high_stage_routes(skill_id: str):
    if not general_high_preview_enabled(skill_id):
        return {}
    return dict(_validated_routes(skill_id))

def general_high_stage_generator_type(skill_id: str, mastery_type: str) -> str:
    for unit in _profiles():
        for row in unit["worksheet"]:
            if row["skill"] == skill_id and row.get("mastery_type", row["type"]) == mastery_type:
                return row["type"]
    return mastery_type

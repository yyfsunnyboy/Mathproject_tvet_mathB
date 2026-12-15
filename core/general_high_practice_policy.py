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


@lru_cache(maxsize=1)
def _catalog():
    p = Path(__file__).resolve().parent.parent / "configs/general_high_stage_preview.json"
    data = json.loads(p.read_text(encoding="utf8"))
    if data["schema"] != 1:
        raise ValueError("Unsupported general-high preview schema")
    catalog = {}
    for unit in data["units"]:
        if unit["curriculum"] != "general" or unit["status"] != "isolated_preview":
            raise ValueError("Invalid general-high rehearsal profile")
        for skill, entry in unit["skills"].items():
            if not skill.startswith("gh_") or skill in catalog:
                raise ValueError(f"Duplicate or non-general-high Skill: {skill}")
            catalog[skill] = entry
    return catalog


def general_high_preview_enabled(skill_id: str) -> bool:
    return bool(
        str(skill_id).startswith("gh_") and has_app_context()
        and current_app.testing and current_app.config.get(PREVIEW_CONFIG) is True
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
    stages = {}
    used = set()
    for stage in STAGE_KEYS:
        for kind, examples in entry[stage].items():
            if kind in stages or not examples or len(set(examples)) != len(examples):
                raise ValueError(f"Duplicate or empty staged type: {skill_id}:{kind}")
            resolved = resolve_domain_authority(skill_id, selected_operation=kind)
            if (
                resolved.binding_status != "confirmed"
                or resolved.curriculum_profile != "general_high"
                or resolved.fixed_domain_key != entry["domain"]
                or resolved.selected_operation != kind
            ):
                raise ValueError(f"Unverified general-high Domain: {skill_id}:{kind}")
            allowed = {item["component_id"] for item in pool.get(kind, [])}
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

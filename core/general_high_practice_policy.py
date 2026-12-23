"""Staged practice for explicitly released general-high units.

One declared pool serves both routing and denominators. This module
owns no mathematical operation and never uses a vocational domain.
"""
from __future__ import annotations

import json
import os
import logging
import re
from functools import lru_cache
from pathlib import Path

from flask import has_app_context

STAGE_KEYS = ("basic", "advanced", "assessment")
logger = logging.getLogger(__name__)


def math2_isolated_preview() -> bool:
    return os.environ.get("MATHPROJECT_MATH2_ISOLATED_PREVIEW") == "1"


def math2_review_enabled() -> bool:
    return math2_isolated_preview() or os.environ.get("MATHPROJECT_MATH2_PUBLIC_PREVIEW") == "1"


def math2_late_catalog_enabled() -> bool:
    return math2_isolated_preview() or (
        math2_review_enabled() and os.environ.get("MATHPROJECT_MATH2_LATE_CATALOG") == "1"
    )


@lru_cache(maxsize=1)
def _profiles():
    p = Path(__file__).resolve().parent.parent / "configs/general_high_stage_preview.json"
    data = json.loads(p.read_text(encoding="utf8"))
    if data["schema"] != 1:
        raise ValueError("Unsupported general-high preview schema")
    units = list(data["units"])
    # Existing, verified source slots only on production; synthetic late IDs are isolated.
    if math2_review_enabled():
        trial = json.loads(p.with_name("general_high_math2_unit1_isolated_preview.json").read_text(encoding="utf8"))
        if trial.get("schema") != 1 or any(u.get("volume") != "數學2" for u in trial.get("units", [])):
            raise ValueError("Invalid Math 2 isolated preview")
        units.extend(trial["units"])
        names = ["general_high_math2_middle_isolated_preview.json"]
        if math2_late_catalog_enabled():
            names.append("general_high_math2_late_isolated_preview.json")
        for name in names:
            path = p.with_name(name)
            if not path.is_file():
                continue
            extra = json.loads(path.read_text(encoding="utf8"))
            if extra.get("schema") != 1 or any(
                u.get("volume") != "數學2" or u.get("chapter_only") is not True
                for u in extra["units"]
            ):
                raise ValueError("Invalid Math 2 chapter-only preview")
            units.extend(extra["units"])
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


def _math2_late_stage_enabled():
    return math2_late_catalog_enabled() and os.environ.get("MATHPROJECT_MATH2_LATE_STAGED") == "1"


@lru_cache(maxsize=1)
def _late_stage_profiles():
    path = Path(__file__).resolve().parent.parent / "configs/general_high_math2_late_staged.json"
    data = json.loads(path.read_text(encoding="utf8"))
    if data.get("schema") != 1:
        raise ValueError("Unsupported late Math2 staged profile")
    skills = {}
    source_ids = set()
    late_chapters = {u["unit"] for u in _profiles() if u.get("chapter_only")
                     and u["unit"].split()[0] in {"單元10", "單元11", "單元12"}}
    for unit in data["units"]:
        if unit["volume"] != "數學2" or unit["curriculum"] != "general" or unit["unit"] not in late_chapters:
            raise ValueError("Unexpected late Math2 staged scope")
        for skill, entry in unit["skills"].items():
            if not skill.startswith("gh_") or skill in skills:
                raise ValueError("Duplicate late Math2 staged skill")
            worksheet = [r for r in unit["worksheet"] if r["skill"] == skill]
            rows = entry["sources"]
            roles = {int(key): val["role"] for key, val in rows.items()}
            claimed = [(i, "lesson") for stage in ("basic","advanced")
                       for group in entry[stage].values() for i in group["examples"]]
            claimed += [(r["example"], "worksheet") for r in worksheet]
            if (not claimed or len(claimed) != len(roles) or len({i for i,_ in claimed}) != len(claimed)
                    or dict(claimed) != roles or source_ids.intersection(roles)
                    or any(not _is_late_source_id(i) for i in roles)
                    or any(not r.get("mastery_type") or r.get("reference_only") for r in worksheet)):
                raise ValueError("Unbound or duplicate late Math2 staged source")
            for spec in rows.values():
                label = spec.get("source_label", "")
                if (not re.fullmatch(r"[0-9a-f]{64}", spec.get("source_sha256", ""))
                        or (spec["role"] == "worksheet") != ("習題" in label)
                        or not label.strip()):
                    raise ValueError("Invalid staged source provenance")
            source_ids.update(roles)
            skills[skill] = (unit, entry, tuple(worksheet))
        if any(row["skill"] not in unit["skills"] for row in unit["worksheet"]):
            raise ValueError("Late Math2 worksheet outside declared unit")
    return skills


def _available_late_stage_profiles():
    try:
        return _late_stage_profiles()
    except (OSError, ValueError, KeyError, TypeError):
        logger.exception("Late Math2 staged profile rejected")
        return {}


def _is_late_source_id(value):
    # The completed Math2 reimport ends at 2101342; Math3A starts immediately after it.
    return 2101215 <= value <= 2101342


def is_late_math2_candidate_component(skill_id, component_id):
    match = re.fullmatch(r"src_([0-9]+)(?:_\w+)?", str(component_id or ""))
    return skill_id.startswith("gh_") and bool(match and _is_late_source_id(int(match[1])))


def _checked_late_stage_sources(skill_id):
    from core.fixed_textbook_practice import stem_sha256
    from core.guest_demo import is_guest_demo
    from models import TextbookExample

    if not _math2_late_stage_enabled() or not has_app_context() or is_guest_demo():
        return None
    profile = _available_late_stage_profiles().get(skill_id)
    if not profile:
        return None
    unit, entry, _ = profile
    specs = entry["sources"]
    rows = TextbookExample.query.filter(TextbookExample.id.in_([int(i) for i in specs])).all()
    if len(rows) != len(specs):
        return None
    for row in rows:
        spec = specs[str(row.id)]
        if (row.source_curriculum != "general" or row.source_volume != "數學2"
                or row.source_chapter != unit["unit"] or row.skill_id != skill_id
                or row.source_description != spec["source_label"]
                or stem_sha256(row.problem_text) != spec["source_sha256"]):
            return None
    return profile


def _check_general_high_domain_binding(skill_id, domain):
    root = Path(__file__).resolve().parent.parent
    providers = json.loads((root / "configs/gencode_promoted_capabilities.json").read_text(encoding="utf8"))["domains"]
    bindings = providers[domain]["skill_bindings"]
    if skill_id not in bindings or any(
        not bound.startswith("gh_") or info.get("default_curriculum_profile") != "general_high"
        for bound, info in bindings.items()
    ):
        raise ValueError(f"General-high Domain is shared across curricula: {domain}")


def late_math2_facade_operation(skill_id, component_id, generator_specs):
    """Authorize a source-pinned facade during both staging smoke and runtime.

    Its specs are supplied by the trusted V3 Python facade, never by an HTTP
    request. Do not import the live facade here: the staging facade precedes
    publication. HTTP catalog validation still checks the installed inventory.
    """
    from core.gencode.skill_fixed_domain_authority import resolve_domain_authority

    if not is_late_math2_candidate_component(skill_id, component_id):
        return None
    profile = _checked_late_stage_sources(skill_id)
    if profile is None:
        return None
    _, entry, worksheet = profile
    matched = [row for row in generator_specs if row.get("component_id") == component_id]
    if len(matched) != 1:
        return None
    spec = matched[0]
    source_id = spec.get("textbook_example_id")
    if (type(source_id) is not int or component_id != f"src_{source_id}"
            or str(source_id) not in entry["sources"]):
        return None
    operation = spec.get("problem_type_id")
    declared = [group["operation"] for stage in ("basic", "advanced") for group in entry[stage].values()
                if source_id in group["examples"]]
    declared += [row["type"] for row in worksheet if source_id == row["example"]]
    if not operation or declared != [operation]:
        return None
    try:
        _check_general_high_domain_binding(skill_id, entry["domain"])
        resolved = resolve_domain_authority(skill_id, selected_operation=operation)
    except (OSError, ValueError, KeyError, TypeError, LookupError):
        logger.exception("Late Math2 facade authority rejected: %s", component_id)
        return None
    if (resolved.binding_status != "confirmed" or resolved.curriculum_profile != "general_high"
            or resolved.fixed_domain_key != entry["domain"] or resolved.selected_operation != operation):
        return None
    return operation


def late_math2_candidate_allowed(skill_id, component_id, *, operation=None):
    profile = _checked_late_stage_sources(skill_id)
    if profile is None:
        return False
    try:
        stages, operations = _validated_routes(skill_id)
    except (ValueError, KeyError, TypeError, LookupError):
        logger.exception("Late Math2 staged component rejected: %s", skill_id)
        return False
    return any(component_id in routes and (operation is None or operations[kind] == operation)
               for kind, (_, routes) in stages.items())


MATH2_MIDDLE_STAGE_SKILL = "gh_MathematicalExpectation"
_MATH2_MIDDLE_SCOPES = {
    MATH2_MIDDLE_STAGE_SKILL: ("general_high_math2_middle_staged.json", "單元7 數學期望值",
                               set(range(12891,12901)),set(range(12901,12912))),
    "gh_MedianAndPercentiles": ("general_high_math2_middle_u8_staged.json", "單元8 一維數據分析",
                                set(range(12918,12924)), {12934,12935,12946}),
    "gh_VarianceAndStandardDeviation": ("general_high_math2_middle_u8_staged.json", "單元8 一維數據分析",
                                        set(range(12924,12931)), {12932,12938,12940}),
    "gh_Mean": ("general_high_math2_middle_u8_staged.json", "單元8 一維數據分析",
                set(range(12912,12918)), {12931,12936,12937}),
    "gh_DataScalingAndShifting": ("general_high_math2_middle_u8_staged.json", "單元8 一維數據分析",
                                   set(range(12942,12946)), {12933,12939,12941}),
}


def _math2_middle_stage_enabled():
    return math2_review_enabled() and os.environ.get("MATHPROJECT_MATH2_MIDDLE_STAGED") == "1"


@lru_cache(maxsize=4)
def _math2_middle_unit(skill_id=MATH2_MIDDLE_STAGE_SKILL):
    name, chapter, required_lessons, required_exams = _MATH2_MIDDLE_SCOPES[skill_id]
    path = Path(__file__).resolve().parent.parent / "configs" / name
    unit = json.loads(path.read_text(encoding="utf8"))
    permitted_skills = {sid for sid, spec in _MATH2_MIDDLE_SCOPES.items() if spec[0] == name}
    if (unit["schema"], unit["curriculum"], unit["volume"], unit["unit"], set(unit["skills"])) != (
        1, "general", "數學2", chapter, permitted_skills,
    ) or any(row["skill"] not in permitted_skills for row in unit["worksheet"]):
        raise ValueError("Invalid Math2 middle staged scope")
    entry = unit["skills"][skill_id]
    sources = entry["middle_sources"]
    lessons = {i for stage in ("basic", "advanced") for g in entry[stage].values() for i in g["examples"]}
    slots = [r for r in unit["worksheet"] if r["skill"] == skill_id]
    exams = {r["example"] for r in slots}
    legacy = next(u for u in _profiles() if u["volume"] == unit["volume"] and u["unit"] == unit["unit"])
    if (lessons != required_lessons or exams != required_exams
            or set(sources) != {str(i) for i in lessons | exams}
            or len(slots) != len(exams)
            or [(r["example"],r["skill"],r["type"]) for r in slots]
            != [(r["example"],r["skill"],r["type"]) for r in legacy["worksheet"] if r["skill"] == skill_id]
            or any(not r.get("mastery_type") or r.get("reference_only") for r in slots)):
        raise ValueError("Math2 middle staged sources diverged from the audited profile")
    return unit


def _math2_middle_entry():
    if not _math2_middle_stage_enabled():
        return {}
    entries = {}
    for sid in _MATH2_MIDDLE_SCOPES:
        try:
            entries[sid] = _math2_middle_unit(sid)["skills"][sid]
        except (ValueError, OSError, LookupError, TypeError):
            logger.exception("Math2 middle staged profile rejected: %s", sid)
    return entries


def _math2_middle_sources_valid(skill_id, entry):
    from core.fixed_textbook_practice import stem_sha256
    from models import TextbookExample

    specs = entry["middle_sources"]
    unit = _math2_middle_unit(skill_id)
    rows = TextbookExample.query.filter(TextbookExample.id.in_([int(key) for key in specs])).all()
    return len(rows) == len(specs) and all(
        row.skill_id == skill_id and row.source_curriculum == unit["curriculum"]
        and row.source_volume == unit["volume"] and row.source_chapter == unit["unit"]
        and row.source_description == specs[str(row.id)]["source_label"]
        and stem_sha256(row.problem_text) == specs[str(row.id)]["source_sha256"]
        for row in rows
    )


def _math2_middle_plugins():
    from core import (
        general_high_math2_u2_staged,
        general_high_math2_u3_staged,
        general_high_math2_u4_staged,
        general_high_math2_u5_staged,
        general_high_math2_u6_staged,
        general_high_math2_u9_staged,
    )

    return {
        "u2": general_high_math2_u2_staged,
        "u3": general_high_math2_u3_staged,
        "u4": general_high_math2_u4_staged,
        "u5": general_high_math2_u5_staged,
        "u6": general_high_math2_u6_staged,
        "u9": general_high_math2_u9_staged,
    }


def _math2_middle_plugin(entry):
    return _math2_middle_plugins().get(entry.get("profile_plugin"))


@lru_cache(maxsize=1)
def _catalog():
    entries = {key: value for unit in _profiles() for key, value in unit["skills"].items() if not unit.get("chapter_only")}
    if _math2_late_stage_enabled():
        for skill_id, (_, entry, _) in _available_late_stage_profiles().items():
            if skill_id in entries:
                logger.error("Late Math2 staged skill overlaps an existing staged scope: %s", skill_id)
                continue
            entries[skill_id] = entry
    entries.update(_math2_middle_entry())
    if _math2_middle_stage_enabled():
        for name, module in _math2_middle_plugins().items():
            try:
                scope = module.entries()
                if set(scope) & set(entries):
                    raise ValueError("Duplicate Math2 staged Skill")
                entries.update(scope)
            except (ValueError, OSError, LookupError, TypeError):
                logger.exception("Math2 middle staged profile rejected: %s", name)
    return entries


def general_high_chapter_preview(volume: str, chapter: str):
    from core.math3a_u02_candidate_runtime import catalog as math3a_u02_catalog

    from core.math3a_u03_candidate_runtime import catalog as math3a_u03_catalog

    from core.math3a_u04_candidate_runtime import catalog as math3a_u04_catalog

    from core.math3a_u10_candidate_runtime import catalog as math3a_u10_catalog

    candidate = math3a_u10_catalog() if (volume, chapter) == ("數學3A", "單元10 二元一次聯立方程式") else None
    if candidate:
        return candidate

    from core.math4a_u01_candidate_runtime import catalog as math4a_u01_catalog

    candidate = math4a_u01_catalog() if (volume, chapter) == ("數學4A", "單元1 空間概念") else None
    if candidate:
        return candidate

    from core.math4a_u02_candidate_runtime import catalog as math4a_u02_catalog

    candidate = math4a_u02_catalog() if (volume, chapter) == ("數學4A", "單元2 空間向量的坐標表示法") else None
    if candidate:
        return candidate

    from core.math4a_u03_candidate_runtime import catalog as math4a_u03_catalog

    candidate = math4a_u03_catalog() if (volume, chapter) == ("數學4A", "單元3 空間向量的運算") else None
    if candidate:
        return candidate

    from core.math4a_u04_candidate_runtime import catalog as math4a_u04_catalog

    candidate = math4a_u04_catalog() if (volume, chapter) == ("數學4A", "單元4 三階行列式") else None
    if candidate:
        return candidate

    from core.math4a_u05_candidate_runtime import catalog as math4a_u05_catalog

    candidate = math4a_u05_catalog() if (volume, chapter) == ("數學4A", "單元5 空間中的平面") else None
    if candidate:
        return candidate

    from core.math4a_u06_candidate_runtime import catalog as math4a_u06_catalog

    candidate = math4a_u06_catalog() if (volume, chapter) == ("數學4A", "單元6 空間中的直線") else None
    if candidate:
        return candidate

    from core.math4a_u07_candidate_runtime import catalog as math4a_u07_catalog

    candidate = math4a_u07_catalog() if (volume, chapter) == ("數學4A", "單元7 條件機率與貝氏定理") else None
    if candidate:
        return candidate

    from core.math4a_u08_candidate_runtime import catalog as math4a_u08_catalog

    candidate = math4a_u08_catalog() if (volume, chapter) == ("數學4A", "單元8 三元一次聯立方程式") else None
    if candidate:
        return candidate

    from core.math4a_u09_candidate_runtime import catalog as math4a_u09_catalog
    from core.math4a_u10_candidate_runtime import catalog as math4a_u10_catalog

    candidate = math4a_u09_catalog() if (volume, chapter) == ("數學4A", "單元9 矩陣的運算") else None
    if candidate:
        return candidate

    candidate = math4a_u10_catalog() if (volume, chapter) == ("數學4A", "單元10 矩陣的應用") else None
    if candidate:
        return candidate

    from core.elective_a1_u01_candidate_runtime import catalog as elective_a1_u01_catalog

    candidate = elective_a1_u01_catalog() if (volume, chapter) == ("選修數學甲(上)", "單元1 數列的極限與無窮等比級數") else None
    if candidate:
        return candidate

    from core.elective_a1_u02_candidate_runtime import catalog as elective_a1_u02_catalog

    candidate = elective_a1_u02_catalog() if (volume, chapter) == ("選修數學甲(上)", "單元2 函數與函數的極限") else None
    if candidate:
        return candidate

    from core.elective_a1_u03_candidate_runtime import catalog as elective_a1_u03_catalog

    candidate = elective_a1_u03_catalog() if (volume, chapter) == ("選修數學甲(上)", "單元3 微分") else None
    if candidate:
        return candidate

    from core.elective_a1_u04_candidate_runtime import catalog as elective_a1_u04_catalog

    candidate = elective_a1_u04_catalog() if (volume, chapter) == ("選修數學甲(上)", "單元4 函數性質的判定") else None
    if candidate:
        return candidate

    from core.elective_a1_u05_candidate_runtime import catalog as elective_a1_u05_catalog

    candidate = elective_a1_u05_catalog() if (volume, chapter) == ("選修數學甲(上)", "單元5 積分") else None
    if candidate:
        return candidate

    from core.elective_a1_u06_candidate_runtime import catalog as elective_a1_u06_catalog

    candidate = elective_a1_u06_catalog() if (volume, chapter) == ("選修數學甲(上)", "單元6 積分的應用") else None
    if candidate:
        return candidate

    from core.elective_a2_u01_candidate_runtime import catalog as elective_a2_u01_catalog

    candidate = elective_a2_u01_catalog() if (volume, chapter) == ("選修數學甲(下)", "單元1 離散型隨機變數") else None
    if candidate:
        return candidate

    from core.elective_a2_u02_candidate_runtime import catalog as elective_a2_u02_catalog

    candidate = elective_a2_u02_catalog() if (volume, chapter) == ("選修數學甲(下)", "單元2 二項分布與幾何分布") else None
    if candidate:
        return candidate

    from core.elective_a2_u03_candidate_runtime import catalog as elective_a2_u03_catalog

    candidate = elective_a2_u03_catalog() if (volume, chapter) == ("選修數學甲(下)", "單元3 複數與多項式方程式") else None
    if candidate:
        return candidate

    from core.elective_a2_u04_candidate_runtime import catalog as elective_a2_u04_catalog

    candidate = elective_a2_u04_catalog() if (volume, chapter) == ("選修數學甲(下)", "單元4 複數的幾何意涵") else None
    if candidate:
        return candidate

    from core.elective_a2_u05_candidate_runtime import catalog as elective_a2_u05_catalog

    candidate = elective_a2_u05_catalog() if (volume, chapter) == ("選修數學甲(下)", "單元5 拋物線") else None
    if candidate:
        return candidate

    from core.elective_a2_u06_candidate_runtime import catalog as elective_a2_u06_catalog

    candidate = elective_a2_u06_catalog() if (volume, chapter) == ("選修數學甲(下)", "單元6 橢圓") else None
    if candidate:
        return candidate

    from core.elective_a2_u07_candidate_runtime import catalog as elective_a2_u07_catalog

    candidate = elective_a2_u07_catalog() if (volume, chapter) == ("選修數學甲(下)", "單元7 雙曲線") else None
    if candidate:
        return candidate

    from core.math3a_u09_candidate_runtime import catalog as math3a_u09_catalog

    candidate = math3a_u09_catalog() if (volume, chapter) == ("數學3A", "單元9 平面向量的運算") else None
    if candidate:
        return candidate

    from core.math3a_u08_candidate_runtime import catalog as math3a_u08_catalog

    candidate = math3a_u08_catalog() if (volume, chapter) == ("數學3A", "單元8 平面向量") else None
    if candidate:
        return candidate

    from core.math3a_u07_candidate_runtime import catalog as math3a_u07_catalog

    candidate = math3a_u07_catalog() if (volume, chapter) == ("數學3A", "單元7 對數函數") else None
    if candidate:
        return candidate

    from core.math3a_u06_candidate_runtime import catalog as math3a_u06_catalog

    candidate = math3a_u06_catalog() if (volume, chapter) == ("數學3A", "單元6 對數與對數律") else None
    if candidate and (volume, chapter) == (candidate["volume"], candidate["unit"]):
        return candidate
    from core.math3a_u05_candidate_runtime import catalog as math3a_u05_catalog

    candidate = math3a_u05_catalog()
    if candidate and (volume, chapter) == (candidate["volume"], candidate["unit"]):
        return candidate
    candidate = math3a_u04_catalog()
    if candidate and (volume, chapter) == (candidate["volume"], candidate["unit"]):
        return candidate
    candidate = math3a_u03_catalog()
    if candidate and (volume, chapter) == (candidate["volume"], candidate["unit"]):
        return candidate
    candidate = math3a_u02_catalog()
    if candidate and (volume, chapter) == (candidate["volume"], candidate["unit"]):
        return candidate
    for unit in _profiles():
        if unit["volume"] == volume and unit["unit"] == chapter and (unit.get("chapter_only") or any(
            general_high_preview_enabled(sid) for sid in unit["skills"]
        )):
            return unit
    return None


def checked_general_high_worksheet(unit):
    """Check coverage, provenance and active routes before exposing any worksheet."""
    import re
    from models import TextbookExample

    rows = TextbookExample.query.filter_by(
        source_curriculum=unit["curriculum"], source_volume=unit["volume"], source_chapter=unit["unit"]
    ).all()
    if unit.get("isolated_math3a_u10_candidate"):
        from core.math3a_u10_candidate_runtime import catalog
        if catalog() is not unit:
            raise ValueError("Unverified isolated Math3A U10 workbook")
        return tuple(unit["worksheet"])
    if unit.get("isolated_math4a_u01_candidate"):
        from core.math4a_u01_candidate_runtime import catalog
        if catalog() is not unit:
            raise ValueError("Unverified isolated Math4A U01 workbook")
        return tuple(unit["worksheet"])
    if unit.get("isolated_math4a_u02_candidate"):
        from core.math4a_u02_candidate_runtime import catalog
        if catalog() is not unit:
            raise ValueError("Unverified isolated Math4A U02 workbook")
        return tuple(unit["worksheet"])
    if unit.get("isolated_math4a_u03_candidate"):
        from core.math4a_u03_candidate_runtime import catalog
        if catalog() is not unit:
            raise ValueError("Unverified isolated Math4A U03 workbook")
        return tuple(unit["worksheet"])
    if unit.get("isolated_math4a_u04_candidate"):
        from core.math4a_u04_candidate_runtime import catalog
        if catalog() is not unit:
            raise ValueError("Unverified isolated Math4A U04 workbook")
        return tuple(unit["worksheet"])
    if unit.get("isolated_math4a_u05_candidate"):
        from core.math4a_u05_candidate_runtime import catalog
        if catalog() is not unit:
            raise ValueError("Unverified isolated Math4A U05 workbook")
        return tuple(unit["worksheet"])
    if unit.get("isolated_math4a_u06_candidate"):
        from core.math4a_u06_candidate_runtime import catalog
        if catalog() is not unit:
            raise ValueError("Unverified isolated Math4A U06 workbook")
        return tuple(unit["worksheet"])
    if unit.get("isolated_math4a_u07_candidate"):
        from core.math4a_u07_candidate_runtime import catalog
        if catalog() is not unit:
            raise ValueError("Unverified isolated Math4A U07 workbook")
        return tuple(unit["worksheet"])
    if unit.get("isolated_math4a_u08_candidate"):
        from core.math4a_u08_candidate_runtime import catalog
        if catalog() is not unit:
            raise ValueError("Unverified isolated Math4A U08 workbook")
        return tuple(unit["worksheet"])
    if unit.get("isolated_math4a_u09_candidate"):
        from core.math4a_u09_candidate_runtime import catalog
        if catalog() is not unit:
            raise ValueError("Unverified isolated Math4A U09 workbook")
        return tuple(unit["worksheet"])
    if unit.get("isolated_math4a_u10_candidate"):
        from core.math4a_u10_candidate_runtime import catalog
        if catalog() is not unit:
            raise ValueError("Unverified isolated Math4A U10 workbook")
        return tuple(unit["worksheet"])
    if unit.get("isolated_elective_a1_u01_candidate"):
        from core.elective_a1_u01_candidate_runtime import catalog
        if catalog() is not unit:
            raise ValueError("Unverified isolated elective A upper unit 1 workbook")
        return tuple(unit["worksheet"])

    if unit.get("isolated_elective_a1_u02_candidate"):
        from core.elective_a1_u02_candidate_runtime import catalog
        if catalog() is not unit:
            raise ValueError("Unverified isolated elective A upper unit 2 workbook")
        return tuple(unit["worksheet"])
    if unit.get("isolated_elective_a1_u03_candidate"):
        from core.elective_a1_u03_candidate_runtime import catalog
        if catalog() is not unit:
            raise ValueError("Unverified isolated elective A upper unit 3 workbook")
        return tuple(unit["worksheet"])
    if unit.get("isolated_elective_a1_u04_candidate"):
        from core.elective_a1_u04_candidate_runtime import catalog
        if catalog() is not unit:
            raise ValueError("Unverified isolated elective A upper unit 4 workbook")
        return tuple(unit["worksheet"])
    if unit.get("isolated_elective_a1_u05_candidate"):
        from core.elective_a1_u05_candidate_runtime import catalog
        if catalog() is not unit:
            raise ValueError("Unverified isolated elective A upper unit 5 workbook")
        return tuple(unit["worksheet"])
    if unit.get("isolated_elective_a1_u06_candidate"):
        from core.elective_a1_u06_candidate_runtime import catalog
        if catalog() is not unit:
            raise ValueError("Unverified isolated elective A upper unit 6 workbook")
        return tuple(unit["worksheet"])
    if unit.get("isolated_elective_a2_u01_candidate"):
        from core.elective_a2_u01_candidate_runtime import catalog
        if catalog() is not unit:
            raise ValueError("Unverified isolated elective A lower unit 1 workbook")
        return tuple(unit["worksheet"])
    if unit.get("isolated_elective_a2_u02_candidate"):
        from core.elective_a2_u02_candidate_runtime import catalog
        if catalog() is not unit:
            raise ValueError("Unverified isolated elective A lower unit 2 workbook")
        return tuple(unit["worksheet"])
    if unit.get("isolated_elective_a2_u03_candidate"):
        from core.elective_a2_u03_candidate_runtime import catalog
        if catalog() is not unit:
            raise ValueError("Unverified isolated elective A lower unit 2 workbook")
        return tuple(unit["worksheet"])
    if unit.get("isolated_elective_a2_u04_candidate"):
        from core.elective_a2_u04_candidate_runtime import catalog
        if catalog() is not unit:
            raise ValueError("Unverified isolated elective A lower unit 2 workbook")
        return tuple(unit["worksheet"])
    if unit.get("isolated_elective_a2_u05_candidate"):
        from core.elective_a2_u05_candidate_runtime import catalog
        if catalog() is not unit:
            raise ValueError("Unverified isolated elective A lower unit 2 workbook")
        return tuple(unit["worksheet"])
    if unit.get("isolated_elective_a2_u06_candidate"):
        from core.elective_a2_u06_candidate_runtime import catalog
        if catalog() is not unit:
            raise ValueError("Unverified isolated elective A lower unit 2 workbook")
        return tuple(unit["worksheet"])
    if unit.get("isolated_elective_a2_u07_candidate"):
        from core.elective_a2_u07_candidate_runtime import catalog
        if catalog() is not unit:
            raise ValueError("Unverified isolated elective A lower unit 2 workbook")
        return tuple(unit["worksheet"])
    if unit.get("isolated_math3a_u09_candidate"):
        from core.math3a_u09_candidate_runtime import catalog
        if catalog() is not unit:
            raise ValueError("Unverified isolated Math3A U09 workbook")
        return tuple(unit["worksheet"])
    if unit.get("isolated_math3a_u08_candidate"):
        from core.math3a_u08_candidate_runtime import catalog
        if catalog() is not unit:
            raise ValueError("Unverified isolated Math3A U08 workbook")
        return tuple(unit["worksheet"])
    if unit.get("isolated_math3a_u07_candidate"):
        from core.math3a_u07_candidate_runtime import catalog
        if catalog() is not unit:
            raise ValueError("Unverified isolated Math3A U07 workbook")
        return tuple(unit["worksheet"])
    if unit.get("isolated_math3a_u06_candidate"):
        from core.math3a_u06_candidate_runtime import catalog
        if catalog() is not unit:
            raise ValueError("Unverified isolated Math3A U06 workbook")
        return tuple(unit["worksheet"])
    if unit.get("isolated_math3a_u05_candidate"):
        from core.math3a_u05_candidate_runtime import catalog
        if catalog() is not unit:
            raise ValueError("Unverified isolated Math3A U05 workbook")
        return tuple(unit["worksheet"])
    if unit.get("isolated_math3a_u04_candidate"):
        from core.math3a_u04_candidate_runtime import catalog
        if catalog() is not unit:
            raise ValueError("Unverified isolated Math3A U04 workbook")
        return tuple(unit["worksheet"])
    if unit.get("isolated_math3a_u03_candidate"):
        from core.math3a_u03_candidate_runtime import catalog
        if catalog() is not unit:
            raise ValueError("Unverified isolated Math3A U03 workbook")
        return tuple(unit["worksheet"])
    if unit.get("isolated_math3a_u02_candidate"):
        from core.math3a_u02_candidate_runtime import catalog
        if catalog() is not unit:
            raise ValueError("Unverified isolated Math3A U02 workbook")
        return tuple(unit["worksheet"])
    if unit.get("chapter_only"):
        return _checked_math2_preview_slots(unit, rows)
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
        old_owner = labels[number][2]
        reviewed_move = (unit["volume"], unit["unit"], number, old_owner, skill) == (
            "數學2", "單元1 數列與遞迴關係", 12697, "gh_RecursiveRelation", "gh_Sequence",
        )
        if old_owner != skill and not reviewed_move:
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


def _checked_math2_preview_slots(unit, rows):
    """Check source fidelity without promoting unreviewed mastery stages."""
    from collections import Counter
    from core.fixed_textbook_practice import stem_sha256

    from core.math2_late_chapter_v3 import updated_chapter_profile

    if math2_late_catalog_enabled():
        unit = updated_chapter_profile(unit, rows) or unit

    actual = {row.id: row for row in rows if "習題" in (row.source_description or "")}
    slots = unit["worksheet"]
    all_ids = [x["example"] for slot in slots for x in (slot, *slot.get("aliases", []))]
    if Counter(all_ids) != Counter(list(actual)):
        raise ValueError("Math 2 chapter differs from reviewed worksheet slots")
    references = {(x["example"], x["skill"], x["reason"]) for x in unit.get("reference_only", [])}
    for slot in slots:
        legacy_owner = slot.get("generator_skill")
        if legacy_owner is not None and (
            unit["unit"], slot["example"], legacy_owner, slot["skill"], slot.get("type"),
        ) != ("單元4 排列", 12800, "gh_PermutationWithIdenticalItems", "gh_LinearPermutation", "colored_distinct_items"):
            raise ValueError("Unreviewed Math 2 generator owner correction")
        for entry in (slot, *slot.get("aliases", [])):
            row = actual[entry["example"]]
            owner = legacy_owner if entry is slot and legacy_owner else entry.get("skill", slot["skill"])
            if (row.source_description != entry["source_label"]
                    or stem_sha256(row.problem_text) != entry["source_sha256"]
                    or row.skill_id != owner):
                raise ValueError("Math 2 chapter source changed")
        if slot.get("reference_only"):
            if ((slot["example"], slot["skill"], slot["reference_only"]) not in references
                    or "type" in slot or "mastery_type" in slot):
                raise ValueError("Unreviewed Math 2 reference")
        elif not slot.get("type") or (slot.get("aliases") and not slot.get("late_math2_assessment")):
            raise ValueError("Unvalidated Math 2 generated slot")
    return tuple(slots)



def math4a_u03_request_scope() -> bool | None:
    """Read the curriculum navigation attached to a practice request.

    Returns True for Math4A unit 3, False for another identified unit, and None
    when the request does not identify its unit.
    """
    from urllib.parse import parse_qs, urlparse

    from flask import has_request_context, request

    if not has_request_context():
        return None
    values = {
        "volume": request.args.get("nav_volume") or request.args.get("volume") or "",
        "chapter": request.args.get("nav_chapter") or request.args.get("chapter") or "",
    }
    if not values["volume"] and not values["chapter"] and request.referrer:
        query = parse_qs(urlparse(request.referrer).query)
        values = {
            "volume": (query.get("nav_volume") or query.get("volume") or [""])[0],
            "chapter": (query.get("nav_chapter") or query.get("chapter") or [""])[0],
        }
    if not values["volume"] and not values["chapter"]:
        return None
    return values["volume"] == "數學4A" and values["chapter"] == "單元3 空間向量的運算"


def math4a_u04_request_scope() -> bool | None:
    """Return True for Math4A unit 4, False for another identified unit, and None if unidentified."""
    from urllib.parse import parse_qs, urlparse

    from flask import has_request_context, request

    if not has_request_context():
        return None
    values = {
        "volume": request.args.get("nav_volume") or request.args.get("volume") or "",
        "chapter": request.args.get("nav_chapter") or request.args.get("chapter") or "",
    }
    if not values["volume"] and not values["chapter"] and request.referrer:
        query = parse_qs(urlparse(request.referrer).query)
        values = {
            "volume": (query.get("nav_volume") or query.get("volume") or [""])[0],
            "chapter": (query.get("nav_chapter") or query.get("chapter") or [""])[0],
        }
    if not values["volume"] and not values["chapter"]:
        return None
    return values["volume"] == "數學4A" and values["chapter"] == "單元4 三階行列式"


def math4a_u05_request_scope() -> bool | None:
    """Return True for Math4A unit 5, False for another identified unit, and None if unidentified."""
    from urllib.parse import parse_qs, urlparse

    from flask import has_request_context, request

    if not has_request_context():
        return None
    values = {
        "volume": request.args.get("nav_volume") or request.args.get("volume") or "",
        "chapter": request.args.get("nav_chapter") or request.args.get("chapter") or "",
    }
    if not values["volume"] and not values["chapter"] and request.referrer:
        query = parse_qs(urlparse(request.referrer).query)
        values = {
            "volume": (query.get("nav_volume") or query.get("volume") or [""])[0],
            "chapter": (query.get("nav_chapter") or query.get("chapter") or [""])[0],
        }
    if not values["volume"] and not values["chapter"]:
        return None
    return values["volume"] == "數學4A" and values["chapter"] == "單元5 空間中的平面"


def math4a_u06_request_scope() -> bool | None:
    """Return True for Math4A unit 6, False for another identified unit, and None if unidentified."""
    from urllib.parse import parse_qs, urlparse

    from flask import has_request_context, request

    if not has_request_context():
        return None
    values = {
        "volume": request.args.get("nav_volume") or request.args.get("volume") or "",
        "chapter": request.args.get("nav_chapter") or request.args.get("chapter") or "",
    }
    if not values["volume"] and not values["chapter"] and request.referrer:
        query = parse_qs(urlparse(request.referrer).query)
        values = {
            "volume": (query.get("nav_volume") or query.get("volume") or [""])[0],
            "chapter": (query.get("nav_chapter") or query.get("chapter") or [""])[0],
        }
    if not values["volume"] and not values["chapter"]:
        return None
    return values["volume"] == "數學4A" and values["chapter"] == "單元6 空間中的直線"



def math4a_u07_request_scope() -> bool | None:
    """Return True for Math4A unit 7, False for another identified unit, and None if unidentified."""
    from urllib.parse import parse_qs, urlparse

    from flask import has_request_context, request

    if not has_request_context():
        return None
    values = {
        "volume": request.args.get("nav_volume") or request.args.get("volume") or "",
        "chapter": request.args.get("nav_chapter") or request.args.get("chapter") or "",
    }
    if not values["volume"] and not values["chapter"] and request.referrer:
        query = parse_qs(urlparse(request.referrer).query)
        values = {
            "volume": (query.get("nav_volume") or query.get("volume") or [""])[0],
            "chapter": (query.get("nav_chapter") or query.get("chapter") or [""])[0],
        }
    if not values["volume"] and not values["chapter"]:
        return None
    return values["volume"] == "數學4A" and values["chapter"] == "單元7 條件機率與貝氏定理"



def math4a_u08_request_scope() -> bool | None:
    """Return True for Math4A unit 8, False for another identified unit, and None if unidentified."""
    from urllib.parse import parse_qs, urlparse

    from flask import has_request_context, request

    if not has_request_context():
        return None
    values = {
        "volume": request.args.get("nav_volume") or request.args.get("volume") or "",
        "chapter": request.args.get("nav_chapter") or request.args.get("chapter") or "",
    }
    if not values["volume"] and not values["chapter"] and request.referrer:
        query = parse_qs(urlparse(request.referrer).query)
        values = {
            "volume": (query.get("nav_volume") or query.get("volume") or [""])[0],
            "chapter": (query.get("nav_chapter") or query.get("chapter") or [""])[0],
        }
    if not values["volume"] and not values["chapter"]:
        return None
    return values["volume"] == "數學4A" and values["chapter"] == "單元8 三元一次聯立方程式"

def math4a_u09_request_scope() -> bool | None:
    """Return True for Math4A unit 9, False for another identified unit, and None if unidentified."""
    from urllib.parse import parse_qs, urlparse

    from flask import has_request_context, request

    if not has_request_context():
        return None
    values = {
        "volume": request.args.get("nav_volume") or request.args.get("volume") or "",
        "chapter": request.args.get("nav_chapter") or request.args.get("chapter") or "",
    }
    if not values["volume"] and not values["chapter"] and request.referrer:
        query = parse_qs(urlparse(request.referrer).query)
        values = {
            "volume": (query.get("nav_volume") or query.get("volume") or [""])[0],
            "chapter": (query.get("nav_chapter") or query.get("chapter") or [""])[0],
        }
    if not values["volume"] and not values["chapter"]:
        return None
    return values["volume"] == "數學4A" and values["chapter"] == "單元9 矩陣的運算"

def elective_a1_u01_request_scope() -> bool | None:
    """Return True for elective mathematics A upper unit 1, False for another identified unit."""
    from urllib.parse import parse_qs, urlparse

    from flask import has_request_context, request

    if not has_request_context():
        return None
    values = {
        "volume": request.args.get("nav_volume") or request.args.get("volume") or "",
        "chapter": request.args.get("nav_chapter") or request.args.get("chapter") or "",
    }
    if not values["volume"] and not values["chapter"] and request.referrer:
        query = parse_qs(urlparse(request.referrer).query)
        values = {
            "volume": (query.get("nav_volume") or query.get("volume") or [""])[0],
            "chapter": (query.get("nav_chapter") or query.get("chapter") or [""])[0],
        }
    if not values["volume"] and not values["chapter"]:
        return None
    return values["volume"] == "選修數學甲(上)" and (
        values["chapter"] == "單元1 數列的極限與無窮等比級數"
        or (not values["chapter"] and request.path in {"/dashboard", "/api/dashboard/skill-card-mastery"})
    )

def elective_a1_u02_request_scope() -> bool | None:
    """Return True for elective mathematics A upper unit 2, False for another identified unit."""
    from urllib.parse import parse_qs, urlparse

    from flask import has_request_context, request

    if not has_request_context():
        return None
    values = {
        "volume": request.args.get("nav_volume") or request.args.get("volume") or "",
        "chapter": request.args.get("nav_chapter") or request.args.get("chapter") or "",
    }
    if not values["volume"] and not values["chapter"] and request.referrer:
        query = parse_qs(urlparse(request.referrer).query)
        values = {
            "volume": (query.get("nav_volume") or query.get("volume") or [""])[0],
            "chapter": (query.get("nav_chapter") or query.get("chapter") or [""])[0],
        }
    if not values["volume"] and not values["chapter"]:
        return None
    return values["volume"] == "選修數學甲(上)" and (
        values["chapter"] == "單元2 函數與函數的極限"
        or (not values["chapter"] and request.path in {"/dashboard", "/api/dashboard/skill-card-mastery"})
    )


def elective_a1_u03_request_scope() -> bool | None:
    """Return True for elective mathematics A upper unit 3, False for another identified unit."""
    from urllib.parse import parse_qs, urlparse

    from flask import has_request_context, request

    if not has_request_context():
        return None
    values = {
        "volume": request.args.get("nav_volume") or request.args.get("volume") or "",
        "chapter": request.args.get("nav_chapter") or request.args.get("chapter") or "",
    }
    if not values["volume"] and not values["chapter"] and request.referrer:
        query = parse_qs(urlparse(request.referrer).query)
        values = {
            "volume": (query.get("nav_volume") or query.get("volume") or [""])[0],
            "chapter": (query.get("nav_chapter") or query.get("chapter") or [""])[0],
        }
    if not values["volume"] and not values["chapter"]:
        return None
    return values["volume"] == "選修數學甲(上)" and (
        values["chapter"] == "單元3 微分"
        or (not values["chapter"] and request.path in {"/dashboard", "/api/dashboard/skill-card-mastery"})
    )


def elective_a1_u04_request_scope() -> bool | None:
    """Return True for elective mathematics A upper unit 4, False for another identified unit."""
    from urllib.parse import parse_qs, urlparse

    from flask import has_request_context, request

    if not has_request_context():
        return None
    values = {
        "volume": request.args.get("nav_volume") or request.args.get("volume") or "",
        "chapter": request.args.get("nav_chapter") or request.args.get("chapter") or "",
    }
    if not values["volume"] and not values["chapter"] and request.referrer:
        query = parse_qs(urlparse(request.referrer).query)
        values = {
            "volume": (query.get("nav_volume") or query.get("volume") or [""])[0],
            "chapter": (query.get("nav_chapter") or query.get("chapter") or [""])[0],
        }
    if not values["volume"] and not values["chapter"]:
        return None
    return values["volume"] == "選修數學甲(上)" and (
        values["chapter"] == "單元4 函數性質的判定"
        or (not values["chapter"] and request.path in {"/dashboard", "/api/dashboard/skill-card-mastery"})
    )


def elective_a1_u05_request_scope() -> bool | None:
    """Return True for elective mathematics A upper unit 5, False for another identified unit."""
    from urllib.parse import parse_qs, urlparse

    from flask import has_request_context, request

    if not has_request_context():
        return None
    values = {
        "volume": request.args.get("nav_volume") or request.args.get("volume") or "",
        "chapter": request.args.get("nav_chapter") or request.args.get("chapter") or "",
    }
    if not values["volume"] and not values["chapter"] and request.referrer:
        query = parse_qs(urlparse(request.referrer).query)
        values = {
            "volume": (query.get("nav_volume") or query.get("volume") or [""])[0],
            "chapter": (query.get("nav_chapter") or query.get("chapter") or [""])[0],
        }
    if not values["volume"] and not values["chapter"]:
        return None
    return values["volume"] == "選修數學甲(上)" and (
        values["chapter"] == "單元5 積分"
        or (not values["chapter"] and request.path in {"/dashboard", "/api/dashboard/skill-card-mastery"})
    )


def elective_a1_u06_request_scope() -> bool | None:
    """Return True for elective mathematics A upper unit 6, False for another identified unit."""
    from urllib.parse import parse_qs, urlparse

    from flask import has_request_context, request

    if not has_request_context():
        return None
    values = {
        "volume": request.args.get("nav_volume") or request.args.get("volume") or "",
        "chapter": request.args.get("nav_chapter") or request.args.get("chapter") or "",
    }
    if not values["volume"] and not values["chapter"] and request.referrer:
        query = parse_qs(urlparse(request.referrer).query)
        values = {
            "volume": (query.get("nav_volume") or query.get("volume") or [""])[0],
            "chapter": (query.get("nav_chapter") or query.get("chapter") or [""])[0],
        }
    if not values["volume"] and not values["chapter"]:
        return None
    return values["volume"] == "選修數學甲(上)" and (
        values["chapter"] == "單元6 積分的應用"
        or (not values["chapter"] and request.path in {"/dashboard", "/api/dashboard/skill-card-mastery"})
    )


def elective_a2_u01_request_scope() -> bool | None:
    """Return True for elective mathematics A lower unit 1, False for another identified unit."""
    from urllib.parse import parse_qs, urlparse

    from flask import has_request_context, request

    if not has_request_context():
        return None
    values = {
        "volume": request.args.get("nav_volume") or request.args.get("volume") or "",
        "chapter": request.args.get("nav_chapter") or request.args.get("chapter") or "",
    }
    if not values["volume"] and not values["chapter"] and request.referrer:
        query = parse_qs(urlparse(request.referrer).query)
        values = {
            "volume": (query.get("nav_volume") or query.get("volume") or [""])[0],
            "chapter": (query.get("nav_chapter") or query.get("chapter") or [""])[0],
        }
    if not values["volume"] and not values["chapter"]:
        return None
    return values["volume"] == "選修數學甲(下)" and (
        values["chapter"] == "單元1 離散型隨機變數"
        or (not values["chapter"] and request.path in {"/dashboard", "/api/dashboard/skill-card-mastery"})
    )


def elective_a2_u02_request_scope() -> bool | None:
    """Return True for elective mathematics A lower unit 2, False for another identified unit."""
    from urllib.parse import parse_qs, urlparse

    from flask import has_request_context, request

    if not has_request_context():
        return None
    values = {
        "volume": request.args.get("nav_volume") or request.args.get("volume") or "",
        "chapter": request.args.get("nav_chapter") or request.args.get("chapter") or "",
    }
    if not values["volume"] and not values["chapter"] and request.referrer:
        query = parse_qs(urlparse(request.referrer).query)
        values = {
            "volume": (query.get("nav_volume") or query.get("volume") or [""])[0],
            "chapter": (query.get("nav_chapter") or query.get("chapter") or [""])[0],
        }
    if not values["volume"] and not values["chapter"]:
        return None
    return values["volume"] == "選修數學甲(下)" and (
        values["chapter"] == "單元2 二項分布與幾何分布"
        or (not values["chapter"] and request.path in {"/dashboard", "/api/dashboard/skill-card-mastery"})
    )


def elective_a2_u03_request_scope() -> bool | None:
    """Return True for elective mathematics A lower unit 2, False for another identified unit."""
    from urllib.parse import parse_qs, urlparse

    from flask import has_request_context, request

    if not has_request_context():
        return None
    values = {
        "volume": request.args.get("nav_volume") or request.args.get("volume") or "",
        "chapter": request.args.get("nav_chapter") or request.args.get("chapter") or "",
    }
    if not values["volume"] and not values["chapter"] and request.referrer:
        query = parse_qs(urlparse(request.referrer).query)
        values = {
            "volume": (query.get("nav_volume") or query.get("volume") or [""])[0],
            "chapter": (query.get("nav_chapter") or query.get("chapter") or [""])[0],
        }
    if not values["volume"] and not values["chapter"]:
        return None
    return values["volume"] == "選修數學甲(下)" and (
        values["chapter"] == "單元3 複數與多項式方程式"
        or (not values["chapter"] and request.path in {"/dashboard", "/api/dashboard/skill-card-mastery"})
    )


def elective_a2_u04_request_scope() -> bool | None:
    """Return True for elective mathematics A lower unit 2, False for another identified unit."""
    from urllib.parse import parse_qs, urlparse

    from flask import has_request_context, request

    if not has_request_context():
        return None
    values = {
        "volume": request.args.get("nav_volume") or request.args.get("volume") or "",
        "chapter": request.args.get("nav_chapter") or request.args.get("chapter") or "",
    }
    if not values["volume"] and not values["chapter"] and request.referrer:
        query = parse_qs(urlparse(request.referrer).query)
        values = {
            "volume": (query.get("nav_volume") or query.get("volume") or [""])[0],
            "chapter": (query.get("nav_chapter") or query.get("chapter") or [""])[0],
        }
    if not values["volume"] and not values["chapter"]:
        return None
    return values["volume"] == "選修數學甲(下)" and (
        values["chapter"] == "單元4 複數的幾何意涵"
        or (not values["chapter"] and request.path in {"/dashboard", "/api/dashboard/skill-card-mastery"})
    )


def elective_a2_u05_request_scope() -> bool | None:
    """Return True for elective mathematics A lower unit 2, False for another identified unit."""
    from urllib.parse import parse_qs, urlparse

    from flask import has_request_context, request

    if not has_request_context():
        return None
    values = {
        "volume": request.args.get("nav_volume") or request.args.get("volume") or "",
        "chapter": request.args.get("nav_chapter") or request.args.get("chapter") or "",
    }
    if not values["volume"] and not values["chapter"] and request.referrer:
        query = parse_qs(urlparse(request.referrer).query)
        values = {
            "volume": (query.get("nav_volume") or query.get("volume") or [""])[0],
            "chapter": (query.get("nav_chapter") or query.get("chapter") or [""])[0],
        }
    if not values["volume"] and not values["chapter"]:
        return None
    return values["volume"] == "選修數學甲(下)" and (
        values["chapter"] == "單元5 拋物線"
        or (not values["chapter"] and request.path in {"/dashboard", "/api/dashboard/skill-card-mastery"})
    )


def elective_a2_u06_request_scope() -> bool | None:
    """Return True for elective mathematics A lower unit 2, False for another identified unit."""
    from urllib.parse import parse_qs, urlparse

    from flask import has_request_context, request

    if not has_request_context():
        return None
    values = {
        "volume": request.args.get("nav_volume") or request.args.get("volume") or "",
        "chapter": request.args.get("nav_chapter") or request.args.get("chapter") or "",
    }
    if not values["volume"] and not values["chapter"] and request.referrer:
        query = parse_qs(urlparse(request.referrer).query)
        values = {
            "volume": (query.get("nav_volume") or query.get("volume") or [""])[0],
            "chapter": (query.get("nav_chapter") or query.get("chapter") or [""])[0],
        }
    if not values["volume"] and not values["chapter"]:
        return None
    return values["volume"] == "選修數學甲(下)" and (
        values["chapter"] == "單元6 橢圓"
        or (not values["chapter"] and request.path in {"/dashboard", "/api/dashboard/skill-card-mastery"})
    )


def elective_a2_u07_request_scope() -> bool | None:
    """Return True for elective mathematics A lower unit 2, False for another identified unit."""
    from urllib.parse import parse_qs, urlparse

    from flask import has_request_context, request

    if not has_request_context():
        return None
    values = {
        "volume": request.args.get("nav_volume") or request.args.get("volume") or "",
        "chapter": request.args.get("nav_chapter") or request.args.get("chapter") or "",
    }
    if not values["volume"] and not values["chapter"] and request.referrer:
        query = parse_qs(urlparse(request.referrer).query)
        values = {
            "volume": (query.get("nav_volume") or query.get("volume") or [""])[0],
            "chapter": (query.get("nav_chapter") or query.get("chapter") or [""])[0],
        }
    if not values["volume"] and not values["chapter"]:
        return None
    return values["volume"] == "選修數學甲(下)" and (
        values["chapter"] == "單元7 雙曲線"
        or (not values["chapter"] and request.path in {"/dashboard", "/api/dashboard/skill-card-mastery"})
    )


def math4a_u10_request_scope() -> bool | None:
    """Return True for Math4A unit 10, False for another identified unit, and None if unidentified."""
    from urllib.parse import parse_qs, urlparse

    from flask import has_request_context, request

    if not has_request_context():
        return None
    values = {
        "volume": request.args.get("nav_volume") or request.args.get("volume") or "",
        "chapter": request.args.get("nav_chapter") or request.args.get("chapter") or "",
    }
    if not values["volume"] and not values["chapter"] and request.referrer:
        query = parse_qs(urlparse(request.referrer).query)
        values = {
            "volume": (query.get("nav_volume") or query.get("volume") or [""])[0],
            "chapter": (query.get("nav_chapter") or query.get("chapter") or [""])[0],
        }
    if not values["volume"] and not values["chapter"]:
        return None
    return values["volume"] == "數學4A" and values["chapter"] == "單元10 矩陣的應用"


def _math3a_u09_owns_shared_skill(skill_id: str) -> bool:
    """Keep Math3A unit 9 stage routes for skills that unit also uses.

    Math4A unit 3 shares gh_OrthogonalProjection and gh_CauchySchwarzInequality
    with Math3A unit 9. Unit 3 takes those stages only when the request's
    curriculum navigation identifies Math4A unit 3.
    """
    from core.math3a_u09_candidate_runtime import staged as staged_u09

    if not staged_u09(skill_id)[0]:
        return False
    return math4a_u03_request_scope() is not True


def general_high_preview_enabled(skill_id: str) -> bool:
    from core.guest_demo import is_guest_demo

    if not str(skill_id).startswith("gh_") or not has_app_context() or is_guest_demo():
        return False
    from core.math3a_u02_candidate_runtime import SKILLS, staged

    from core.math3a_u03_candidate_runtime import staged as staged_u03

    from core.math3a_u04_candidate_runtime import staged as staged_u04

    from core.math3a_u10_candidate_runtime import staged as staged_u10

    if staged_u10(skill_id)[0]:
        return True
    from core.math4a_u01_candidate_runtime import staged as staged_m4a_u01

    if staged_m4a_u01(skill_id)[0]:
        return True
    from core.math4a_u02_candidate_runtime import staged as staged_m4a_u02

    if staged_m4a_u02(skill_id)[0]:
        return True
    from core.math4a_u03_candidate_runtime import staged as staged_m4a_u03

    if staged_m4a_u03(skill_id)[0] and not _math3a_u09_owns_shared_skill(skill_id):
        return True
    from core.math4a_u04_candidate_runtime import staged as staged_m4a_u04

    if staged_m4a_u04(skill_id)[0] and math4a_u04_request_scope() is not False:
        return True
    from core.math4a_u05_candidate_runtime import staged as staged_m4a_u05

    if staged_m4a_u05(skill_id)[0] and math4a_u05_request_scope() is not False:
        return True
    from core.math4a_u06_candidate_runtime import staged as staged_m4a_u06

    if staged_m4a_u06(skill_id)[0] and math4a_u06_request_scope() is not False:
        return True

    from core.math4a_u07_candidate_runtime import staged as staged_m4a_u07

    if staged_m4a_u07(skill_id)[0] and math4a_u07_request_scope() is not False:
        return True

    from core.math4a_u08_candidate_runtime import staged as staged_m4a_u08

    if staged_m4a_u08(skill_id)[0] and math4a_u08_request_scope() is not False:
        return True
    from core.math4a_u09_candidate_runtime import staged as staged_m4a_u09
    from core.math4a_u10_candidate_runtime import staged as staged_m4a_u10

    if staged_m4a_u09(skill_id)[0] and math4a_u09_request_scope() is not False:
        return True
    if staged_m4a_u10(skill_id)[0] and math4a_u10_request_scope() is not False:
        return True
    from core.elective_a1_u01_candidate_runtime import staged as staged_elective_a1_u01

    if staged_elective_a1_u01(skill_id)[0] and elective_a1_u01_request_scope() is not False:
        return True
    from core.elective_a1_u02_candidate_runtime import staged as staged_elective_a1_u02

    if staged_elective_a1_u02(skill_id)[0] and elective_a1_u02_request_scope() is not False:
        return True
    from core.elective_a1_u03_candidate_runtime import staged as staged_elective_a1_u03

    if staged_elective_a1_u03(skill_id)[0] and elective_a1_u03_request_scope() is not False:
        return True
    from core.elective_a1_u04_candidate_runtime import staged as staged_elective_a1_u04

    if staged_elective_a1_u04(skill_id)[0] and elective_a1_u04_request_scope() is not False:
        return True
    from core.elective_a1_u05_candidate_runtime import staged as staged_elective_a1_u05

    if staged_elective_a1_u05(skill_id)[0] and elective_a1_u05_request_scope() is not False:
        return True
    from core.elective_a1_u06_candidate_runtime import staged as staged_elective_a1_u06

    if staged_elective_a1_u06(skill_id)[0] and elective_a1_u06_request_scope() is not False:
        return True
    from core.elective_a2_u01_candidate_runtime import staged as staged_elective_a2_u01

    if staged_elective_a2_u01(skill_id)[0] and elective_a2_u01_request_scope() is not False:
        return True
    from core.elective_a2_u02_candidate_runtime import staged as staged_elective_a2_u02

    if staged_elective_a2_u02(skill_id)[0] and elective_a2_u02_request_scope() is not False:
        return True
    from core.elective_a2_u03_candidate_runtime import staged as staged_elective_a2_u03

    if staged_elective_a2_u03(skill_id)[0] and elective_a2_u03_request_scope() is not False:
        return True
    from core.elective_a2_u04_candidate_runtime import staged as staged_elective_a2_u04

    if staged_elective_a2_u04(skill_id)[0] and elective_a2_u04_request_scope() is not False:
        return True
    from core.elective_a2_u05_candidate_runtime import staged as staged_elective_a2_u05

    if staged_elective_a2_u05(skill_id)[0] and elective_a2_u05_request_scope() is not False:
        return True
    from core.elective_a2_u06_candidate_runtime import staged as staged_elective_a2_u06

    if staged_elective_a2_u06(skill_id)[0] and elective_a2_u06_request_scope() is not False:
        return True
    from core.elective_a2_u07_candidate_runtime import staged as staged_elective_a2_u07

    if staged_elective_a2_u07(skill_id)[0] and elective_a2_u07_request_scope() is not False:
        return True
    from core.math3a_u09_candidate_runtime import staged as staged_u09

    if staged_u09(skill_id)[0]:
        return True
    from core.math3a_u08_candidate_runtime import staged as staged_u08

    if staged_u08(skill_id)[0]:
        return True
    from core.math3a_u05_candidate_runtime import staged as staged_u05

    from core.math3a_u06_candidate_runtime import staged as staged_u06

    from core.math3a_u07_candidate_runtime import staged as staged_u07

    if staged_u07(skill_id)[0]:
        return True
    from core.math3a_u05_candidate_runtime import staged as staged_u05

    from core.math3a_u06_candidate_runtime import staged as staged_u06

    if staged_u06(skill_id)[0]:
        return True
    from core.math3a_u05_candidate_runtime import staged as staged_u05

    if staged_u05(skill_id)[0]:
        return True
    if staged_u04(skill_id)[0]:
        return True
    if staged_u03(skill_id)[0]:
        return True
    if skill_id in SKILLS and staged(skill_id)[0]:
        return True
    entry = _catalog().get(skill_id)
    if not entry or entry.get("reference_only_skill"):
        return False
    if "middle_sources" in entry:
        if not _math2_middle_stage_enabled():
            return False
        plugin = _math2_middle_plugin(entry)
        if plugin is not None:
            if not plugin.source_valid(skill_id, entry):
                return False
        elif entry.get("profile_plugin") or not _math2_middle_sources_valid(skill_id, entry):
            return False
    elif entry.get("reviewed_math3a_u01"):
        from core.math3a_u01_source_gate import DOMAIN, live_math3a_u01_sources_match

        if entry["domain"] != DOMAIN or not live_math3a_u01_sources_match():
            return False
    elif "sources" not in entry:
        return True
    elif _checked_late_stage_sources(skill_id) is None:
        return False
    try:
        _validated_routes(skill_id)
    except (ValueError, KeyError, TypeError, LookupError):
        logger.exception("Late Math2 staged route rejected: %s", skill_id)
        return False
    return True


@lru_cache(maxsize=16)
def _validated_routes(skill_id: str):
    from core.gencode.skill_fixed_domain_authority import resolve_domain_authority
    from core.gencode.services.generator_problem_type_inventory import normalize_problem_type_id
    from core.practice_type_rotation import get_practice_type_pool

    entry = _catalog()[skill_id]
    _check_general_high_domain_binding(skill_id, entry["domain"])
    pool = get_practice_type_pool(skill_id)
    plugin = _math2_middle_plugin(entry) if "middle_sources" in entry else None
    worksheet = (tuple(r for r in plugin.worksheet() if r["skill"] == skill_id) if plugin is not None else
                 tuple(r for r in _math2_middle_unit(skill_id)["worksheet"] if r["skill"] == skill_id) if "middle_sources" in entry else
                 _late_stage_profiles()[skill_id][2] if "sources" in entry else
                 next(unit["worksheet"] for unit in _profiles() if skill_id in unit["skills"]))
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
            allowed = {item["component_id"] for item in pool.get(operation, [])
                       if "sources" not in entry or (
                           type(item.get("textbook_example_id")) is int
                           and item["textbook_example_id"] in examples
                           and item["component_id"] == f"src_{item['textbook_example_id']}"
                       )}
            projection = group.get("projection")
            projection_rules = {
                "u8_affine_percentile": ("gh_MedianAndPercentiles", "percentile_frequency", "advanced",
                                          {12920}, "_affine_percentile"),
                "u8_inverse_sd": ("gh_VarianceAndStandardDeviation", "unknown_given_sd", "advanced",
                                   {12925}, "_inverse_sd"),
                "u8_reverse_weighted": ("gh_Mean", "weighted_mean_unknown", "advanced",
                                         {12913}, "_reverse_weighted"),
                "u8_scale_from_max": ("gh_DataScalingAndShifting", "linear_find_scale_sd", "advanced",
                                       {12942}, "_scale_from_max"),
                "u8_inverse_affine": ("gh_DataScalingAndShifting", "linear_mean_sd", "advanced",
                                       {12942}, "_inverse_affine"),
                "u8_negative_scale": ("gh_DataScalingAndShifting", "linear_mean_sd", "basic",
                                       {12942}, "_negative_scale"),
                "u7_reverse_premium": (MATH2_MIDDLE_STAGE_SKILL, "insurance_expectation", "advanced",
                                        {12895}, "_reverse_premium"),
                "math2_arithmetic_reconstruct": ("gh_Sequence", "arithmetic_from_terms", "basic",
                                                 {12667}, "_arithmetic_reconstruct"),
                "math2_first_negative": ("gh_Sequence", "arithmetic_from_terms", "advanced",
                                         {12667}, "_first_negative"),
                "math2_growth_threshold": ("gh_RecursiveRelation", "recurrence_from_process", "advanced",
                                            {12687}, "_growth_threshold"),
                "math2_positive_ratio": ("gh_Sequence", "progression_three_numbers", "advanced",
                                         {12671}, "_positive_ratio"),
                "half_plane_foundation": ("gh_LinearInequalityInTwoVariables", "graph_inequality_system", "basic",
                                          {12425, 12426, 12428, 12429}, "_foundation"),
                "reflected_path": ("gh_ParallelAndPerpendicularLines", "solve_line_constructions", "advanced",
                                   {12418}, "_reflection_path"),
                "guided_quotient_reconstruction": ("gh_RemainderTheorem", "solve_polynomial_from_remainder_congruences",
                                                   "advanced", {12539}, "_reconstruction"),
            }
            if plugin is not None:
                projection_rules.update(plugin.PROJECTIONS)
            suffix = ""
            if projection is not None:
                rule = projection_rules.get(projection)
                if rule is None or rule[:3] != (skill_id, operation, stage) or not set(examples) <= rule[3]:
                    raise ValueError(f"Unverified stage projection: {skill_id}:{kind}")
                suffix = rule[4]
            routes = tuple(f"src_{value}{suffix}" for value in examples)
            if "middle_sources" in entry:
                allowed = {item["component_id"] for item in pool.get(operation, [])
                           if type(item.get("textbook_example_id")) is int
                           and item["textbook_example_id"] in examples
                           and item["component_id"] == f"src_{item['textbook_example_id']}{suffix}"}
            if not set(routes) <= allowed or used.intersection(routes):
                raise ValueError(f"Unverified stage route: {skill_id}:{kind}")
            used.update(routes)
            stages[kind] = (stage, routes)
            operations[kind] = operation
    return stages, operations


def _late_heron_prerequisite_enabled(skill_id: str) -> bool:
    from core import general_high_math2_u12_heron_prerequisite as heron

    if skill_id != heron.SKILL:
        return False
    candidate = _checked_late_stage_sources(skill_id)
    return candidate is not None and heron.source_valid(candidate[0])


def general_high_stage_routes(skill_id: str):
    if not general_high_preview_enabled(skill_id):
        return {}
    from core.math3a_u02_candidate_runtime import SKILLS, staged

    from core.math3a_u03_candidate_runtime import staged as staged_u03

    from core.math3a_u04_candidate_runtime import staged as staged_u04

    from core.math3a_u10_candidate_runtime import staged as staged_u10

    if trial_routes := staged_u10(skill_id)[0]:
        return trial_routes
    from core.math4a_u01_candidate_runtime import staged as staged_m4a_u01

    if trial_routes := staged_m4a_u01(skill_id)[0]:
        return trial_routes
    from core.math4a_u02_candidate_runtime import staged as staged_m4a_u02

    if trial_routes := staged_m4a_u02(skill_id)[0]:
        return trial_routes
    from core.math4a_u03_candidate_runtime import staged as staged_m4a_u03

    if not _math3a_u09_owns_shared_skill(skill_id) and (trial_routes := staged_m4a_u03(skill_id)[0]):
        return trial_routes
    from core.math4a_u04_candidate_runtime import staged as staged_m4a_u04

    if math4a_u04_request_scope() is not False and (trial_routes := staged_m4a_u04(skill_id)[0]):
        return trial_routes
    from core.math4a_u05_candidate_runtime import staged as staged_m4a_u05

    if math4a_u05_request_scope() is not False and (trial_routes := staged_m4a_u05(skill_id)[0]):
        return trial_routes
    from core.math4a_u06_candidate_runtime import staged as staged_m4a_u06

    if math4a_u06_request_scope() is not False and (trial_routes := staged_m4a_u06(skill_id)[0]):
        return trial_routes

    from core.math4a_u07_candidate_runtime import staged as staged_m4a_u07

    if math4a_u07_request_scope() is not False and (trial_routes := staged_m4a_u07(skill_id)[0]):
        return trial_routes

    from core.math4a_u08_candidate_runtime import staged as staged_m4a_u08

    if math4a_u08_request_scope() is not False and (trial_routes := staged_m4a_u08(skill_id)[0]):
        return trial_routes
    from core.math4a_u09_candidate_runtime import staged as staged_m4a_u09
    from core.math4a_u10_candidate_runtime import staged as staged_m4a_u10

    if math4a_u09_request_scope() is not False and (trial_routes := staged_m4a_u09(skill_id)[0]):
        return trial_routes
    if math4a_u10_request_scope() is not False and (trial_routes := staged_m4a_u10(skill_id)[0]):
        return trial_routes
    from core.elective_a1_u01_candidate_runtime import staged as staged_elective_a1_u01

    if elective_a1_u01_request_scope() is not False and (trial_routes := staged_elective_a1_u01(skill_id)[0]):
        return trial_routes
    from core.elective_a1_u02_candidate_runtime import staged as staged_elective_a1_u02

    if elective_a1_u02_request_scope() is not False and (trial_routes := staged_elective_a1_u02(skill_id)[0]):
        return trial_routes
    from core.elective_a1_u03_candidate_runtime import staged as staged_elective_a1_u03

    if elective_a1_u03_request_scope() is not False and (trial_routes := staged_elective_a1_u03(skill_id)[0]):
        return trial_routes
    from core.elective_a1_u04_candidate_runtime import staged as staged_elective_a1_u04

    if elective_a1_u04_request_scope() is not False and (trial_routes := staged_elective_a1_u04(skill_id)[0]):
        return trial_routes
    from core.elective_a1_u05_candidate_runtime import staged as staged_elective_a1_u05

    if elective_a1_u05_request_scope() is not False and (trial_routes := staged_elective_a1_u05(skill_id)[0]):
        return trial_routes
    from core.elective_a1_u06_candidate_runtime import staged as staged_elective_a1_u06

    if elective_a1_u06_request_scope() is not False and (trial_routes := staged_elective_a1_u06(skill_id)[0]):
        return trial_routes
    from core.elective_a2_u01_candidate_runtime import staged as staged_elective_a2_u01

    if elective_a2_u01_request_scope() is not False and (trial_routes := staged_elective_a2_u01(skill_id)[0]):
        return trial_routes
    from core.elective_a2_u02_candidate_runtime import staged as staged_elective_a2_u02

    if elective_a2_u02_request_scope() is not False and (trial_routes := staged_elective_a2_u02(skill_id)[0]):
        return trial_routes
    from core.elective_a2_u03_candidate_runtime import staged as staged_elective_a2_u03

    if elective_a2_u03_request_scope() is not False and (trial_routes := staged_elective_a2_u03(skill_id)[0]):
        return trial_routes
    from core.elective_a2_u04_candidate_runtime import staged as staged_elective_a2_u04

    if elective_a2_u04_request_scope() is not False and (trial_routes := staged_elective_a2_u04(skill_id)[0]):
        return trial_routes
    from core.elective_a2_u05_candidate_runtime import staged as staged_elective_a2_u05

    if elective_a2_u05_request_scope() is not False and (trial_routes := staged_elective_a2_u05(skill_id)[0]):
        return trial_routes
    from core.elective_a2_u06_candidate_runtime import staged as staged_elective_a2_u06

    if elective_a2_u06_request_scope() is not False and (trial_routes := staged_elective_a2_u06(skill_id)[0]):
        return trial_routes
    from core.elective_a2_u07_candidate_runtime import staged as staged_elective_a2_u07

    if elective_a2_u07_request_scope() is not False and (trial_routes := staged_elective_a2_u07(skill_id)[0]):
        return trial_routes
    from core.math3a_u09_candidate_runtime import staged as staged_u09

    if trial_routes := staged_u09(skill_id)[0]:
        return trial_routes
    from core.math3a_u08_candidate_runtime import staged as staged_u08

    if trial_routes := staged_u08(skill_id)[0]:
        return trial_routes
    from core.math3a_u05_candidate_runtime import staged as staged_u05

    from core.math3a_u06_candidate_runtime import staged as staged_u06

    from core.math3a_u07_candidate_runtime import staged as staged_u07

    if trial_routes := staged_u07(skill_id)[0]:
        return trial_routes
    from core.math3a_u05_candidate_runtime import staged as staged_u05

    from core.math3a_u06_candidate_runtime import staged as staged_u06

    if trial_routes := staged_u06(skill_id)[0]:
        return trial_routes
    from core.math3a_u05_candidate_runtime import staged as staged_u05

    if trial_routes := staged_u05(skill_id)[0]:
        return trial_routes
    if trial_routes := staged_u04(skill_id)[0]:
        return trial_routes
    if trial_routes := staged_u03(skill_id)[0]:
        return trial_routes
    if skill_id in SKILLS and (trial_routes := staged(skill_id)[0]):
        return trial_routes
    routes = dict(_validated_routes(skill_id)[0])
    if _late_heron_prerequisite_enabled(skill_id):
        from core import general_high_math2_u12_heron_prerequisite as heron

        routes[heron.MASTERY] = ("basic", (heron.COMPONENT,))
    return routes


def general_high_stage_generator_type(skill_id: str, mastery_type: str) -> str:
    if not general_high_preview_enabled(skill_id):
        return mastery_type
    if skill_id == "gh_TriangleAreaFormula":
        from core import general_high_math2_u12_heron_prerequisite as heron

        if mastery_type == heron.MASTERY and _late_heron_prerequisite_enabled(skill_id):
            return heron.OPERATION
    from core.math3a_u02_candidate_runtime import SKILLS, staged

    from core.math3a_u03_candidate_runtime import staged as staged_u03

    from core.math3a_u04_candidate_runtime import staged as staged_u04

    from core.math3a_u10_candidate_runtime import staged as staged_u10

    if operations := staged_u10(skill_id)[1]:
        return operations.get(mastery_type, mastery_type)
    from core.math4a_u01_candidate_runtime import staged as staged_m4a_u01

    if operations := staged_m4a_u01(skill_id)[1]:
        return operations.get(mastery_type, mastery_type)
    from core.math4a_u02_candidate_runtime import staged as staged_m4a_u02

    if operations := staged_m4a_u02(skill_id)[1]:
        return operations.get(mastery_type, mastery_type)
    from core.math4a_u03_candidate_runtime import staged as staged_m4a_u03

    if not _math3a_u09_owns_shared_skill(skill_id) and (operations := staged_m4a_u03(skill_id)[1]):
        return operations.get(mastery_type, mastery_type)
    from core.math4a_u04_candidate_runtime import staged as staged_m4a_u04

    if math4a_u04_request_scope() is not False and (operations := staged_m4a_u04(skill_id)[1]):
        return operations.get(mastery_type, mastery_type)
    from core.math4a_u05_candidate_runtime import staged as staged_m4a_u05

    if math4a_u05_request_scope() is not False and (operations := staged_m4a_u05(skill_id)[1]):
        return operations.get(mastery_type, mastery_type)
    from core.math4a_u06_candidate_runtime import staged as staged_m4a_u06

    if math4a_u06_request_scope() is not False and (operations := staged_m4a_u06(skill_id)[1]):
        return operations.get(mastery_type, mastery_type)

    from core.math4a_u07_candidate_runtime import staged as staged_m4a_u07

    if math4a_u07_request_scope() is not False and (operations := staged_m4a_u07(skill_id)[1]):
        return operations.get(mastery_type, mastery_type)

    from core.math4a_u08_candidate_runtime import staged as staged_m4a_u08

    if math4a_u08_request_scope() is not False and (operations := staged_m4a_u08(skill_id)[1]):
        return operations.get(mastery_type, mastery_type)
    from core.math4a_u09_candidate_runtime import staged as staged_m4a_u09
    from core.math4a_u10_candidate_runtime import staged as staged_m4a_u10

    if math4a_u09_request_scope() is not False and (operations := staged_m4a_u09(skill_id)[1]):
        return operations.get(mastery_type, mastery_type)
    if math4a_u10_request_scope() is not False and (operations := staged_m4a_u10(skill_id)[1]):
        return operations.get(mastery_type, mastery_type)
    from core.elective_a1_u01_candidate_runtime import staged as staged_elective_a1_u01

    if elective_a1_u01_request_scope() is not False and (operations := staged_elective_a1_u01(skill_id)[1]):
        return operations.get(mastery_type, mastery_type)
    from core.elective_a1_u02_candidate_runtime import staged as staged_elective_a1_u02

    if elective_a1_u02_request_scope() is not False and (operations := staged_elective_a1_u02(skill_id)[1]):
        return operations.get(mastery_type, mastery_type)
    from core.elective_a1_u03_candidate_runtime import staged as staged_elective_a1_u03

    if elective_a1_u03_request_scope() is not False and (operations := staged_elective_a1_u03(skill_id)[1]):
        return operations.get(mastery_type, mastery_type)
    from core.elective_a1_u04_candidate_runtime import staged as staged_elective_a1_u04

    if elective_a1_u04_request_scope() is not False and (operations := staged_elective_a1_u04(skill_id)[1]):
        return operations.get(mastery_type, mastery_type)
    from core.elective_a1_u05_candidate_runtime import staged as staged_elective_a1_u05

    if elective_a1_u05_request_scope() is not False and (operations := staged_elective_a1_u05(skill_id)[1]):
        return operations.get(mastery_type, mastery_type)
    from core.elective_a1_u06_candidate_runtime import staged as staged_elective_a1_u06

    if elective_a1_u06_request_scope() is not False and (operations := staged_elective_a1_u06(skill_id)[1]):
        return operations.get(mastery_type, mastery_type)
    from core.elective_a2_u01_candidate_runtime import staged as staged_elective_a2_u01

    if elective_a2_u01_request_scope() is not False and (operations := staged_elective_a2_u01(skill_id)[1]):
        return operations.get(mastery_type, mastery_type)
    from core.elective_a2_u02_candidate_runtime import staged as staged_elective_a2_u02

    if elective_a2_u02_request_scope() is not False and (operations := staged_elective_a2_u02(skill_id)[1]):
        return operations.get(mastery_type, mastery_type)
    from core.elective_a2_u03_candidate_runtime import staged as staged_elective_a2_u03

    if elective_a2_u03_request_scope() is not False and (operations := staged_elective_a2_u03(skill_id)[1]):
        return operations.get(mastery_type, mastery_type)
    from core.elective_a2_u04_candidate_runtime import staged as staged_elective_a2_u04

    if elective_a2_u04_request_scope() is not False and (operations := staged_elective_a2_u04(skill_id)[1]):
        return operations.get(mastery_type, mastery_type)
    from core.elective_a2_u05_candidate_runtime import staged as staged_elective_a2_u05

    if elective_a2_u05_request_scope() is not False and (operations := staged_elective_a2_u05(skill_id)[1]):
        return operations.get(mastery_type, mastery_type)
    from core.elective_a2_u06_candidate_runtime import staged as staged_elective_a2_u06

    if elective_a2_u06_request_scope() is not False and (operations := staged_elective_a2_u06(skill_id)[1]):
        return operations.get(mastery_type, mastery_type)
    from core.elective_a2_u07_candidate_runtime import staged as staged_elective_a2_u07

    if elective_a2_u07_request_scope() is not False and (operations := staged_elective_a2_u07(skill_id)[1]):
        return operations.get(mastery_type, mastery_type)
    from core.math3a_u09_candidate_runtime import staged as staged_u09

    if operations := staged_u09(skill_id)[1]:
        return operations.get(mastery_type, mastery_type)
    from core.math3a_u08_candidate_runtime import staged as staged_u08

    if operations := staged_u08(skill_id)[1]:
        return operations.get(mastery_type, mastery_type)
    from core.math3a_u05_candidate_runtime import staged as staged_u05

    from core.math3a_u06_candidate_runtime import staged as staged_u06

    from core.math3a_u07_candidate_runtime import staged as staged_u07

    if operations := staged_u07(skill_id)[1]:
        return operations.get(mastery_type, mastery_type)
    from core.math3a_u05_candidate_runtime import staged as staged_u05

    from core.math3a_u06_candidate_runtime import staged as staged_u06

    if operations := staged_u06(skill_id)[1]:
        return operations.get(mastery_type, mastery_type)
    from core.math3a_u05_candidate_runtime import staged as staged_u05

    if operations := staged_u05(skill_id)[1]:
        return operations.get(mastery_type, mastery_type)
    if operations := staged_u04(skill_id)[1]:
        return operations.get(mastery_type, mastery_type)
    if operations := staged_u03(skill_id)[1]:
        return operations.get(mastery_type, mastery_type)
    if skill_id in SKILLS and (operations := staged(skill_id)[1]):
        return operations.get(mastery_type, mastery_type)
    return _validated_routes(skill_id)[1].get(mastery_type, mastery_type)

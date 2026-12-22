"""Compile Elective A upper unit 4 registry metadata and source-component facades.

The verified snapshot is a compilation input only. The release package resolves
imported rows and assets independently. Nothing here connects to a database,
and this script never records human approval.
"""
from argparse import ArgumentParser
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
import shutil
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from core.gencode.reviewed_capability_promotion import BUNDLE_SCHEMA, preflight_reviewed_bundle
from core.gencode.skill_wrapper_compiler import (
    _build_generator_specs, _render_component_manifest, _render_new_house_init_py,
    _render_thin_facade_py,
)
from core.gencode.source_kind_resolver import resolve_source_kind_from_textbook_row
from core.gencode.v3_component_scaffold_builder import build_component_files_from_domain_payload

PACKAGE = "elective_a1_u04_function_properties"
PACKAGE_IMPORT = f"core.domain.promoted.{PACKAGE}"
DOMAIN_MODULE = f"{PACKAGE_IMPORT}.domain"
CHECKER = "elective_a1_u04_verified_answer_checker"
DOMAIN = "general_high.elective_a1_function_properties"
PINS_PATH = ROOT / "core/domain/promoted" / PACKAGE / "verified_source_pins.json"
PROFILE_PATH = ROOT / "configs/general_high_elective_a1_u04_candidate_coverage.json"
# All five Skills are bound to Elective A upper unit 4 in the source map. None has an existing promoted global default.
GLOBAL_DEFAULT_SKILLS = frozenset({"gh_FunctionIncreaseAndDecrease", "gh_ConcavityAndInflectionPointsOfFunctionGraphs", "gh_PlottingPolynomialFunctionGraphs", "gh_ExtremaOfPolynomialFunctions", "gh_OptimizationProblems"})
SHARED_SKILLS = frozenset()


def _encode(data):
    return json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def _write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    normalized = "\n".join(line.rstrip() for line in value.splitlines()).rstrip() + "\n"
    path.write_text(normalized, encoding="utf-8", newline="\n")


def _dump(path, data):
    _write(path, json.dumps(data, ensure_ascii=False, indent=2) + "\n")


def compile_sources():
    pins = json.loads(PINS_PATH.read_text(encoding="utf-8"))
    profile = json.loads(PROFILE_PATH.read_text(encoding="utf-8"))
    sources = pins["sources"]
    if len(sources) != 54 or pins["figure_count"] != 11 or pins["solution_figure_count"] != 0 or len(profile["worksheet"]) != 21:
        raise ValueError("Elective A upper unit 4 pinned coverage changed")
    worksheet = {str(slot["example"]) for slot in profile["worksheet"]}
    by_skill = defaultdict(list)
    operations = {}
    smoke_cases = defaultdict(list)
    bindings = {}
    for sid, pin in sorted(sources.items(), key=lambda item: item[1]["source_order"]):
        skill = pin["skill"]
        operation = pin["operation"]
        row = {"problem_type": pin["problem_type"], "source_description": pin["source_description"]}
        source_kind = "test" if sid in worksheet else resolve_source_kind_from_textbook_row(row)
        kind = "multi_part"
        meta = {
            "checker_key": CHECKER, "domain_operation": operation, "problem_type_id": operation,
            "equivalence_type": "elective_a1_u04_verified", "presentation_mode": kind,
            "response_mode": kind, "answer_type": kind,
            "answer_value_type": "structured_parts",
            "textbook_example_id": pin["id"], "template_slot": operation,
            "constraints": {"source_id": pin["id"]},
            "fixed_domain_key": DOMAIN, "curriculum_profile": "general_high",
            "source_kind": source_kind, "display_order": pin["source_order"],
            "source_order": pin["source_order"],
        }
        by_skill[skill].append({
            "component_id": f"src_{sid}", "textbook_example_id": pin["id"], "induced_spec_payload": meta,
        })
        spec = operations.setdefault(operation, {
            "handler": "build_source", "payload_adapter": "domain.adapt_source",
            "checker_keys": [CHECKER], "supported_answer_types": [],
            "supported_presentation_modes": [], "provided_capabilities": [operation],
        })
        if kind not in spec["supported_answer_types"]:
            spec["supported_answer_types"].append(kind)
        if kind not in spec["supported_presentation_modes"]:
            spec["supported_presentation_modes"].append(kind)
        for seed in (0, 7):
            smoke_cases[operation].append({"seed": seed, "constraints": {"source_id": pin["id"], "skill_id": skill}})
        if skill in GLOBAL_DEFAULT_SKILLS:
            binding = bindings.setdefault(skill, {"default_curriculum_profile": "general_high", "allowed_operations": []})
            if operation not in binding["allowed_operations"]:
                binding["allowed_operations"].append(operation)
    if set(by_skill) != set(profile["skills"]) or set(by_skill) != GLOBAL_DEFAULT_SKILLS | SHARED_SKILLS:
        raise ValueError("Elective A upper unit 4 skill coverage changed")
    if set(bindings) != GLOBAL_DEFAULT_SKILLS:
        raise ValueError("Elective A upper unit 4 global default bindings changed")
    # Learning sources in one learning group share that group's operation, as the
    # student mastery route requests it. Every source still has its own component.
    if set(operations) != {pin["operation"] for pin in sources.values()} or not operations:
        raise ValueError("Elective A upper unit 4 operation set differs from the pinned sources")
    if sum(len(cases) for cases in smoke_cases.values()) != 108:
        raise ValueError("Elective A upper unit 4 requires 108 smoke cases")
    if sum(len(items) for items in by_skill.values()) != 54:
        raise ValueError("Elective A upper unit 4 requires all 54 source components")
    return by_skill, operations, smoke_cases, bindings


def write_wrappers(output):
    output = Path(output).resolve()
    by_skill, _, _, _ = compile_sources()
    for skill in by_skill:
        skill_dir = output / "agent_skills_v3" / skill
        facade = output / "skills" / f"{skill}.py"
        if skill_dir.exists() or facade.exists():
            raise ValueError(f"Refusing to overwrite existing Skill wrappers: {skill}")
    for skill, components in by_skill.items():
        skill_dir = output / "agent_skills_v3" / skill
        for component in components:
            sid = component["textbook_example_id"]
            meta = component["induced_spec_payload"]
            domain = {
                "registered_payload_adapter": True, "fixed_domain_key": DOMAIN,
                "entrypoint": "build_source", "domain_module": DOMAIN_MODULE,
                "default_curriculum_profile": "general_high",
            }
            files = build_component_files_from_domain_payload(
                skill, component["component_id"], meta["source_kind"], domain, meta,
                textbook_example_id=sid,
            )
            files["generate.py"] += '''

def check(user_answer: Any, correct_answer: Any, question_payload: dict[str, Any]) -> bool:
    # Grade against the trusted stored payload only, not the legacy separate answer.
    from core.domain.promoted.elective_a1_u04_function_properties.domain import grade_verified

    if (question_payload.get("skill_id") != SKILL_ID
            or question_payload.get("textbook_example_id") != TEXTBOOK_EXAMPLE_ID
            or question_payload.get("component_id") != DEFAULT_COMPONENT_ID):
        return False
    try:
        return grade_verified(question_payload, user_answer) is True
    except (OSError, TypeError, LookupError, ValueError):
        return False
'''
            for name, code in files.items():
                _write(skill_dir / "components" / component["component_id"] / name, code)
        keys, specs = _build_generator_specs(components)
        args = {"skill_id": skill, "generator_keys": keys, "generator_specs": specs}
        house_code = _render_new_house_init_py(**args)
        fallback = "    from core.gencode.runtime_skill_wrapper import check_answer\n\n    return check_answer(user_answer, correct_answer, payload=payload)"
        if house_code.count(fallback) != 1:
            raise ValueError("Elective A upper unit 4 Skill scaffold grading fallback changed")
        _write(skill_dir / "__init__.py", house_code.replace(fallback, "    return False"))
        _dump(skill_dir / "component_manifest.json", _render_component_manifest(skill_id=skill, generator_specs=specs))
        _write(output / "skills" / f"{skill}.py", _render_thin_facade_py(**args))
    return sum(len(components) for components in by_skill.values())


def write_manifest_templates(output):
    """Write candidate manifest templates without changing installed Skill wrappers.

    If a Skill already has installed components, the merged template keeps them
    and appends the elective A upper unit 4 components for independent review.
    """
    output = Path(output).resolve()
    if output == ROOT or ROOT / "agent_skills_v3" == output or ROOT / "skills" == output:
        raise ValueError("Manifest templates must not replace installed Skill wrappers")
    unit_only = output / "elective_a1_u04_only"
    count = write_wrappers(unit_only)
    by_skill, _, _, _ = compile_sources()
    summary = {"status": "manifest_template_not_installed", "human_review": "not_approved", "skills": {}}
    for skill, components in by_skill.items():
        candidate_manifest = json.loads(
            (unit_only / "agent_skills_v3" / skill / "component_manifest.json").read_text(encoding="utf-8")
        )
        existing_path = ROOT / "agent_skills_v3" / skill / "component_manifest.json"
        existing = json.loads(existing_path.read_text(encoding="utf-8")) if existing_path.is_file() else None
        preserved = list(existing["components"]) if existing else []
        preserved_ids = {item["component_id"] for item in preserved}
        added = [item for item in candidate_manifest["components"] if item["component_id"] not in preserved_ids]
        if len(added) != len(candidate_manifest["components"]):
            raise ValueError(f"Elective A upper unit 4 component collides with an installed component: {skill}")
        merged = {
            "skill_id": skill,
            "publish_status": "candidate_manifest_template_not_installed",
            "human_review": "not_approved",
            "component_count": len(preserved) + len(added),
            "preserved_component_count": len(preserved),
            "elective_a1_u04_component_count": len(added),
            "preserved_source": existing_path.relative_to(ROOT).as_posix() if existing else None,
            "components": preserved + added,
        }
        _dump(output / "merged" / skill / "component_manifest.json", merged)
        summary["skills"][skill] = {
            "preserved_component_count": len(preserved),
            "elective_a1_u04_component_count": len(added),
            "merged_component_count": len(preserved) + len(added),
            "installed_wrapper_changed": False,
        }
    summary["elective_a1_u04_component_count"] = count
    summary["checker_registration_template"] = {
        "elective_a1_u04_verified_answer_checker": {
            "runtime_available": True,
            "answer_types": ["single_choice", "multi_choice", "multi_part", "short_answer", "table_fill"],
            "equivalence_types": ["elective_a1_u04_verified"],
            "module": DOMAIN_MODULE,
        }
    }
    summary["promoted_capabilities_registry"] = "unchanged"
    _dump(output / "template_summary.json", summary)
    return summary


def write_bundle(output, package_source=None, *, reviewed_commit):
    """Write an unapproved bundle and return the standard preflight result."""
    output = Path(output).resolve()
    if output.exists() or output == ROOT or ROOT in output.parents or any(
            (parent / ".git").exists() for parent in output.parents):
        raise ValueError("Bundle destination must be new and outside any checkout")
    src = Path(package_source or ROOT / "core/domain/promoted" / PACKAGE).resolve()
    if not (src / "domain.py").is_file() or not (src / "verified_source_pins.json").is_file():
        raise ValueError("Release candidate package is incomplete")
    _, operations, smoke_cases, bindings = compile_sources()
    # Production verifies exact package bytes, not normalized content.
    for source_file in sorted(src.rglob("*")):
        if (source_file.is_file() and source_file.suffix in {".py", ".json"}
                and "__pycache__" not in source_file.parts and b"\r\n" in source_file.read_bytes()):
            raise ValueError(f"Use a canonical LF package checkout: {source_file.relative_to(src)}")
    package = output / "package"
    shutil.copytree(src, package, ignore=shutil.ignore_patterns("__pycache__"))
    files = {p.relative_to(package).as_posix(): sha256(p.read_bytes()).hexdigest()
             for p in sorted(package.rglob("*")) if p.is_file()}
    revision = sha256(_encode(files).encode("utf-8")).hexdigest()
    bundle = {
        "schema": BUNDLE_SCHEMA, "proposal_id": PACKAGE, "proposal_revision": revision,
        "review": {"status": "not_approved", "approved_by": "",
                   "approved_revision": "", "reviewed_candidate_commit": reviewed_commit or ""},
        "domain_key": DOMAIN, "package_name": PACKAGE, "package_dir": "package",
        "domain_module": "domain", "entrypoint": "build_source", "files": files,
        "operations": operations, "smoke_cases": smoke_cases, "capabilities": list(operations),
        "skill_bindings": bindings,
    }
    _dump(output / "promotion_bundle.json", bundle)
    return preflight_reviewed_bundle(output)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument("--wrappers", type=Path)
    modes.add_argument("--bundle", type=Path)
    modes.add_argument("--manifest-templates", type=Path)
    parser.add_argument("--package-source", type=Path)
    parser.add_argument("--reviewed-commit")
    options = parser.parse_args()
    if options.wrappers:
        print(f"Generated {write_wrappers(options.wrappers)} reviewed source wrappers")
    elif options.manifest_templates:
        print(json.dumps(write_manifest_templates(options.manifest_templates), ensure_ascii=False))
    else:
        result = write_bundle(options.bundle, options.package_source, reviewed_commit=options.reviewed_commit)
        print(json.dumps({
            "passed": result["passed"],
            "blockers": result["blockers"],
            "bundle_sha256": result["bundle_sha256"],
        }, ensure_ascii=False))

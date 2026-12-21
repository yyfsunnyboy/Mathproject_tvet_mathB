"""Compile reviewed U04 registry metadata and source-component facades.

The candidate fixture is a compilation input only. The published domain
resolves imported rows/assets independently. Nothing here connects to a DB.
"""
from argparse import ArgumentParser
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
import shutil

from agent_domains_candidate.math3a_u04_superposition.binding import COVERAGE, ReviewedBinding
from agent_domains_candidate.math3a_u04_superposition import source_contracts
from core.gencode.reviewed_capability_promotion import (
    BUNDLE_SCHEMA, preflight_reviewed_bundle,
)
from core.gencode.skill_wrapper_compiler import (
    _build_generator_specs, _render_component_manifest, _render_new_house_init_py,
    _render_thin_facade_py,
)
from core.gencode.source_kind_resolver import resolve_source_kind_from_textbook_row
from core.gencode.v3_component_scaffold_builder import build_component_files_from_domain_payload

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = "math3a_u04_superposition"
PACKAGE_IMPORT = f"core.domain.promoted.{PACKAGE}"
DOMAIN_MODULE = f"{PACKAGE_IMPORT}.domain"
CHECKER = "math3a_u04_verified_answer_checker"
DOMAIN = "general_high.math3a_superposition"
SNAPSHOT = ROOT / "instance/u04_verified_source/verified-stage1.json"
SNAPSHOT_SHA256 = "925a380cf3070b822162e2f404bd1229363d911e34d00bff8cc29b1a96699522"


def _encode(data):
    return json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def _write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    normalized = "\n".join(line.rstrip() for line in value.splitlines()).rstrip() + "\n"
    path.write_text(normalized, encoding="utf-8", newline="\n")


def _dump(path, data):
    _write(path, json.dumps(data, ensure_ascii=False, indent=2) + "\n")


def compile_sources():
    reviewed = ReviewedBinding(SNAPSHOT, expected_sha256=SNAPSHOT_SHA256)
    rows = sorted(json.loads(SNAPSHOT.read_bytes())["rows"], key=lambda row: row["source_order"])
    by_id = reviewed.label_keys_by_id()
    if len(rows) != 28 or {row["id"] for row in rows} != set(by_id):
        raise ValueError("Wrong Math3A U04 source IDs")
    workbook = set(source_contracts.WORKSHEET)
    by_skill = defaultdict(list)
    operations = {}
    smoke_cases = defaultdict(list)
    bindings = {}
    for row in rows:
        sid = row["id"]
        skill = row["skill_id"]
        key = by_id[sid]
        operation = COVERAGE["sources"][key]["operation"]
        component = f"src_{sid}"
        payload = reviewed.build_local(key, 0)
        kind = payload["answer_contract"]["answer_type"]
        mode = kind
        source_kind = "test" if key in workbook else resolve_source_kind_from_textbook_row(row)
        meta = {
            "checker_key": CHECKER, "domain_operation": operation, "problem_type_id": operation,
            "equivalence_type": "math3a_u04_verified", "presentation_mode": mode,
            "response_mode": kind, "answer_type": kind,
            "answer_value_type": "choice_label" if kind == "single_choice" else (
                "choice_label_set" if kind == "multi_choice" else
                "structured_parts" if kind == "multi_part" else "expression"
            ),
            "textbook_example_id": sid, "template_slot": operation, "constraints": {"source_id": sid},
            "fixed_domain_key": DOMAIN, "curriculum_profile": "general_high",
            "source_kind": source_kind, "display_order": row["source_order"], "source_order": row["source_order"],
        }
        by_skill[skill].append({
            "component_id": component, "textbook_example_id": sid, "induced_spec_payload": meta,
        })
        spec = operations.setdefault(operation, {
            "handler": "build_source", "payload_adapter": "domain.adapt_source",
            "checker_keys": [CHECKER], "supported_answer_types": [],
            "supported_presentation_modes": [], "provided_capabilities": [operation],
        })
        if kind not in spec["supported_answer_types"]:
            spec["supported_answer_types"].append(kind)
        if mode not in spec["supported_presentation_modes"]:
            spec["supported_presentation_modes"].append(mode)
        for seed in (0, 7):
            smoke_cases[operation].append({"seed": seed, "constraints": {"source_id": sid, "skill_id": skill}})
        binding = bindings.setdefault(skill, {"default_curriculum_profile": "general_high", "allowed_operations": []})
        if operation not in binding["allowed_operations"]:
            binding["allowed_operations"].append(operation)
    if len(operations) != 23 or set(by_skill) != set(COVERAGE["skills"]) or len(bindings) != 2:
        raise ValueError("Math3A U04 coverage changed")
    return by_skill, operations, smoke_cases, bindings


def write_wrappers(output):
    output = Path(output).resolve()
    by_skill, _, _, _ = compile_sources()
    for skill, components in by_skill.items():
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
    from core.domain.promoted.math3a_u04_superposition.domain import grade_verified

    if (question_payload.get("skill_id") != SKILL_ID
            or question_payload.get("textbook_example_id") != TEXTBOOK_EXAMPLE_ID
            or question_payload.get("component_id") != DEFAULT_COMPONENT_ID):
        return False
    try:
        return grade_verified(question_payload, user_answer)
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
            raise ValueError("Unit 4 Skill scaffold grading fallback changed")
        _write(skill_dir / "__init__.py", house_code.replace(fallback, "    return False"))

        _dump(skill_dir / "component_manifest.json", _render_component_manifest(skill_id=skill, generator_specs=specs))
        _write(output / "skills" / f"{skill}.py", _render_thin_facade_py(**args))
    return sum(len(components) for components in by_skill.values())


def write_bundle(output, package_source=None, *, reviewed_commit, approved_by):
    if not reviewed_commit or not approved_by:
        raise ValueError("Bundle requires the project's verified candidate revision and approval record")
    output = Path(output).resolve()
    if output.exists() or output == ROOT or ROOT in output.parents or any(
            (parent / ".git").exists() for parent in output.parents):
        raise ValueError("Bundle destination must be new and outside any checkout")
    src = Path(package_source or ROOT / "core/domain/promoted" / PACKAGE).resolve()
    if not (src / "domain.py").is_file() or not (src / "verified_source_pins.json").is_file():
        raise ValueError("Final promoted package is incomplete")
    _, operations, smoke_cases, bindings = compile_sources()
    package = output / "package"
    shutil.copytree(src, package, ignore=shutil.ignore_patterns("__pycache__"))
    files = {p.relative_to(package).as_posix(): sha256(p.read_bytes()).hexdigest()
             for p in sorted(package.rglob("*")) if p.is_file()}
    revision = sha256(_encode(files).encode("utf-8")).hexdigest()
    bundle = {
        "schema": BUNDLE_SCHEMA, "proposal_id": PACKAGE, "proposal_revision": revision,
        "review": {"status": "human_approved", "approved_by": approved_by,
                   "approved_revision": revision, "reviewed_candidate_commit": reviewed_commit},
        "domain_key": DOMAIN, "package_name": PACKAGE, "package_dir": "package",
        "domain_module": "domain", "entrypoint": "build_source", "files": files,
        "operations": operations, "smoke_cases": smoke_cases, "capabilities": list(operations),
        "skill_bindings": bindings,
    }
    _dump(output / "promotion_bundle.json", bundle)
    result = preflight_reviewed_bundle(output)
    if not result["passed"]:
        raise ValueError(f"Preflight blocked: {result['blockers']}")
    return result["bundle_sha256"]


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument("--wrappers", type=Path)
    modes.add_argument("--bundle", type=Path)
    parser.add_argument("--package-source", type=Path)
    parser.add_argument("--reviewed-commit")
    parser.add_argument("--approved-by")
    options = parser.parse_args()
    if options.wrappers:
        print(f"Generated {write_wrappers(options.wrappers)} reviewed source wrappers")
    else:
        print(f"Preflight passed: {write_bundle(options.bundle, options.package_source, reviewed_commit=options.reviewed_commit, approved_by=options.approved_by)}")

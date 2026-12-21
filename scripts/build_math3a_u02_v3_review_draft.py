"""Compile a non-publishing Math3A U02 review workspace from the verified fixture.

The ignored fixture is only a compiler/QA input. The resulting package loads
fresh TextbookExample rows and digest-checked imported assets at runtime.
"""
from argparse import ArgumentParser
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path

from core.gencode.reviewed_capability_promotion import BUNDLE_SCHEMA, preflight_reviewed_bundle
from core.gencode.skill_wrapper_compiler import (
    _build_generator_specs, _render_new_house_init_py, _render_thin_facade_py, assert_safe_sandbox_root,
)
from core.gencode.source_kind_resolver import resolve_source_kind_from_textbook_row
from core.gencode.v3_component_scaffold_builder import build_component_files_from_domain_payload
from core.math3a_u02_candidate_runtime import SNAPSHOT, SNAPSHOT_SHA256
from scripts.build_math3a_u01_v3_review_draft import _dump, _encode, _package_candidates, _write

PACKAGE = "math3a_u02_trig_graphs"
DISPATCHER = "agent_domains_candidate.gh_math3a_u02_review_dispatch"
SOURCE_PIN_FILENAME = "verified_source_pins.json"
CAPABILITY_CHECKER = "math3a_u02_verified_answer_checker"

# This code is emitted and reviewed, not imported or activated by the compiler.
DOMAIN_CODE = """
import json
from hashlib import sha256
from pathlib import Path

from flask import current_app, has_app_context

from .candidates.gh_math3a_u02_review_dispatch import planned_type
from .candidates.math3a_u02_trig_graphs import checkers, source_contracts

PINS = json.loads(Path(__file__).with_name('verified_source_pins.json').read_text(encoding='utf-8'))


def _resolve_source(sid):
    from models import TextbookExample, db
    if not has_app_context():
        raise ValueError('Math3A U02 source resolution requires an app context')
    if str(sid) not in PINS['sources']:
        raise ValueError('Math3A U02 unknown source')
    row = db.session.get(TextbookExample, sid)
    if row is None or (row.source_curriculum, row.source_volume, row.source_chapter) != (
            PINS['curriculum'], PINS['volume'], PINS['chapter']):
        raise ValueError('Math3A U02 source outside reviewed book and unit')
    return row


def _figure_loader(row):
    from core.question_image_assets import (
        extract_raw_image_assets_from_notes, normalize_question_asset_relpath, parse_notes_dict,
        production_question_asset_relpath,
    )
    from core.textbook_pdf_visual_acceptance import student_asset_is_accepted

    assets = [asset for asset in extract_raw_image_assets_from_notes(row.notes)
              if student_asset_is_accepted(asset, notes=parse_notes_dict(row.notes))]
    root = Path(current_app.root_path).resolve()
    approved = tuple((root / name).resolve() for name in ('static/question_assets', 'uploads/question_assets'))

    def load(sid, index, digest):
        if sid != row.id:
            raise ValueError('Math3A U02 figure source mismatch')
        matches = [asset for asset in assets if asset.get('sha256') == digest]
        if len(matches) != 1:
            raise ValueError('Math3A U02 expected one reviewed figure')
        asset = matches[0]
        for saved in (asset.get('display_path'), asset.get('path')):
            for rel in dict.fromkeys((production_question_asset_relpath(saved), normalize_question_asset_relpath(saved))):
                if not rel:
                    continue
                path = (root / rel).resolve()
                if not any(path.is_relative_to(base) for base in approved):
                    continue
                try:
                    if path.stat().st_size > 16 * 1024 * 1024:
                        continue
                    raw = path.read_bytes()
                except OSError:
                    continue
                if sha256(raw).hexdigest() == digest:
                    return raw
        raise ValueError('Math3A U02 exact reviewed figure missing')

    return load


def build_source(*, seed, domain_operation, constraints):
    sid = constraints.get('source_id')
    if type(sid) is not int or str(sid) not in PINS['sources'] or domain_operation != planned_type(sid):
        raise ValueError('Math3A U02 source-operation mismatch')
    row = _resolve_source(sid)
    if constraints.get('skill_id', row.skill_id) != row.skill_id:
        raise ValueError('Math3A U02 Skill mismatch')
    result = source_contracts.build_verified_row(
        row.to_dict(), 0 if seed is None else seed, pin=PINS['sources'][str(sid)], load_figure=_figure_loader(row))
    result.update(skill_id=row.skill_id, textbook_example_id=sid, component_id=f'src_{sid}',
                  problem_type_id=domain_operation, correct_answer=result['answer'])
    if sid in source_contracts.DRAWING_ORIGINAL:
        result['question_text'] += '\\n\u6559\u6750\u539f\u984c\uff1a\u4f5c\u5716\u4e0d\u81ea\u52d5\u8a55\u5206\uff0c\u53ea\u8a55\u5206\u9031\u671f\u3001\u6700\u5927\u503c\u3001\u6700\u5c0f\u503c\u3002'
        result['fixed_textbook_practice'] = 'graded'
    result['answer_contract']['source_checker'] = result['answer_contract']['checker']
    result['answer_contract']['checker'] = result['answer_contract']['checker_key'] = 'math3a_u02_verified_answer_checker'
    return {'domain_operation': domain_operation, 'payload': result}


def grade_verified(payload, submitted):
    # Receives the server-stored question, never client-supplied contracts.
    contract = payload.get('answer_contract') or {}
    sid = payload.get('textbook_example_id')
    pin = PINS['sources'].get(str(sid))
    if (contract.get('checker_key') != 'math3a_u02_verified_answer_checker'
            or not pin or type(sid) is not int
            or payload.get('skill_id') != pin['skill']
            or payload.get('component_id') != f'src_{sid}'
            or payload.get('problem_type_id') != planned_type(sid)):
        raise ValueError('Math3A U02 rubric provenance mismatch')
    row = _resolve_source(sid)
    if (row.skill_id != pin['skill'] or row.source_description != pin['source_label']
            or sha256(row.problem_text.encode('utf-8')).hexdigest() != pin['stem_sha256']):
        raise ValueError('Math3A U02 reviewed rubric is stale')
    inputs = (str, dict, list, tuple)
    if not isinstance(submitted, inputs) or len(str(submitted)) > 2048:
        return False
    rubric = dict(payload, answer=payload['correct_answer'])
    rubric['answer_contract'] = dict(contract, checker=contract['source_checker'])
    return bool(checkers.grade(rubric, submitted))


def adapt_source(matrix, *, domain_operation, **kwargs):
    if matrix['domain_operation'] != domain_operation:
        raise ValueError('Math3A U02 operation identity changed')
    return matrix['payload']
"""


def compile_draft(output, *, seeds=(0, 7, 17, 29)):
    from agent_domains_candidate import gh_math3a_u02_review_dispatch as dispatch
    from agent_domains_candidate.math3a_u02_trig_graphs.checkers import grade

    output = Path(output).resolve()
    assert_safe_sandbox_root(str(output))
    root = Path(__file__).resolve().parents[1]
    if output.exists() or root in output.parents or any((parent / ".git").exists() for parent in output.parents):
        raise ValueError("Draft destination must be new and outside any checkout")
    snapshot_bytes = SNAPSHOT.read_bytes()
    if sha256(snapshot_bytes).hexdigest() != SNAPSHOT_SHA256:
        raise ValueError("Unexpected Stage 1 fixture")
    snapshot = json.loads(snapshot_bytes)
    profile = dispatch.build_profile()
    if (snapshot["curriculum"], snapshot["volume"], snapshot["chapter"], snapshot["stage1"], len(snapshot["rows"])) != (
            "general", profile["volume"], profile["unit"], "READY", 40):
        raise ValueError("Unexpected Stage 1 scope")

    total_checks = 0
    pins = {}
    operations, bindings, smoke = {}, {}, defaultdict(list)
    inventory, drafts = {}, defaultdict(list)
    for row in snapshot["rows"]:
        sid = row["id"]
        component = f"src_{sid}"
        operation = dispatch.planned_type(sid)
        pin = {**dispatch.PINS["sources"][str(sid)], "stem_sha256": sha256(row["problem_text"].encode()).hexdigest(),
               "figure_sha256": [asset["sha256"] for asset in row["images"]]}
        pins[str(sid)] = pin
        for asset in row["images"]:
            name = asset["file"]
            if Path(name).name != name or sha256((SNAPSHOT.parent / name).read_bytes()).hexdigest() != asset["sha256"]:
                raise ValueError(f"Unverified fixture asset: {sid}")
        checks, metadata = [], None
        for seed in seeds:
            payload = dispatch.build(row, seed)
            if _encode(payload) != _encode(dispatch.build(row, seed)):
                raise ValueError(f"Nondeterministic draft payload {sid}/{seed}")
            correct = payload["answer"]
            if not grade(payload, correct) or grade(payload, "") or grade(payload, "!"):
                raise ValueError(f"Draft grading contract failed {sid}/{seed}")
            total_checks += 1
            ac = payload["answer_contract"]
            main_checker = ac.get("checker_key") or ac.get("checker")
            meta = {
                "checker_key": CAPABILITY_CHECKER, "domain_operation": operation, "problem_type_id": operation,
                "source_checker": main_checker, "equivalence_type": ac.get("equivalence_type", "algebraic_equivalent"),
                "presentation_mode": payload["presentation_mode"], "interaction_type": payload["answer_type"],
                "answer_type": payload["answer_type"], "textbook_example_id": sid, "template_slot": operation,
                "constraints": {"source_id": sid}, "fixed_domain_key": dispatch.DOMAIN,
                "curriculum_profile": "general_high",
            }
            if metadata is not None and meta != metadata:
                raise ValueError(f"Inconsistent draft schema {sid}/{seed}")
            metadata = meta
            checks.append({"seed": seed, "payload_sha256": sha256(_encode(payload).encode()).hexdigest()})
        inventory[str(sid)] = {"checks": checks, "source_visual": pin["figure_sha256"]}
        if sid in dispatch.graphs.DRAWING_ORIGINAL:
            inventory[str(sid)]["status"] = "fixed_original_numeric_parts_only"
        kind = "test" if any(slot["example"] == sid for slot in profile["worksheet"]) else (
            resolve_source_kind_from_textbook_row(row)
        )
        metadata["source_kind"] = kind
        info = operations.setdefault(operation, {"handler": "build_source", "payload_adapter": "domain.adapt_source",
             "checker_keys": [CAPABILITY_CHECKER], "supported_answer_types": [],
             "supported_presentation_modes": [], "provided_capabilities": [operation]})
        for key, field in [("supported_answer_types", "answer_type"), ("supported_presentation_modes", "presentation_mode")]:
            if metadata[field] not in info[key]:
                info[key].append(metadata[field])
        for seed in seeds:
            smoke[operation].append({"seed": seed, "constraints": {"source_id": sid, "skill_id": row["skill_id"]}})
        binding = bindings.setdefault(row["skill_id"], {"default_curriculum_profile": "general_high", "allowed_operations": []})
        if operation not in binding["allowed_operations"]:
            binding["allowed_operations"].append(operation)
        drafts[row["skill_id"]].append({"component_id": component, "textbook_example_id": sid,
                                        "induced_spec_payload": metadata})

    package = output / "package"
    _package_candidates(DISPATCHER, package)
    _write(package / "__init__.py", "")
    _write(package / "domain.py", DOMAIN_CODE)
    _dump(package / SOURCE_PIN_FILENAME, {k: snapshot[k] for k in ("curriculum", "volume", "chapter")} | {"sources": pins})
    _dump(package / "configs/general_high_math3a_u02_pilot_coverage.json", dispatch.PINS)
    _dump(output / "profile_review.json", profile)
    for skill, components in drafts.items():
        for component in components:
            sid = component["textbook_example_id"]
            files = build_component_files_from_domain_payload(
                skill, component["component_id"], component["induced_spec_payload"]["source_kind"],
                {"registered_payload_adapter": True, "fixed_domain_key": dispatch.DOMAIN, "entrypoint": "build_source",
                 "domain_module": f"core.domain.promoted.{PACKAGE}.domain", "default_curriculum_profile": "general_high"},
                component["induced_spec_payload"], textbook_example_id=sid)
            for name, code in files.items():
                _write(output / "wrapper_drafts/agent_skills_v3" / skill / "components" / component["component_id"] / name, code)
        keys, specs = _build_generator_specs(sorted(components, key=lambda item: item["textbook_example_id"]))
        args = {"skill_id": skill, "generator_keys": keys, "generator_specs": specs}
        _write(output / "wrapper_drafts/agent_skills_v3" / skill / "__init__.py", _render_new_house_init_py(**args))
        _write(output / "wrapper_drafts/skills" / f"{skill}.py", _render_thin_facade_py(**args))
    files = {path.relative_to(package).as_posix(): sha256(path.read_bytes()).hexdigest()
             for path in sorted(package.rglob("*")) if path.is_file()}
    revision = sha256(_encode(files).encode()).hexdigest()
    _dump(output / "promotion_bundle.json", {
        "schema": BUNDLE_SCHEMA, "proposal_id": PACKAGE, "proposal_revision": revision,
        "review": {"status": "pending_human_review"}, "domain_key": dispatch.DOMAIN, "package_name": PACKAGE,
        "package_dir": "package", "domain_module": "domain", "entrypoint": "build_source",
        "files": files, "operations": operations, "smoke_cases": smoke, "capabilities": list(operations),
        "skill_bindings": bindings,
    })
    preflight = preflight_reviewed_bundle(output)
    report = {"status": "not_approved_not_published", "sources": len(pins),
              "wrapper_components": sum(map(len, drafts.values())), "fixture_checks": total_checks,
              "live_row_smokes": "not_executed", "approval": None,
              "preflight": {k: preflight[k] for k in ("passed", "blockers", "bundle_sha256")},
              "components": inventory}
    _dump(output / "review_report.json", report)
    return {k: v for k, v in report.items() if k != "components"}


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    print(json.dumps(compile_draft(parser.parse_args().output), ensure_ascii=False, default=str))

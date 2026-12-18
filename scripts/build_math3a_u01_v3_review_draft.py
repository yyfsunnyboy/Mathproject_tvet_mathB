"""Compile an unpublished Math3A U01 V3 review bundle from tested source rows.

Run as python -m scripts.build_math3a_u01_v3_review_draft. This tool never
writes a tracker, registry, application database, or production manifest.
"""
from argparse import ArgumentParser
import ast
from collections import defaultdict
from copy import deepcopy
from hashlib import sha256
from importlib import import_module, util
import json
from pathlib import Path
import re
import shutil
import sys
from tempfile import TemporaryDirectory

from core.gencode.reviewed_capability_promotion import BUNDLE_SCHEMA, preflight_reviewed_bundle
from core.gencode.skill_wrapper_compiler import (
    _build_generator_specs, _render_new_house_init_py, _render_thin_facade_py,
    assert_safe_sandbox_root,
)
from core.gencode.source_kind_resolver import resolve_source_kind_from_textbook_row
from core.gencode.v3_component_scaffold_builder import build_component_files_from_domain_payload

ROOT = Path(__file__).resolve().parents[1]
COVERAGE = ROOT / "configs/general_high_math3a_u01_pilot_coverage.json"
DOMAIN = "general_high.math3a_radian_measure"
PACKAGE = "math3a_u01_radians"
SOURCE_IDS = {str(i) for i in range(2101343, 2101380)}
REQUIRED_EVIDENCE = {"correct_accepted", "wrong_rejected", "missing_rejected"}
DEPENDENCY_ROOT = "agent_domains_candidate"


def _resolve(ref):
    module, sym = ref.split(":", 1)
    target = getattr(import_module(module), sym)
    if not callable(target) or not sym.isidentifier():
        raise ValueError(f"Invalid callback: {ref}")
    return target


def _encode(data):
    return json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)


def _dump(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf8")


def _write(path, code):
    compile(code, str(path), "exec")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(code, encoding="utf8")


def _source_map(rows, ledger):
    source_map = {str(row["id"]): row for row in rows}
    if set(source_map) != SOURCE_IDS or set(ledger["sources"]) != SOURCE_IDS or len(rows) != len(SOURCE_IDS):
        raise ValueError("Expected exactly the 37 distinct Math3A U01 source rows")
    for key, row in source_map.items():
        expected = ledger["sources"][key]
        if (row["source_curriculum"] != "general" or row["source_volume"] != "數學3A"
                or row["source_chapter"] != ledger["chapter"]
                or row["skill_id"] != expected["skill"]
                or row["source_description"] != expected["source_label"]
                or sha256(row["problem_text"].encode()).hexdigest() != expected["stem_sha256"]):
            raise ValueError(f"Untrusted or stale source row: {key}")
    return source_map


def _package_candidates(prefix, output):
    """Copy transitive candidate modules, changing only their package prefix."""
    visited = set()
    def copy(module):
        if module in visited:
            return
        visited.add(module)
        if not module.startswith(DEPENDENCY_ROOT + "."):
            raise ValueError("Dispatcher must live in agent_domains_candidate")
        spec = util.find_spec(module)
        if not spec or not spec.origin or not spec.origin.endswith(".py"):
            raise ValueError(f"No reviewable Python source for {module}")
        text = Path(spec.origin).read_text(encoding="utf-8-sig")
        elements = module.split(".")[1:]
        dest = output.joinpath("candidates", *elements).with_suffix(".py")
        if Path(spec.origin).name == "__init__.py":
            raise ValueError(f"Use an explicit dispatcher module, not a package: {module}")
        for node in ast.walk(ast.parse(text)):
            if isinstance(node, ast.ImportFrom) and node.module:
                if node.module.startswith(DEPENDENCY_ROOT + "."):
                    imported = util.find_spec(node.module)
                    if imported and imported.submodule_search_locations is not None:
                        for item in node.names:
                            copy(node.module + "." + item.name)
                    else:
                        copy(node.module)
                elif node.module == DEPENDENCY_ROOT:
                    for item in node.names:
                        copy(DEPENDENCY_ROOT + "." + item.name)
            if isinstance(node, ast.Import) and any(alias.name.startswith(DEPENDENCY_ROOT) for alias in node.names):
                raise ValueError("Candidate imports must use an explicit from-import")
            if isinstance(node, ast.ImportFrom) and node.level:
                base = module.split(".")[:-node.level]
                if node.module:
                    copy(".".join([*base,node.module]))
                else:
                    for item in node.names:
                        copy(".".join([*base,item.name]))
        dots = "." * len(elements)
        text = re.sub(r"(?m)^(\s*from )agent_domains_candidate(?:\.)?", lambda m:m[1]+dots,text)
        parent = dest.parent
        while parent != output:
            init = parent / "__init__.py"
            if not init.exists():
                _write(init, "")
            parent = parent.parent
        _write(dest,text)
    copy(prefix)


def _payload_metadata(row, q):
    key = row["id"]
    if (q.get("component_id") != f"src_{key}" or str(q.get("textbook_example_id")) != str(key)
            or q.get("skill_id") != row["skill_id"] or not q.get("question_text")
            or not q.get("problem_type_id") or not q.get("answer_contract")):
        raise ValueError(f"Candidate identity or contract missing for {key}")
    contract = q["answer_contract"]
    mode = q.get("presentation_mode", "short_answer")
    answer_type = q.get("answer_type") or contract.get("answer_type")
    checker = contract.get("checker_key") or contract.get("checker")
    if not all(isinstance(v,str) and v and re.fullmatch(r"\w+",v) for v in
               [mode,answer_type,checker,q["problem_type_id"]]):
        raise ValueError(f"Unsupported metadata for {key}")
    return {
        "checker_key":checker, "equivalence_type":contract.get("equivalence_type", "algebraic_equivalent"),
        "presentation_mode":mode, "interaction_type":q.get("interaction_type") or answer_type,
        "answer_type":answer_type, "problem_type_id":q["problem_type_id"],
        "domain_operation":q["problem_type_id"], "textbook_example_id":int(key),
        "template_slot":q["problem_type_id"], "constraints":{"source_id":int(key)},
        "fixed_domain_key":DOMAIN, "curriculum_profile":"general_high",
    }


def compile_draft(rows, *, dispatcher, verifier, output, ledger=None, seeds=(7,17,29)):
    """Verifier(row, payload, seed) must run checks and return all three bools."""
    output = Path(output).resolve()
    assert_safe_sandbox_root(str(output))
    if output.exists() or ROOT in output.parents or any((parent / ".git").exists() for parent in output.parents):
        raise ValueError("Output must be a new directory outside the repository")
    ledger = ledger or json.loads(COVERAGE.read_text(encoding="utf8"))
    source_map = _source_map(rows, ledger)
    source_map = {k: {field: row[field] for field in ("id", "skill_id", "source_curriculum",
                  "source_volume", "source_chapter", "source_description", "problem_text")}
                  for k, row in source_map.items()}
    for row in rows:
        notes = row.get("notes") or {}
        if isinstance(notes,str):
            notes=json.loads(notes)
        source_map[str(row["id"])]["notes"] = {"image_assets": [
            {"sha256": asset["sha256"]} for asset in notes.get("image_assets", [])
            if isinstance(asset,dict) and asset.get("sha256")
        ]}
    if len(set(seeds)) < 3 or not all(type(seed) is int for seed in seeds):
        raise ValueError("Use at least three distinct integer seeds")
    build, verify = _resolve(dispatcher), _resolve(verifier)
    inventory, payloads = {}, {}
    for key,row in source_map.items():
        cases=[]
        base_meta=None
        for seed in seeds:
            first = build(deepcopy(row),seed)
            metadata = _payload_metadata(row,first)
            if base_meta is not None and metadata != base_meta:
                raise ValueError(f"Unstable candidate schema: {key}")
            base_meta = metadata
            encoded = _encode(first)
            if encoded != _encode(build(deepcopy(row),seed)):
                raise ValueError(f"Nondeterministic payload: {key}/{seed}")
            evidence=verify(deepcopy(row),deepcopy(first),seed)
            if not isinstance(evidence,dict) or any(evidence.get(v) is not True for v in REQUIRED_EVIDENCE):
                raise ValueError(f"Failed candidate checks: {key}/{seed}")
            cases.append({"seed":seed,"payload_sha256":sha256(encoded.encode()).hexdigest(),
                          "checks":{k:evidence[k] for k in sorted(REQUIRED_EVIDENCE)}})
            payloads[key,seed]=encoded
        inventory[key]={"status":"draft_tested","cases":cases,"metadata":base_meta}
    output.parent.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory(prefix="math3a-v3-draft-",dir=output.parent) as tmp:
        stage=Path(tmp)/"draft"
        package=stage/"package"
        module, attr=dispatcher.split(":",1)
        _package_candidates(module,package)
        _write(package/"__init__.py","")
        entry_module=module.replace(DEPENDENCY_ROOT+".","candidates.",1)
        _write(package/"domain.py",f"""from copy import deepcopy
import json
from pathlib import Path
from .{entry_module} import {attr} as build, planned_type

_ROWS=json.loads(Path(__file__).with_name('source_rows.json').read_text(encoding='utf8'))

def build_source(*, seed, domain_operation, constraints):
    key=str(constraints.get('source_id',''))
    if key not in _ROWS or domain_operation != planned_type(int(key)):
        raise ValueError('invalid_math3a_source_identity')
    row=_ROWS[key]
    if constraints.get('skill_id',row['skill_id'])!=row['skill_id']:
        raise ValueError('invalid_math3a_skill_identity')
    return {{'domain_operation':domain_operation, 'payload':build(deepcopy(row),0 if seed is None else seed)}}

def adapt_source(matrix, *, domain_operation, **kwargs):
    if matrix.get('domain_operation')!=domain_operation:
        raise ValueError('invalid_math3a_operation_identity')
    return matrix['payload']
""")
        _dump(package/"source_rows.json",source_map)
        _dump(package/"configs"/COVERAGE.name,ledger)
        if hasattr(import_module(module), "build_profile"):
            profile = deepcopy(import_module(module).build_profile())
            profile["status"] = "pending_human_review"
            _dump(stage/"profile_review.json", profile)
        # Import the byte-reviewed package without registering any operation.
        name="_math3a_pending_bundle"
        spec=util.spec_from_file_location(name,package/"__init__.py",submodule_search_locations=[str(package)])
        sys.modules[name]=util.module_from_spec(spec)
        try:
            verifier_module=import_module(name+".domain")
            for (key,seed),encoded in payloads.items():
                kwargs={"domain_operation":inventory[key]["metadata"]["domain_operation"]}
                matrix=verifier_module.build_source(seed=seed,constraints={"source_id":int(key)},**kwargs)
                if _encode(verifier_module.adapt_source(matrix,**kwargs))!=encoded:
                    raise ValueError(f"Bundled payload differs from tested payload: {key}/{seed}")
        finally:
            for mod in tuple(sys.modules):
                if mod==name or mod.startswith(name+"."):
                    del sys.modules[mod]

        draft_rows=defaultdict(list)
        operations, smoke, bindings={}, {}, {}
        for key,row in source_map.items():
            skill=row["skill_id"]
            q=inventory[key]["metadata"]
            op=q["domain_operation"]
            component_id=f"src_{key}"
            kind=resolve_source_kind_from_textbook_row(row)
            # The generic resolver can otherwise classify workbook sources as examples.
            if "exercise" in row["source_description"] and "in_class_practice" not in row["source_description"]:
                kind="test"
            q["source_kind"]=kind
            files=build_component_files_from_domain_payload(skill,component_id,kind,
                    {"registered_payload_adapter":True,"fixed_domain_key":DOMAIN,"entrypoint":"build_source","domain_module":f"core.domain.promoted.{PACKAGE}.domain",
                     "default_curriculum_profile":"general_high"},q,textbook_example_id=int(key))
            for filename,code in files.items():
                _write(stage/"wrapper_drafts"/"agent_skills_v3"/skill/"components"/component_id/filename,code)
            draft_rows[skill].append({"component_id":component_id,"textbook_example_id":int(key),
                                      "induced_spec_payload":q})
            policy=operations.setdefault(op,{"handler":"build_source","payload_adapter":"domain.adapt_source",
                            "checker_keys":[], "supported_answer_types":[],
                            "supported_presentation_modes":[],"provided_capabilities":[op]})
            for field,value in (("checker_keys",q["checker_key"]),("supported_answer_types",q["answer_type"]),
                                ("supported_presentation_modes",q["presentation_mode"])):
                if value not in policy[field]:
                    policy[field].append(value)
            smoke.setdefault(op,[]).extend({"seed":seed,"constraints":{"source_id":int(key),"skill_id":skill}}
                                         for seed in seeds)
            allowed=bindings.setdefault(skill,{"default_curriculum_profile":"general_high","allowed_operations":[]})
            if op not in allowed["allowed_operations"]:
                allowed["allowed_operations"].append(op)
        for skill, components in draft_rows.items():
            keys,specs=_build_generator_specs(sorted(components,key=lambda r:r["textbook_example_id"]))
            local={"skill_id":skill,"generator_keys":keys,"generator_specs":specs}
            _write(stage/"wrapper_drafts"/"agent_skills_v3"/skill/"__init__.py",_render_new_house_init_py(**local))
            _write(stage/"wrapper_drafts"/"skills"/f"{skill}.py",_render_thin_facade_py(**local))
        for cache in list(package.rglob("__pycache__")):
            shutil.rmtree(cache)
        package_files={p.relative_to(package).as_posix():sha256(p.read_bytes()).hexdigest()
                       for p in sorted(package.rglob("*")) if p.is_file()}
        revision=sha256(_encode(package_files).encode()).hexdigest()
        draft_files={p.relative_to(stage).as_posix():sha256(p.read_bytes()).hexdigest()
                     for p in stage.rglob("*") if p.is_file() and package not in p.parents}
        _dump(stage/"draft_inventory.json",{"status":"pending_human_review", "draft_files":draft_files,
               "verifier":verifier,"source_count":len(inventory),"components":inventory})
        _dump(stage/"promotion_bundle.json",{
            "schema":BUNDLE_SCHEMA,"proposal_id":"math3a_u01_radians","proposal_revision":revision,
            "review":{"status":"pending_human_review"},"domain_key":DOMAIN,"package_name":PACKAGE,
            "package_dir":"package","domain_module":"domain","entrypoint":"build_source",
            "files":package_files,"operations":operations,"smoke_cases":smoke,
            "capabilities":list(operations),"skill_bindings":bindings,
        })
        report=preflight_reviewed_bundle(stage,store_path=stage/"empty_review_store.json")
        _dump(stage/"preflight.json",{"passed":report["passed"],"blockers":report["blockers"]})
        other=set(report["blockers"])-{"human_review_not_approved","approved_revision_mismatch"}
        if other:
            raise ValueError("Other preflight blockers: "+", ".join(sorted(other)))
        stage.rename(output)
    return {"sources":len(inventory),"skills":len(draft_rows),"revision":revision}


def verify_native(row, payload, seed):
    """Defensive grading contract tests; curriculum/mathematical QA is separate."""
    from core.checkers.choice_label_checker import check_choice_label
    from core.checkers.exact_multi_choice import exact_choice_set_matches
    from core.checkers.expression_equivalence_checker import check_expression_equivalence_answer
    from core.checkers.multi_part_answer_checker import check_multi_part_answer

    contract = payload["answer_contract"]
    correct = payload["correct_answer"]
    kind = contract["answer_type"]
    if kind == "multi_choice":
        if row["id"] not in (2101346, 2101352):
            raise ValueError("Unreviewed select-all source")
        def grade(value):
            return exact_choice_set_matches(value, correct, payload["choices"])
        wrong = [*correct, correct[0]]
        missing = correct[:-1]
    elif kind in ("single_choice","choice"):
        choices = payload["choices"]
        def grade(value):
            return check_choice_label(value, correct, choices)
        wrong = next(option["label"] for option in choices if option["label"] != correct)
        missing = ""
    elif isinstance(correct,dict):
        def grade(value):
            return check_multi_part_answer(value,correct,answer_contract=contract)["overall_correct"]
        part=next(iter(correct))
        wrong={**correct,part:"abc?"}
        missing={k:v for k,v in correct.items() if k!=part}
    else:
        def grade(value):
            return bool(value) and check_expression_equivalence_answer(value,correct,answer_contract=contract)
        from sympy import sympify
        wrong=str(sympify(correct)+1)
        missing=""
    return dict(correct_accepted=grade(correct), wrong_rejected=not grade(wrong),
                missing_rejected=not grade(missing))


def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("--dispatcher",required=True)
    parser.add_argument("--verifier",default=__spec__.name + ":verify_native")
    parser.add_argument("--source-rows",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    print(compile_draft(json.loads(args.source_rows.read_text(encoding="utf8")),
                        dispatcher=args.dispatcher,verifier=args.verifier,output=args.output))


if __name__=="__main__":
    main()

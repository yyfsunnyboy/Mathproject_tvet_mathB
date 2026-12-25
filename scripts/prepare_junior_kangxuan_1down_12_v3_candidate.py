"""Build a pending reviewed_capability_bundle.v1 for Kangxuan 1-down 1-2 without textbook data or approval.

All twenty-six formal parents are bundled as staged normal practice; no source fallback entry exists.
"""
from pathlib import Path
import hashlib
import json
import argparse
from core import junior_kangxuan_1down_12_candidate as domain
from core.gencode.reviewed_capability_promotion import preflight_reviewed_bundle


def prepare(output):
    output = Path(output)
    package = output / "package"
    package.mkdir(parents=True, exist_ok=False)
    (package / "__init__.py").write_bytes(b'"""Kangxuan 1-down 1-2 variant capability."""\n')
    (package / "domain.py").write_bytes(Path(domain.__file__).read_bytes())
    hashes = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in package.iterdir()}
    ops = {k: {"handler": "build", "validator": "validate", "payload_adapter": "domain.adapt",
               "checker_keys": ["multi_part_answer_checker"], "supported_answer_types": ["multi_part"],
               "supported_presentation_modes": ["multiple_inputs"]}
           for k in domain.OPERATIONS}
    bindings = {sk: {"default_curriculum_profile": "junior_high",
                     "allowed_operations": [k for k, i in domain.OPERATIONS.items() if domain.skill_for(i) == sk]}
                for sk in domain.SKILLS}
    bundle = dict(schema="reviewed_capability_bundle.v1", proposal_id="junior_kangxuan_1down_12_review",
                  proposal_revision=hashes["domain.py"], review=dict(status="pending", approved_by="", approved_revision=""),
                  domain_key=domain.DOMAIN_KEY, package_name="junior_kangxuan_1down_12_system_solving",
                  package_dir="package", files=hashes, domain_module="domain", entrypoint="build",
                  capabilities=list(ops), operations=ops,
                  smoke_cases={k: [{"seed": 3}, {"seed": 17}] for k in ops}, skill_bindings=bindings)
    (output / "promotion_bundle.json").write_text(json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf8")
    return preflight_reviewed_bundle(output)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("output", type=Path)
    proof = prepare(p.parse_args().output)
    print(json.dumps({k: proof[k] for k in ("passed", "blockers", "bundle_sha256")}))

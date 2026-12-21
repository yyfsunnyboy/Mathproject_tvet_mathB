"""Compile a non-publishing Math3A U03 review draft from the verified fixture.

The fixture stays local and is ignored by Git. This script does not promote,
publish, or enable the formal runtime. Output must be a new directory outside
the checkout.
"""
from argparse import ArgumentParser
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path

from agent_domains_candidate import gh_math3a_u03_review_dispatch as dispatch
from agent_domains_candidate.math3a_u03_angle_formulas import checkers
from agent_domains_candidate.math3a_u03_angle_formulas.source_contracts import SNAPSHOT, SNAPSHOT_SHA256


def compile_draft(output, *, seeds=(0, 1, 2, 3, 7)):
    output = Path(output).resolve()
    root = Path(__file__).resolve().parents[1]
    if output.exists() or output == root or root in output.parents:
        raise ValueError("Draft destination must be new and outside the checkout")
    raw = SNAPSHOT.read_bytes()
    if sha256(raw).hexdigest() != SNAPSHOT_SHA256:
        raise ValueError("Unexpected Stage 1 fixture")
    snapshot = json.loads(raw)
    if (snapshot["curriculum"], snapshot["volume"], snapshot["chapter"], len(snapshot["rows"])) != (
        "general", "數學3A", "單元3 三角的和差角公式", 43
    ):
        raise ValueError("Unexpected Stage 1 scope")
    output.mkdir(parents=True)
    inventory = {}
    checks = 0
    figures = 0
    for row in snapshot["rows"]:
        sid = row["id"]
        for asset in row["images"]:
            path = SNAPSHOT.parent / asset["file"]
            if sha256(path.read_bytes()).hexdigest() != asset["sha256"]:
                raise ValueError(f"Unverified fixture asset: {sid}")
            figures += 1
        item_checks = []
        for seed in seeds:
            payload = dispatch.build(row, seed)
            again = dispatch.build(row, seed)
            if json.dumps(payload, sort_keys=True, ensure_ascii=False) != json.dumps(again, sort_keys=True, ensure_ascii=False):
                raise ValueError(f"Nondeterministic draft payload {sid}/{seed}")
            if not checkers.grade(payload, payload["answer"]):
                raise ValueError(f"Draft grading contract failed {sid}/{seed}")
            if checkers.grade(payload, "") or checkers.grade(payload, "!"):
                raise ValueError(f"Draft accepted an invalid answer {sid}/{seed}")
            checks += 1
            item_checks.append({"seed": seed, "problem_type_id": payload["problem_type_id"],
                                "generator_mode": payload["generator_mode"]})
        inventory[str(sid)] = {
            "source_label": row["source_label"],
            "component_id": f"src_{sid}",
            "operation": dispatch.planned_type(sid),
            "checks": item_checks,
            "figure_sha256": [asset["sha256"] for asset in row["images"]],
        }
        if sid in dispatch.formulas.ORIGINAL_FIGURE:
            inventory[str(sid)]["status"] = "original_figure_exception_graded"
    profile = dispatch.build_profile()
    (output / "profile_review.json").write_text(json.dumps(profile, ensure_ascii=False, indent=2), encoding="utf-8")
    (output / "coverage.json").write_text(json.dumps(dispatch.PINS, ensure_ascii=False, indent=2), encoding="utf-8")
    report = {
        "status": "not_approved_not_published",
        "runtime_enabled": False,
        "sources": len(inventory),
        "figures": figures,
        "fixture_checks": checks,
        "approval": None,
        "components": inventory,
    }
    (output / "review_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    return {k: v for k, v in report.items() if k != "components"}


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    print(json.dumps(compile_draft(parser.parse_args().output), ensure_ascii=False))

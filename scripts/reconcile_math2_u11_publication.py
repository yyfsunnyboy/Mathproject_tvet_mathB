"""Read-only U11 evidence reconciliation; emits manifests, never writes the checkout or database."""
from __future__ import annotations

import argparse
from collections import Counter
from hashlib import sha256
from importlib import import_module
import json
from pathlib import Path
import sqlite3

from flask import Flask

from core.gencode.reviewed_capability_promotion import preflight_reviewed_bundle
from core.gencode.services.gencode_status_query_service import build_admin_examples_gencode_status_map
from core.general_high_practice_policy import general_high_stage_routes
from models import db

ROOT = Path(__file__).resolve().parents[1]
DOMAIN = "general_high.trigonometry_generalized_angles"
REF = 2101248
EXAMPLES = set(range(2101246, 2101294))
SKILLS = {
    "gh_GeneralizedAngle": 10,
    "gh_TrigonometricRatiosOfGeneralizedAngles": 24,
    "gh_ConversionFormulasForTrigonometricRatios": 7,
    "gh_ConversionBetweenRectangularAndPolarCoordinates": 6,
}
SEEDS = (3, 17)


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def manifest_candidate(path, skill, pairs):
    manifest = read(path)
    rows = manifest["components"]
    expected = {example: f"src_{example}" for example in pairs}
    actual = {int(r["textbook_example_id"]): str(r["component_id"]) for r in rows}
    require(manifest["skill_id"] == skill, f"manifest owner mismatch: {skill}")
    require(len(rows) == len(expected) == manifest["component_count"], f"manifest count mismatch: {skill}")
    require(actual == expected and all(r["status"] == "verified" for r in rows), f"manifest evidence mismatch: {skill}")
    require(all((path.parent / "components" / v / "generate.py").is_file() for v in expected.values()), f"missing U11 wrapper: {skill}")
    require(manifest["publish_status"] in ("candidate_only", "package_ready"), f"unexpected state: {skill}")
    return dict(manifest, publish_status="package_ready")


def approval_is_exact(preflight, entry, package):
    bundle = preflight["bundle"]
    return (
        preflight["passed"] and bundle["domain_key"] == DOMAIN
        and entry["bundle_sha256"] == preflight["bundle_sha256"]
        and entry["proposal_revision"] == bundle["proposal_revision"]
        and entry["approved_by"] == bundle["review"]["approved_by"]
        and entry["package_name"] == bundle["package_name"]
        and entry["package_files"] == bundle["files"]
        and set(entry["skill_bindings"]) == set(SKILLS)
        and all(sha256((package / name).read_bytes()).hexdigest() == digest for name, digest in bundle["files"].items())
    )


def collect(source, bundle_dir):
    uri = source.resolve().as_uri() + "?mode=ro&immutable=1"
    app = Flask(__name__)
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///" + uri + "&uri=true"
    db.init_app(app)
    source_rows = []
    with sqlite3.connect(uri, uri=True) as conn:
        source_rows = conn.execute("SELECT id, skill_id FROM textbook_examples WHERE id BETWEEN 2101246 AND 2101293").fetchall()
        require({row[0] for row in source_rows} == EXAMPLES, "U11 source IDs mismatch")
        before = build_admin_examples_gencode_status_map(conn, source_rows)
        tracker_count = conn.execute("SELECT COUNT(*) FROM gencode_component_tracker WHERE textbook_example_id BETWEEN 2101246 AND 2101293").fetchone()[0]
    config = read(ROOT / "configs/general_high_math2_late_staged.json")
    unit = next(u for u in config["units"] if set(u["skills"]) == set(SKILLS))
    require(any(r["example"] == REF and r["active"] is False and r["operation"] == "terminal_ray_draw_original" for r in unit["reference_only"]), "U11 retained original missing")
    manifests = {}
    with app.test_request_context():
        for skill, count in SKILLS.items():
            expected = {example for example, owner in source_rows if example != REF and owner == skill}
            require(len(expected) == count, f"U11 source owner mismatch: {skill}")
            manifest_path = ROOT / "agent_skills_v3" / skill / "component_manifest.json"
            manifests[skill] = manifest_candidate(manifest_path, skill, expected)
            routes = general_high_stage_routes(skill)
            facade = import_module("skills." + skill)
            actual = {component for _, components in routes.values() for component in components}
            require(actual == {f"src_{e}" for e in expected}, f"stage publication mismatch: {skill}")
            for component in sorted(actual):
                for seed in SEEDS:
                    data = facade.generate(seed=seed, component_id=component)
                    require(data.get("question_text") and data.get("correct_answer") is not None, f"empty payload: {component}/{seed}")
                    if component == "src_2101247":
                        require("√2" in data["question_text"] and "sqrt" not in data["question_text"], "robot display regression")
    preflight = preflight_reviewed_bundle(bundle_dir)
    entry = read(ROOT / "configs/gencode_promoted_capabilities.json")["domains"][DOMAIN]
    package = ROOT / "core/domain/promoted" / entry["package_name"]
    return {
        "approved_exact": approval_is_exact(preflight, entry, package),
        "preflight_blockers": preflight["blockers"],
        "bundle_sha256": preflight["bundle_sha256"],
        "status_keys": dict(Counter(r["teacher_status"]["status_key"] for r in before.values())),
        "tracker_count": tracker_count,
        "staged_seeded_payloads": sum(SKILLS.values()) * len(SEEDS),
        "retained_original": REF,
    }, manifests


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source", type=Path, help="immutable SQLite source (read only)")
    p.add_argument("bundle", type=Path)
    p.add_argument("--output", type=Path, help="new external directory for candidate replacement manifests")
    args = p.parse_args()
    evidence, manifests = collect(args.source, args.bundle)
    print(json.dumps(evidence, ensure_ascii=False, indent=2))
    if args.output:
        require(evidence["approved_exact"], "exact promotion has not been approved and installed; no manifests emitted")
        require(not args.output.resolve().is_relative_to(ROOT), "output may not be inside the checkout")
        args.output.mkdir(parents=True, exist_ok=False)
        for skill, payload in manifests.items():
            directory = args.output / skill
            directory.mkdir()
            (directory / "component_manifest.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()

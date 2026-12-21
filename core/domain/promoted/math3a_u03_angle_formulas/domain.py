"""Pinned Unit 03 DB-backed generation and grading."""
import json
from hashlib import sha256
from pathlib import Path

from flask import current_app, has_app_context

from .candidates import checkers, source_contracts
from core.question_image_assets import (
    extract_raw_image_assets_from_notes,
    normalize_question_asset_relpath,
    parse_notes_dict,
    production_question_asset_relpath,
)
from core.textbook_pdf_visual_acceptance import student_asset_is_accepted

CHECKER = "math3a_u03_verified_answer_checker"
PINS = json.loads(Path(__file__).with_name("verified_source_pins.json").read_text(encoding="utf8"))
MAX_PNG_BYTES = 16 * 1024 * 1024


def planned_type(source_id):
    if type(source_id) is not int or str(source_id) not in PINS["sources"]:
        raise ValueError("Math3A U03 unknown source")
    return PINS["sources"][str(source_id)]["operation"]


def _resolve_source(sid):
    from models import TextbookExample, db

    if not has_app_context():
        raise ValueError("Math3A U03 source resolution requires an app context")
    pin = PINS["sources"][str(sid)]
    row = db.session.get(TextbookExample, sid)
    if row is None or (row.source_curriculum, row.source_volume, row.source_chapter, row.source_section) != (
            PINS["curriculum"], PINS["volume"], PINS["chapter"], PINS["section"]):
        raise ValueError("Math3A U03 source outside reviewed book and unit")
    source = row.to_dict()
    notes = parse_notes_dict(row.notes)
    anchor = notes.get("question_anchor")
    if not isinstance(anchor, dict):
        raise ValueError("Math3A U03 source anchor unavailable")
    source_contracts.validate_verified_row(source, pin=pin, anchor=anchor)
    assets = [asset for asset in extract_raw_image_assets_from_notes(row.notes)
              if student_asset_is_accepted(asset, notes=notes)]
    digests = [asset.get("sha256") for asset in assets]
    if (len(digests) != len(pin["figure_sha256"])
            or any(digests.count(digest) != 1 for digest in pin["figure_sha256"])):
        raise ValueError("Math3A U03 accepted figure bindings changed")
    return source, pin, anchor, dict(zip(digests, assets))


def _figure_loader(pin, assets):
    root = Path(current_app.root_path).resolve()
    approved = tuple(base for name in ("static/question_assets", "uploads/question_assets")
                     if (base := (root / name).resolve()).is_relative_to(root))

    def load(sid, index, digest):
        digests = pin["figure_sha256"]
        if (sid != pin["id"] or type(index) is not int or not 0 <= index < len(digests)
                or digest != digests[index]):
            raise ValueError("Math3A U03 figure source mismatch")
        asset = assets[digest]
        for saved in (asset.get("display_path"), asset.get("path")):
            for rel in dict.fromkeys((production_question_asset_relpath(saved), normalize_question_asset_relpath(saved))):
                if not rel:
                    continue
                path = (root / rel).resolve()
                if not any(path.is_relative_to(base) for base in approved):
                    continue
                try:
                    with path.open("rb") as stream:
                        raw = stream.read(MAX_PNG_BYTES + 1)
                except OSError:
                    continue
                if len(raw) <= MAX_PNG_BYTES and sha256(raw).hexdigest() == digest:
                    return raw
        raise ValueError("Math3A U03 exact reviewed figure missing")

    return load


def build_source(*, seed, domain_operation, constraints):
    sid = constraints.get("source_id")
    if domain_operation != planned_type(sid):
        raise ValueError("Math3A U03 source-operation mismatch")
    source, pin, anchor, assets = _resolve_source(sid)
    if constraints.get("skill_id", pin["skill"]) != pin["skill"]:
        raise ValueError("Math3A U03 Skill mismatch")
    result = source_contracts.build_verified_row(
        source, seed, pin=pin, anchor=anchor, load_figure=_figure_loader(pin, assets))
    result.update(skill_id=pin["skill"], textbook_example_id=sid, component_id=f"src_{sid}",
                  problem_type_id=domain_operation, correct_answer=result["answer"])
    contract = result["answer_contract"]
    contract["source_checker"] = contract["checker"]
    contract["checker"] = contract["checker_key"] = CHECKER
    return {"domain_operation": domain_operation, "payload": result}


def adapt_source(matrix, *, domain_operation, **kwargs):
    if matrix["domain_operation"] != domain_operation:
        raise ValueError("Math3A U03 operation identity changed")
    return matrix["payload"]


def grade_verified(payload, submitted):
    """Grade only a server-stored question while its reviewed source is current."""
    contract = payload.get("answer_contract") or {}
    sid = payload.get("textbook_example_id")
    pin = PINS["sources"].get(str(sid))
    if (contract.get("checker") != CHECKER or contract.get("checker_key") != CHECKER
            or not pin or type(sid) is not int or payload.get("skill_id") != pin["skill"]
            or payload.get("component_id") != f"src_{sid}"
            or payload.get("problem_type_id") != planned_type(sid)):
        raise ValueError("Math3A U03 rubric provenance mismatch")
    _resolve_source(sid)
    if not isinstance(submitted, (str, dict, list, tuple)) or len(str(submitted)) > 2048:
        return False
    rubric = dict(payload, answer=payload["correct_answer"])
    rubric["answer_contract"] = dict(contract, checker=contract["source_checker"])
    return bool(checkers.grade(rubric, submitted))

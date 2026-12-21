"""Pinned Unit 05 DB-backed generation and grading."""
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

CHECKER = "math3a_u05_verified_answer_checker"
PINS = json.loads(Path(__file__).with_name("verified_source_pins.json").read_text(encoding="utf8"))
MAX_PNG_BYTES = 16 * 1024 * 1024


def planned_type(source_id):
    if type(source_id) is not int or str(source_id) not in PINS["sources"]:
        raise ValueError("Math3A U05 unknown source")
    pin=PINS["sources"][str(source_id)]
    if pin["manual"]:
        raise ValueError("Math3A U05 manual original has no scoring operation")
    return pin["operation"]


def _resolve_source(sid):
    from models import TextbookExample, db

    if not has_app_context():
        raise ValueError("Math3A U05 source resolution requires an app context")
    pin = PINS["sources"][str(sid)]
    row = db.session.get(TextbookExample, sid)
    if row is None or (row.source_curriculum, row.source_volume, row.source_chapter, row.source_section) != (
            PINS["curriculum"], PINS["volume"], PINS["chapter"], PINS["section"]):
        raise ValueError("Math3A U05 source outside reviewed book and unit")
    source = row.to_dict()
    notes = parse_notes_dict(row.notes)
    anchor = notes.get("question_anchor")
    if not isinstance(anchor, dict):
        raise ValueError("Math3A U05 source anchor unavailable")
    if (source.get("id")!=pin["id"] or source.get("skill_id")!=pin["skill"]
            or source.get("source_description")!=pin["source_description"]
            or source.get("problem_type")!=pin["problem_type"]
            or anchor.get("anchor_id")!=pin["anchor_id"] or anchor.get("source_order")!=pin["source_order"]
            or sha256(source["problem_text"].encode("utf8")).hexdigest()!=pin["stem_sha256"]
            or sha256((source["detailed_solution"] or "").encode("utf8")).hexdigest()!=pin["solution_sha256"]):
        raise ValueError("Math3A U05 reviewed source identity changed")
    assets = [asset for asset in extract_raw_image_assets_from_notes(row.notes)
              if student_asset_is_accepted(asset, notes=notes)]
    digests = [asset.get("sha256") for asset in assets]
    if (len(digests) != len(pin["figure_sha256"])
            or any(digests.count(digest) != 1 for digest in pin["figure_sha256"])):
        raise ValueError("Math3A U05 accepted figure bindings changed")
    return source, pin, anchor, dict(zip(digests, assets))


def _figure_loader(pin, assets):
    root = Path(current_app.root_path).resolve()
    approved = tuple(base for name in ("static/question_assets", "uploads/question_assets")
                     if (base := (root / name).resolve()).is_relative_to(root))

    def load(sid, index, digest):
        digests = pin["figure_sha256"]
        if (sid != pin["id"] or type(index) is not int or not 0 <= index < len(digests)
                or digest != digests[index]):
            raise ValueError("Math3A U05 figure source mismatch")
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
        raise ValueError("Math3A U05 exact reviewed figure missing")

    return load


def build_source(*, seed, domain_operation, constraints):
    sid = constraints.get("source_id")
    if domain_operation != planned_type(sid):
        raise ValueError("Math3A U05 source-operation mismatch")
    source, pin, anchor, assets = _resolve_source(sid)
    if constraints.get("skill_id", pin["skill"]) != pin["skill"]:
        raise ValueError("Math3A U05 Skill mismatch")
    key=pin["source_builder_key"]
    load=_figure_loader(pin,assets)
    row={"local_key":key,"skill_id":pin["skill"],"problem_text":source["problem_text"],
         "figure_sha256":next(iter(pin["figure_sha256"]),None)}
    result=source_contracts.build(key,0 if seed is None else seed,reviewed_source=row,
                                  figure_loader=lambda _,digest: load(sid,0,digest))
    result=source_contracts.apply_student_fields(result,key)
    result.update(source_kind="gencode_promoted",publication_status="released",runtime_enabled=True,
                  graded=True,reuse_textbook_image=False)
    result["answer_type"]=result["answer_contract"]["answer_type"]
    result["presentation_mode"]=result["answer_type"]
    result.update(skill_id=pin["skill"], textbook_example_id=sid, component_id=f"src_{sid}",
                  problem_type_id=domain_operation, correct_answer=result["answer"])
    contract = result["answer_contract"]
    contract["source_checker"] = "math3a_u05_exact_source_contract"
    contract["checker"] = contract["checker_key"] = CHECKER
    return {"domain_operation": domain_operation, "payload": result}


def adapt_source(matrix, *, domain_operation, **kwargs):
    if matrix["domain_operation"] != domain_operation:
        raise ValueError("Math3A U05 operation identity changed")
    return matrix["payload"]


def grade_verified_details(payload, submitted):
    """Grade only a server-stored question while its reviewed source is current."""
    contract = payload.get("answer_contract") or {}
    sid = payload.get("textbook_example_id")
    pin = PINS["sources"].get(str(sid))
    if (contract.get("checker") != CHECKER or contract.get("checker_key") != CHECKER
            or not pin or type(sid) is not int or payload.get("skill_id") != pin["skill"]
            or payload.get("component_id") != f"src_{sid}"
            or payload.get("problem_type_id") != planned_type(sid)):
        raise ValueError("Math3A U05 rubric provenance mismatch")
    _resolve_source(sid)
    if contract.get("source_checker") != "math3a_u05_exact_source_contract":
        raise ValueError("Math3A U05 rubric checker changed")
    if not isinstance(submitted, (str, dict, list, tuple)) or len(str(submitted)) > 2048:
        return False, []
    rubric = dict(payload, answer=payload["correct_answer"])
    rubric["answer_contract"] = dict(contract, checker=contract["source_checker"])
    return checkers.grade_details(rubric, submitted)


def grade_verified(payload,submitted):
    return grade_verified_details(payload,submitted)[0]

"""Pinned Math4A unit 3 generation and grading from formally imported textbook rows."""
import json
from base64 import b64encode
from hashlib import sha256
from pathlib import Path

from flask import current_app, has_app_context

from core.question_image_assets import (
    extract_raw_image_assets_from_notes,
    normalize_question_asset_relpath,
    parse_notes_dict,
    production_question_asset_relpath,
    question_asset_public_url,
)
from core.textbook_pdf_visual_acceptance import student_asset_is_accepted

CHECKER = "math4a_u03_verified_answer_checker"
SOURCE_CHECKER = "math4a_u03_source_contract"
PINS = json.loads(Path(__file__).with_name("verified_source_pins.json").read_text(encoding="utf8"))
MAX_PNG_BYTES = 16 * 1024 * 1024


def planned_type(source_id):
    if type(source_id) is not int or str(source_id) not in PINS["sources"]:
        raise ValueError("Math4A unit 3 unknown source")
    return PINS["sources"][str(source_id)]["operation"]


def _resolve_source(sid):
    from models import TextbookExample, db

    if not has_app_context():
        raise ValueError("Math4A unit 3 source resolution requires an app context")
    if type(sid) is not int or str(sid) not in PINS["sources"]:
        raise ValueError("Math4A unit 3 unknown source")
    pin = PINS["sources"][str(sid)]
    row = db.session.get(TextbookExample, sid)
    if row is None or (row.source_curriculum, row.source_volume, row.source_chapter, row.source_section) != (
            PINS["curriculum"], PINS["volume"], PINS["chapter"], PINS["section"]):
        raise ValueError("Math4A unit 3 source outside reviewed book and unit")
    source = row.to_dict()
    notes = parse_notes_dict(row.notes)
    anchor = notes.get("question_anchor")
    if not isinstance(anchor, dict):
        raise ValueError("Math4A unit 3 source anchor unavailable")
    if (source.get("id") != pin["id"] or source.get("skill_id") != pin["skill"]
            or source.get("source_description") != pin["source_description"]
            or source.get("problem_type") != pin["problem_type"]
            or anchor.get("anchor_id") != pin["anchor_id"] or anchor.get("source_order") != pin["source_order"]
            or sha256((source.get("problem_text") or "").encode("utf8")).hexdigest() != pin["stem_sha256"]
            or sha256((source.get("detailed_solution") or "").encode("utf8")).hexdigest() != pin["solution_sha256"]):
        raise ValueError("Math4A unit 3 reviewed source identity changed")
    assets = [asset for asset in extract_raw_image_assets_from_notes(row.notes)
              if student_asset_is_accepted(asset, notes=notes)]
    if len(assets) != len(pin["figure_sha256"]):
        raise ValueError("Math4A unit 3 accepted figure bindings changed")
    return source, pin, anchor, assets


def _read_asset(asset, digest):
    root = Path(current_app.root_path).resolve()
    approved = tuple(base for name in ("static/question_assets", "uploads/question_assets")
                     if (base := (root / name).resolve()).is_relative_to(root))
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
            if len(raw) <= MAX_PNG_BYTES and raw.startswith(b"\x89PNG\r\n\x1a\n") and sha256(raw).hexdigest() == digest:
                route = question_asset_public_url(rel, root_path=str(root))
                return raw, route or ("/" + rel)
    raise ValueError("Math4A unit 3 exact reviewed figure missing")


def _load_figures(pin, assets):
    loaded = []
    for asset, digest in zip(assets, pin["figure_sha256"], strict=True):
        if asset.get("sha256") not in (None, "", digest):
            raise ValueError("Math4A unit 3 figure metadata hash changed")
        raw, route = _read_asset(asset, digest)
        loaded.append((digest, raw, route))
    return loaded


def build_local_source(source, pin, seed, figures):
    from .candidates import source_contracts

    key = pin["builder_key"]
    by_digest = {digest: raw for digest, raw, _route in figures}
    reviewed = dict(
        source,
        local_key=key,
        skill_id=pin["skill"],
        source_label=pin["source_label"],
        source_order=pin["source_order"], source_section=PINS["section"],
        images=[{"file": digest, "sha256": digest} for digest in pin["figure_sha256"]],
    )
    result = source_contracts.build(
        key, 0 if seed is None else seed, reviewed_source=reviewed,
        figure_loader=lambda _name, digest: by_digest[digest],
    )
    if (key not in source_contracts.ORDER
            or source_contracts.ORDER[pin["source_order"] - 1] != key
            or result.get("source_label") != pin["source_label"]
            or result.get("candidate_source_key") != key
            or result.get("skill_id") != pin["skill"]):
        raise ValueError("Math4A unit 3 generated source ownership changed")
    sid = pin["id"]
    result.update(
        source_order=pin["source_order"], stage=pin["stage"], operation=pin["operation"],
        skill_id=pin["skill"], textbook_example_id=sid, component_id=f"src_{sid}",
        problem_type_id=pin["operation"], source_anchor_id=pin["anchor_id"],
    )
    # Imported answer cells are empty. Grading uses the reviewed oracle in the contract.
    result["correct_answer"] = result["answer"]
    if key != "pr10" and not result["correct_answer"]:
        raise ValueError("Math4A unit 3 reviewed oracle answer missing")
    generated_variant = any(item.get("origin") == "generated_variant" for item in result.get("figure_media") or [])
    if figures and not generated_variant:
        media = []
        for index, ((digest, raw, route), item) in enumerate(zip(figures, result["figure_media"], strict=True), 1):
            if sha256(raw).hexdigest() != digest:
                raise ValueError("Math4A unit 3 figure bytes changed")
            media.append({
                "url": "data:image/png;base64," + b64encode(raw).decode("ascii"),
                "alt": item.get("alt") or f"教材原圖 {index}",
                "origin": "reviewed_source",
                "sha256": digest,
                "asset_url": route,
            })
        result["figure_media"] = media
        result["image_base64"] = media[0]["url"]
    if pin["self_study"]:
        result.update(practice_stage="self_study", records_skill_mastery=False, graded=False, auto_graded=False)
    contract = result["answer_contract"]
    contract["source_checker"] = SOURCE_CHECKER
    contract["checker"] = contract["checker_key"] = CHECKER
    return result


def build_source(*, seed, domain_operation, constraints):
    sid = constraints.get("source_id")
    if type(sid) is not int or domain_operation != planned_type(sid):
        raise ValueError("Math4A unit 3 source-operation mismatch")
    source, pin, _anchor, assets = _resolve_source(sid)
    if constraints.get("skill_id", pin["skill"]) != pin["skill"]:
        raise ValueError("Math4A unit 3 Skill mismatch")
    result = build_local_source(source, pin, seed, _load_figures(pin, assets))
    result.update(
        source_kind="gencode_promoted",
        publication_status="review_candidate_not_released",
        reuse_textbook_image=False,
    )
    return {"domain_operation": domain_operation, "payload": result}


def adapt_source(matrix, *, domain_operation, **kwargs):
    if matrix["domain_operation"] != domain_operation:
        raise ValueError("Math4A unit 3 operation identity changed")
    return matrix["payload"]


def grade_verified_details(payload, submitted):
    """Grade only a server-stored question while its reviewed source is current."""
    from .candidates import checkers

    contract = payload.get("answer_contract") or {}
    sid = payload.get("textbook_example_id")
    pin = PINS["sources"].get(str(sid))
    if (contract.get("checker") != CHECKER or contract.get("checker_key") != CHECKER
            or not pin or type(sid) is not int or payload.get("skill_id") != pin["skill"]
            or payload.get("component_id") != f"src_{sid}"
            or payload.get("problem_type_id") != pin["operation"]):
        raise ValueError("Math4A unit 3 rubric provenance mismatch")
    _source, _pin, _anchor, assets = _resolve_source(sid)
    _load_figures(pin, assets)
    if contract.get("source_checker") != SOURCE_CHECKER:
        raise ValueError("Math4A unit 3 rubric checker changed")
    if pin["self_study"] or payload.get("graded") is False:
        return None, []
    if not isinstance(submitted, (str, dict, list, tuple)) or len(str(submitted)) > 2048:
        return False, []
    rubric = dict(payload, answer=payload["correct_answer"])
    rubric["answer_contract"] = dict(contract, checker=SOURCE_CHECKER, checker_key=SOURCE_CHECKER)
    return checkers.grade_details(rubric, submitted)


def grade_verified(payload, submitted):
    return grade_verified_details(payload, submitted)[0]

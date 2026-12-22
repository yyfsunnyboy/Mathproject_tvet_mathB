"""Pinned candidate generation for elective mathematics A lower unit 5.

The package remains a review candidate. It does not record human approval and
does not publish questions to students.

Source identity is pinned by anchor_id together with content hashes. The stored
IDs belong to the isolated U4 database. After a formal import, formal IDs and
hashes must be rechecked by anchor_id and the formal bundle rebuilt.
"""
from base64 import b64encode
from hashlib import sha256
import json
from pathlib import Path

CHECKER = "elective_a2_u05_verified_answer_checker"
SOURCE_CHECKER = "elective_a2_u05_source_contract"
PACKAGE = Path(__file__).resolve().parent
PINS = json.loads((PACKAGE / "verified_source_pins.json").read_text(encoding="utf-8"))


def _snapshot():
    path = PACKAGE / "verified-stage1.json"
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != PINS["stage1_snapshot_sha256"]:
        raise ValueError("Elective A lower unit 5 snapshot hash changed")
    snapshot = json.loads(raw.decode("utf-8"))
    if (
        snapshot["curriculum"] != PINS["curriculum"]
        or snapshot["volume"] != PINS["volume"]
        or snapshot["chapter"] != PINS["chapter"]
        or snapshot["publisher"] != PINS["publisher_key"]
        or len(snapshot["rows"]) != PINS["row_count"]
    ):
        raise ValueError("Elective A lower unit 5 snapshot scope changed")
    return snapshot


def planned_type(source_id):
    if type(source_id) is not int or str(source_id) not in PINS["sources"]:
        raise ValueError("Elective A lower unit 5 unknown source")
    return PINS["sources"][str(source_id)]["operation"]


def _resolve_source(source_id):
    pin = PINS["sources"].get(str(source_id))
    if type(source_id) is not int or pin is None:
        raise ValueError("Elective A lower unit 5 unknown source")
    rows = [
        row for row in _snapshot()["rows"]
        if row["id"] == source_id and row["anchor_id"] == pin["anchor_id"]
    ]
    if len(rows) != 1:
        raise ValueError("Elective A lower unit 5 source missing from snapshot")
    row = rows[0]
    if (
        row["source_curriculum"] != PINS["curriculum"]
        or row["source_volume"] != PINS["volume"]
        or row["source_chapter"] != PINS["chapter"]
        or row["publisher"] != PINS["publisher_key"]
        or row["skill_id"] != pin["skill"]
        or row["source_description"] != pin["source_description"]
        or row["problem_type"] != pin["problem_type"]
        or row["anchor_key"] != pin["anchor_key"]
        or row["source_order"] != pin["source_order"]
        or sha256(row["problem_text"].encode("utf-8")).hexdigest() != pin["stem_sha256"]
        or sha256((row["detailed_solution"] or "").encode("utf-8")).hexdigest() != pin["solution_sha256"]
        or [image["sha256"] for image in row["images"]] != pin["figure_sha256"]
    ):
        raise ValueError("Elective A lower unit 5 reviewed source identity changed")
    provenance = row.get("source_provenance") or {}
    primary = provenance.get("primary") or {}
    pdf = provenance.get("optional_enrich_pdf") or {}
    if primary and str(primary.get("sha256") or "").lower() != PINS["docx_sha256"]:
        raise ValueError("Elective A lower unit 5 DOCX provenance changed")
    if pdf and str(pdf.get("sha256") or "").lower() != PINS["pdf_sha256"]:
        raise ValueError("Elective A lower unit 5 PDF provenance changed")
    return row, pin


def _figures(row, pin):
    media = []
    for image, digest in zip(row["images"], pin["figure_sha256"], strict=True):
        path = PACKAGE / "figures" / image["file"]
        raw = path.read_bytes()
        if sha256(raw).hexdigest() != digest or not raw.startswith(b"\x89PNG\r\n\x1a\n"):
            raise ValueError("Elective A lower unit 5 reviewed figure missing or changed")
        media.append({
            "url": "data:image/png;base64," + b64encode(raw).decode("ascii"),
            "alt": f"教材原圖：{pin['source_label']}",
            "origin": "reviewed_source",
            "sha256": digest,
            "source_path": image["source_path"],
            "source_page": image.get("source_page"),
        })
    return media


def build_local_source(row, pin, seed):
    from .candidates import source_contracts
    from .candidates.binding import SOLUTION_FIGURES

    figures = _figures(row, pin)
    source = dict(row, figures=figures)
    result = source_contracts.build(source, 0 if seed is None else seed)
    if result.get("builder_key") != pin["builder_key"] or result.get("skill_id") != pin["skill"]:
        raise ValueError("Elective A lower unit 5 generated source ownership changed")
    sid = pin["id"]
    result.update(
        source_order=pin["source_order"],
        stage=pin["stage"],
        operation=pin["operation"],
        skill_id=pin["skill"],
        textbook_example_id=sid,
        component_id=f"src_{sid}",
        problem_type_id=pin["operation"],
        source_anchor_id=pin["anchor_id"],
        source_anchor_key=pin["anchor_key"],
        source_label=pin["source_label"],
        source_kind="gencode_candidate",
        publication_status="review_candidate_not_released",
        human_review="not_approved",
        figure_media=figures,
    )
    if figures:
        result["image_base64"] = figures[0]["url"]
    key = pin["builder_key"]
    if key in SOLUTION_FIGURES and int(seed or 0) == 0:
        name, digest = SOLUTION_FIGURES[key]
        raw = (PACKAGE / "figures" / name).read_bytes()
        if sha256(raw).hexdigest() != digest:
            raise ValueError("Elective A lower unit 5 textbook solution figure changed")
        result["reference_image"] = "data:image/png;base64," + b64encode(raw).decode("ascii")
        result["reference_image_origin"] = "textbook_solution"
    contract = result["answer_contract"]
    contract["source_checker"] = SOURCE_CHECKER
    contract["checker"] = contract["checker_key"] = CHECKER
    if not result["correct_answer"]:
        raise ValueError("Elective A lower unit 5 reviewed answer missing")
    return result


def build_source(*, seed, domain_operation, constraints):
    sid = constraints.get("source_id")
    if type(sid) is not int or domain_operation != planned_type(sid):
        raise ValueError("Elective A lower unit 5 source-operation mismatch")
    row, pin = _resolve_source(sid)
    if constraints.get("skill_id", pin["skill"]) != pin["skill"]:
        raise ValueError("Elective A lower unit 5 Skill mismatch")
    return {"domain_operation": domain_operation, "payload": build_local_source(row, pin, seed)}


def adapt_source(matrix, *, domain_operation, **kwargs):
    if matrix["domain_operation"] != domain_operation:
        raise ValueError("Elective A lower unit 5 operation identity changed")
    return matrix["payload"]


def grade_verified_details(payload, submitted):
    from .candidates import checkers

    contract = payload.get("answer_contract") or {}
    sid = payload.get("textbook_example_id")
    pin = PINS["sources"].get(str(sid))
    allowed_types = {pin["operation"]} if pin else set()
    if pin and pin.get("stage") == "assessment":
        allowed_types.add(f"elective_a2_u05_assessment_{pin['builder_key']}")
    if (
        contract.get("checker") != CHECKER
        or contract.get("checker_key") != CHECKER
        or not pin
        or type(sid) is not int
        or payload.get("skill_id") != pin["skill"]
        or payload.get("component_id") != f"src_{sid}"
        or payload.get("problem_type_id") not in allowed_types
        or payload.get("source_anchor_id") != pin["anchor_id"]
        or contract.get("source_checker") != SOURCE_CHECKER
    ):
        raise ValueError("Elective A lower unit 5 rubric provenance mismatch")
    row, current_pin = _resolve_source(sid)
    _figures(row, current_pin)
    if not isinstance(submitted, (str, dict, list, tuple, int, float)) or len(str(submitted)) > 8192:
        return False, []
    rubric = dict(payload, answer=payload["correct_answer"])
    rubric["answer_contract"] = dict(contract, checker=SOURCE_CHECKER, checker_key=SOURCE_CHECKER)
    return checkers.grade_details(rubric, submitted)


def grade_verified(payload, submitted):
    return grade_verified_details(payload, submitted)[0]

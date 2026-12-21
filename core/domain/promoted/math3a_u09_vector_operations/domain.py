"""Pinned Unit 09 DB-backed generation and grading."""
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
)
from core.textbook_pdf_visual_acceptance import student_asset_is_accepted

CHECKER = "math3a_u09_verified_answer_checker"
PINS = json.loads(Path(__file__).with_name("verified_source_pins.json").read_text(encoding="utf8"))


def planned_type(source_id):
    if type(source_id) is not int or str(source_id) not in PINS["sources"]:
        raise ValueError("Math3A U09 unknown source")
    pin=PINS["sources"][str(source_id)]
    if pin["manual"]:
        raise ValueError("Math3A U09 manual original has no scoring operation")
    return pin["operation"]


def _resolve_source(sid):
    from models import TextbookExample, db

    if not has_app_context():
        raise ValueError("Math3A U09 source resolution requires an app context")
    pin = PINS["sources"][str(sid)]
    row = db.session.get(TextbookExample, sid)
    if row is None or (row.source_curriculum, row.source_volume, row.source_chapter, row.source_section) != (
            PINS["curriculum"], PINS["volume"], PINS["chapter"], PINS["section"]):
        raise ValueError("Math3A U09 source outside reviewed book and unit")
    source = row.to_dict()
    notes = parse_notes_dict(row.notes)
    anchor = notes.get("question_anchor")
    if not isinstance(anchor, dict):
        raise ValueError("Math3A U09 source anchor unavailable")
    if (source.get("id")!=pin["id"] or source.get("skill_id")!=pin["skill"]
            or source.get("source_description")!=pin["source_description"]
            or source.get("problem_type")!=pin["problem_type"]
            or anchor.get("anchor_id")!=pin["anchor_id"] or anchor.get("source_order")!=pin["source_order"]
            or sha256(source["problem_text"].encode("utf8")).hexdigest()!=pin["stem_sha256"]
            or sha256((source["detailed_solution"] or "").encode("utf8")).hexdigest()!=pin["solution_sha256"]):
        raise ValueError("Math3A U09 reviewed source identity changed")
    assets = [asset for asset in extract_raw_image_assets_from_notes(row.notes)
              if student_asset_is_accepted(asset, notes=notes)]
    digests = [asset.get("sha256") for asset in assets]
    if (len(digests) != len(pin["figure_sha256"])
            or any(digests.count(digest) != 1 for digest in pin["figure_sha256"])):
        raise ValueError("Math3A U09 accepted figure bindings changed")
    return source, pin, anchor, dict(zip(digests, assets))


MAX_PNG_BYTES = 16 * 1024 * 1024


def _figure_loader(pin, assets):
    root = Path(current_app.root_path).resolve()
    approved = tuple(base for name in ("static/question_assets", "uploads/question_assets")
                     if (base := (root / name).resolve()).is_relative_to(root))

    def load(sid, index, digest):
        digests = pin["figure_sha256"]
        if (sid != pin["id"] or type(index) is not int or not 0 <= index < len(digests)
                or digest != digests[index]):
            raise ValueError("Math3A U09 figure source mismatch")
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
                if len(raw) <= MAX_PNG_BYTES and raw.startswith(b"\x89PNG\r\n\x1a\n") and sha256(raw).hexdigest() == digest:
                    return raw
        raise ValueError("Math3A U09 exact reviewed figure missing")

    return load


SOURCE_CHECKER = "math3a_u09_exact_source_contract"


def _math_answer_tex(value):
    text=str(value).strip()
    if text.startswith(r"\(") and text.endswith(r"\)"):
        return text[2:-2]
    import re
    text=re.sub(r"(?<![A-Za-z0-9_])1(?=sqrt\()", "", text)
    text=re.sub(r"sqrt\(([0-9]+)\)", lambda m:r"\sqrt{"+m[1]+"}", text)
    if "/" in text:
        num,sep,den=text.partition("/")
        if sep and num.lstrip("-").replace("\\sqrt","").strip("{}").isdigit() and den.replace("\\sqrt","").strip("{}").isdigit():
            sign="-" if num.startswith("-") else ""
            text=sign+r"\frac{"+num.lstrip("-")+"}{"+den+"}"
    text=text.replace("°",r"^\circ")
    return text


def _answer_reference(parts, answer):
    """Format only the trusted generated rubric, never student input."""
    values=[]
    for part in parts:
        kind=part["checker"]
        value=answer[part["key"]]
        if kind=="true_false":
            rendered=str(value)
        elif kind in {"single_choice","multi_choice"}:
            items=value if isinstance(value,(list,tuple)) else [value]
            rendered="、".join(f"({item})" for item in items)
        elif kind=="zero_vector":
            rendered=r"\(\overrightarrow{0}\)"
        elif kind in {"vector","coordinate","symbolic_vector"}:
            rendered=r"\(\left("+r",\ ".join(_math_answer_tex(item) for item in value)+r"\right)\)"
        elif kind in {"unordered_numbers","unordered_angles"}:
            rendered="、".join(r"\("+_math_answer_tex(item)+r"\)" for item in value)
        else:
            rendered=r"\("+_math_answer_tex(value)+r"\)"
        values.append(f"{part['label']}：{rendered}" if len(parts)>1 else rendered)
    return "；".join(values)


def build_local_source(source, pin, seed, *, builder=None, figure_loader=None):
    if builder is None:
        from .candidates import source_contracts

        builder = source_contracts
    sid = pin["id"]
    key = pin["builder_key"]
    checked_source = dict(source, local_key=key, skill_id=pin["skill"],
                          figure_sha256=next(iter(pin["figure_sha256"]),None))
    result = builder.build(key, 0 if seed is None else seed, reviewed_source=checked_source, figure_loader=figure_loader)
    if (result.get("source_order") != pin["source_order"] or result.get("skill_id") != pin["skill"]
            or result.get("source_label") != pin["source_label"] or result.get("stage") != pin["stage"]):
        raise ValueError("Math3A U09 generated source ownership changed")
    contract = result["answer_contract"]
    parts = contract["parts"]
    for part in parts:
        if part["checker"] in {"single_choice","multi_choice"} and "choices" not in part:
            count={2101657:5,2101668:4,2101676:4}.get(sid)
            if not count:
                raise ValueError("Math3A U09 reviewed choice layout unavailable")
            part["choices"]=[{"label":str(n),"text":str(n)} for n in range(1,count+1)]
    trusted_reference=_answer_reference(parts,result["answer"])
    for field in ("display_answer","feedback_answer","correct_answer_display"):
        result[field]=trusted_reference
    contract["display_answer"]=trusted_reference
    refs=list(result.get("reference_solution",[]))
    if refs and refs[-1].startswith("參考答案："):
        refs.pop()
    if sid==2101690:
        # The trusted generated explanation interpolates plain parser syntax.
        import re
        refs=[
            re.sub(r"-?(?:[0-9]+sqrt\([0-9]+\)|[0-9]+)/(?:sqrt\([0-9]+\)|[0-9]+)",
                   lambda match:r"\("+_math_answer_tex(match[0])+r"\)",line)
            if "sqrt(" in line else line for line in refs
        ]
    refs.append("參考答案："+trusted_reference)
    result["reference_solution"]=refs
    checker = parts[0]["checker"]
    if len(parts) > 1 or checker not in {"true_false", "single_choice", "multi_choice", "ordered_matching"}:
        mode = "multi_part"
    elif checker == "ordered_matching":
        mode = checker
        contract["order_matters"] = True
    else:
        mode = "multi_choice" if checker == "multi_choice" else "single_choice"
        choices = parts[0]["choices"]
        contract["choices"] = result["choices"] = choices
        result["options"] = [option["text"] for option in choices]
        result["choice_labels"] = [option["label"] for option in choices]
    digests=pin["figure_sha256"]
    if digests:
        if not callable(figure_loader):
            raise ValueError("Math3A U09 verified figure loader unavailable")
        def data_url(digest):
            raw=figure_loader(key,digest)
            if not raw.startswith(b"\x89PNG\r\n\x1a\n") or sha256(raw).hexdigest()!=digest:
                raise ValueError("Math3A U09 figure bytes changed")
            return "data:image/png;base64,"+b64encode(raw).decode("ascii")

        urls=[data_url(digest) for digest in digests]
        annotate=mode not in {"single_choice","multi_choice","ordered_matching"}
        result["image_base64"]=urls[0]
        result["figure_media"]=[{"url":url,"alt":f"教材原圖 {index}"} for index,url in enumerate(urls,1)]
        result["visual_spec"]={
            "kind": "image", "usage": "question_figure",
            "placement": "stem_with_handwriting" if annotate else "stem",
            "handwriting_allowed": annotate,
        }
    for part in parts:
        part["format_example"] = part.get("answer_format_example", "")
    contract.update(answer_type=mode, source_checker=SOURCE_CHECKER)
    result.update(answer_type=mode, presentation_mode=mode, skill_id=pin["skill"],
                  textbook_example_id=sid, component_id=f"src_{sid}", problem_type_id=pin["operation"],
                  correct_answer=result["answer"])
    return result


def build_source(*, seed, domain_operation, constraints):
    sid = constraints.get("source_id")
    if domain_operation != planned_type(sid):
        raise ValueError("Math3A U09 source-operation mismatch")
    source, pin, _anchor, assets = _resolve_source(sid)
    if constraints.get("skill_id", pin["skill"]) != pin["skill"]:
        raise ValueError("Math3A U09 Skill mismatch")
    load=_figure_loader(pin,assets)
    result = build_local_source(source, pin, seed, figure_loader=lambda _,digest:load(sid,pin["figure_sha256"].index(digest),digest))
    result.update(source_kind="gencode_promoted", publication_status="released",
                  runtime_enabled=True, graded=True, reuse_textbook_image=False)
    contract=result["answer_contract"]
    contract["source_checker"] = SOURCE_CHECKER
    contract["checker"] = contract["checker_key"] = CHECKER
    return {"domain_operation": domain_operation, "payload": result}


def grade_local_details(payload,submitted):
    from .candidates import checkers

    return checkers.grade_details(payload, submitted)


def adapt_source(matrix, *, domain_operation, **kwargs):
    if matrix["domain_operation"] != domain_operation:
        raise ValueError("Math3A U09 operation identity changed")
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
        raise ValueError("Math3A U09 rubric provenance mismatch")
    _resolve_source(sid)
    if contract.get("source_checker") != SOURCE_CHECKER:
        raise ValueError("Math3A U09 rubric checker changed")
    if not isinstance(submitted, (str, dict, list, tuple)) or len(str(submitted)) > 2048:
        return False, []
    rubric = dict(payload, answer=payload["correct_answer"])
    rubric["answer_contract"] = dict(contract, checker=contract["source_checker"])
    return grade_local_details(rubric, submitted)


def grade_verified(payload,submitted):
    return grade_verified_details(payload,submitted)[0]

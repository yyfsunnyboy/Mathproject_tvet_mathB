"""Hash-bound, ungraded student originals from approved scratch reviews."""
import hashlib
import json
from pathlib import Path
from flask import current_app,has_app_context

def _format_drawing_reference(raw):
    """Present reviewed number-line drawing coordinates without a JSON envelope."""
    try:
        data=json.loads(raw)
    except (TypeError,ValueError):
        return str(raw)
    if not isinstance(data,dict) or set(data)!={"drawing_points"}:
        return str(raw)
    points=data["drawing_points"]
    if isinstance(points,dict):
        terms=[f"{label} = {value}" for label,value in points.items()]
    elif isinstance(points,list):
        terms=[str(value) for value in points]
    else:
        return str(raw)
    return "在數線上標出："+"、".join(terms)


def entry_for_junior_reviewed_row(row):
    if not has_app_context() or getattr(row,"source_curriculum",None)!="junior_high":return None
    from models import db
    from core.junior_kangxuan_target import read_target_guard
    try:
        root,target_mode=read_target_guard(current_app,db.engine.url.database)
        n=json.loads(row.notes or "{}");digest=n.get("junior_review_artifact_sha256")
        if not isinstance(digest,str) or len(digest)!=64 or any(c not in "0123456789abcdef" for c in digest):return None
        receipt_path=root/"instance"/"junior_review_receipts"/f"{digest}.json"
        if not receipt_path.is_file():return None
        receipt=json.loads(receipt_path.read_text(encoding="utf-8"))
        a=n.get("question_anchor",{});anchor=a.get("anchor_id");bound=receipt["anchors"].get(anchor)
        scope=[row.source_curriculum,row.source_volume,row.source_chapter,row.source_section]
        stem_sha=hashlib.sha256(row.problem_text.encode()).hexdigest()
        if receipt.get("artifact_sha256")!=digest or receipt.get("scope")!=scope or not bound or bound.get("skill_id")!=row.skill_id or bound.get("stem_sha256")!=stem_sha or n.get("reviewed_stem_sha256")!=stem_sha:
            return None
        if receipt.get("target_mode")!=target_mode or n.get("review_target")!=target_mode or receipt.get("approval",{}).get("mode")!=("signed_scratch_review" if target_mode=="scratch" else "signed_production_review"):return None
        assets=n.get("image_assets") or []
        for asset in assets:
            path=(root/asset["path"]).resolve()
            if not path.is_relative_to(root/"uploads"/"question_assets"/"junior_high"/"kangxuan") or not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest()!=asset.get("sha256"):
                return None
        solution=[]
        if row.correct_answer:
            values=json.loads(row.correct_answer)
            solution.append("\u53c3\u8003\u7b54\u6848\uff1a"+json.dumps(values,ensure_ascii=False))
        if row.detailed_solution:solution.append(_format_drawing_reference(row.detailed_solution))
        return {"mode":"ungraded","skill_id":row.skill_id,"label":f"{a.get('question_label','original')} ({n.get('source_order')})",
                "answer_input_type":"text","reference_solution":solution,"junior_reviewed_original":True}
    except (ValueError,OSError,KeyError,AttributeError,TypeError):return None


def junior_original_links(skill_id,rows):
    result=[]
    for row in sorted(rows,key=lambda r:r.id):
        entry=entry_for_junior_reviewed_row(row)
        if entry and entry["skill_id"]==skill_id:result.append({"id":row.id,"label":entry["label"]})
    return result

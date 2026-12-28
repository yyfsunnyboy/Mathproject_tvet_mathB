"""Fail-closed workbook assessment extension; pending isolated pilot.

Do not modify textbook catalogs. Verify source and operation identity before
exposing any workbook assessment. Ordered chapter positions reuse the exact
assessment slot, rather than sampling the mastery pool.
"""
from collections import defaultdict
from hashlib import sha256
import json

def merge_assessment_slots(textbook, workbook_rows, allowed_by_skill):
    if not textbook:
        return {}
    original=dict(textbook)
    merged=dict(original)
    stages={(v["skill_id"],v.get("mastery_type") or v["operation"]):v["stage"]
            for v in original.values() if v.get("graded")}
    try:
        for record in workbook_rows:
            component=record["component_id"]
            parent=record["source_anchor_id"]
            op=record["operation_id"]
            skill=record["skill_id"]
            master=record["mastery_type"]
            if not component.startswith("kx115-wb-") or not parent.startswith("kx115-wb-"):
                raise ValueError("source_namespace")
            if not (component==parent or component.startswith(parent+"-")):
                raise ValueError("component_parent")
            if component in merged or not op.startswith("junior_kx_wb_"):
                raise ValueError("component_collision")
            if op not in allowed_by_skill.get(skill,()) or skill not in {v["skill_id"] for v in original.values()}:
                raise ValueError("skill_binding")
            existing=stages.get((skill,master))
            if existing is not None and existing!="assessment":
                raise ValueError("cross_stage_mastery")
            if master!=op and existing!="assessment":
                raise ValueError("unknown_assessment_mastery")
            stages[(skill,master)]="assessment"
            merged[component]={"textbook_example_id":None,"source_anchor_id":component,
                "workbook_parent_anchor_id":parent,"skill_id":skill,"operation":op,
                "mastery_type":master,"stage":"assessment","graded":True,
                "worksheet_order":None,"needs_drawing_review":False}
        return merged
    except (ValueError,KeyError,TypeError,AttributeError):
        return original

def ordered_chapter_slots(source_parents, records, card_catalog):
    """Require complete chapter source coverage; preserve parent and split order."""
    if not source_parents or len(source_parents)!=len(set(source_parents)):
        return []
    buckets=defaultdict(list)
    seen=set()
    for rec in records:
        parent=rec["source_anchor_id"]
        component=rec["component_id"]
        if parent not in source_parents or component in seen:
            return []
        seen.add(component)
        buckets[parent].append(rec)
    if set(buckets)!=set(source_parents):
        return []
    result=[]
    for parent in source_parents:
        for rec in buckets[parent]:
            slot=card_catalog(rec["skill_id"]).get(rec["component_id"])
            if not slot or slot.get("stage")!="assessment" or slot.get("graded") is not True:
                return []
            if slot.get("operation")!=rec["operation_id"] or slot.get("skill_id")!=rec["skill_id"]:
                return []
            if slot.get("workbook_parent_anchor_id")!=parent:
                return []
            result.append(slot)
    return result

def chapter_revision(slots):
    """Use separate versioned seed space, keyed by component (not mutable index)."""
    return sha256(json.dumps([(s["source_anchor_id"],s["operation"],s.get("workbook_release_sha256")) for s in slots],
                             separators=(",",":")).encode()).hexdigest()[:16]

def workbook_chapter_slot(current, ordered_slots):
    anchor=current.get("component_id") or current.get("source_anchor_id")
    if current.get("textbook_example_id") is not None:
        return None
    return next((s for s in ordered_slots if s["source_anchor_id"]==anchor
                 and s["skill_id"]==current.get("skill_id")
                 and s["operation"]==current.get("problem_type_id")),None)
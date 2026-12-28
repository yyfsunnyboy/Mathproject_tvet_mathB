"""Fail-closed workbook assessment extension; pending isolated pilot.

Do not modify textbook catalogs. Verify source and operation identity before
exposing any workbook assessment. Ordered chapter positions reuse the exact
assessment slot, rather than sampling the mastery pool.
"""
from collections import defaultdict
from hashlib import sha256
from functools import lru_cache
from pathlib import Path
import json
import logging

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

# Classification is independent of the immutable, approved generator catalog.
# Only canonicalization of already approved assessment operations is allowed.
# An absent/stale/invalid classification leaves the original assessment catalog
# available; it cannot grant access, change generator identity, or hide a question.
_MASTERY_ALIAS_PATH = Path(__file__).resolve().parents[1] / "configs" / "junior_workbook_mastery_aliases.json"
_logger = logging.getLogger(__name__)

@lru_cache(maxsize=1)
def _reviewed_mastery_alias_manifest():
    if not _MASTERY_ALIAS_PATH.is_file():
        return {}
    try:
        payload = json.loads(_MASTERY_ALIAS_PATH.read_text(encoding="utf8"))
        if payload.get("schema") != "junior_workbook_mastery_aliases.v1" or not isinstance(payload.get("domains"), dict):
            raise ValueError("workbook_mastery_alias_schema")
        return payload["domains"]
    except (OSError, ValueError, TypeError, AttributeError):
        _logger.exception("Invalid junior workbook mastery classification; keeping original coverage")
        return {}


def apply_reviewed_mastery_aliases(catalog, domain_key, verified_entry):
    classification = _reviewed_mastery_alias_manifest().get(domain_key)
    if classification is None:
        return catalog
    try:
        if (classification["bundle_sha256"] != verified_entry["bundle_sha256"] or
                classification["catalog_sha256"] != verified_entry["package_files"]["workbook_catalog.json"]):
            raise ValueError("workbook_mastery_alias_stale_release")
        aliases = classification["aliases"]
        if not isinstance(aliases, dict) or not aliases:
            raise ValueError("workbook_mastery_alias_empty")
        approved = {}
        for slot in catalog.values():
            if slot.get("workbook_parent_anchor_id") and slot.get("graded") and slot.get("stage") == "assessment":
                op = slot["operation"]
                if op in approved:
                    raise ValueError("workbook_mastery_alias_duplicate_op")
                approved[op] = slot
        for op, canonical in aliases.items():
            # A direct canonical ID must not itself be an alias. All operations
            # must belong to the exact same assessed Skill and parent source.
            if op not in approved or canonical not in approved or op == canonical or canonical in aliases:
                raise ValueError("workbook_mastery_alias_unknown_or_chain")
            a, b = approved[op], approved[canonical]
            if (a["skill_id"] != b["skill_id"] or
                    a["workbook_parent_anchor_id"] != b["workbook_parent_anchor_id"] or
                    a["mastery_type"] != op or b["mastery_type"] != canonical):
                raise ValueError("workbook_mastery_alias_binding")
        return {key: dict(slot, mastery_type=aliases[slot["operation"]])
                if slot["operation"] in aliases and slot.get("workbook_parent_anchor_id") else slot
                for key, slot in catalog.items()}
    except (KeyError, ValueError, TypeError, AttributeError) as exc:
        _logger.warning("Ignoring invalid junior workbook mastery classification for %s: %s", domain_key, exc)
        return catalog

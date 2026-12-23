"""Runtime wiring for reviewed and promoted Kangxuan 1-1 only."""
from hashlib import sha256
from importlib import import_module
from pathlib import Path
from flask import g, has_request_context
from core.junior_kangxuan_11_candidate import DOMAIN_KEY, OPERATIONS, SKILLS, resolve_catalog

VOLUME="數學1上"
CHAPTER="1 整數的運算"
SECTION="1-1 負數與數線"

def _approved_runtime():
    from core.registry.promoted_capability_store import load_store
    from core.registry.taxonomy_registry import get_confirmed_skill_binding
    try:
        entry=load_store()["domains"].get(DOMAIN_KEY)
        if not entry or not entry.get("approved_by") or not entry.get("bundle_sha256") or set(entry.get("operations",{}))!=set(OPERATIONS) or set(entry.get("skill_bindings",{}))!=set(SKILLS):
            return False
        module=import_module(entry["domain_module"])
        root=Path(module.__file__).resolve().parent
        files=entry.get("package_files",{})
        if set(files)!={"__init__.py","domain.py"}:
            return False
        if any(sha256((root/file).read_bytes()).hexdigest()!=digest for file,digest in files.items()):
            return False
        return all((get_confirmed_skill_binding(skill) or {}).get("fixed_domain_key")==DOMAIN_KEY for skill in SKILLS)
    except (ValueError,LookupError,OSError,ImportError,AttributeError,TypeError):
        return False

def _fresh_catalog():
    if not _approved_runtime():
        return {}
    from models import TextbookExample
    return resolve_catalog(TextbookExample.query.filter_by(
        source_curriculum="junior_high",source_volume=VOLUME,source_chapter=CHAPTER,source_section=SECTION
    ).all())

def catalog():
    if not has_request_context():
        return {}
    if not hasattr(g,"junior_kx11_stage_catalog"):
        g.junior_kx11_stage_catalog=_fresh_catalog()
    return g.junior_kx11_stage_catalog

def routes(skill):
    if skill not in SKILLS:
        return {}
    return {row["operation"]:row["stage"] for row in catalog().values() if row["skill_id"]==skill and row["graded"]}

def worksheet():
    return sorted((row for row in catalog().values() if row["worksheet_order"] is not None),key=lambda row:row["worksheet_order"])

def variant(slot,seed):
    from core.gencode.registered_operation_dispatch import dispatch_registered_operation
    current=catalog().get(slot["source_anchor_id"])
    if current != slot or not slot["graded"]:
        raise ValueError("junior_source_binding_unavailable")
    _,generated=dispatch_registered_operation(DOMAIN_KEY,slot["operation"],seed=seed)
    if generated.get("component_id")!=slot["source_anchor_id"] or generated.get("problem_type_id")!=slot["operation"]:
        raise ValueError("junior_variant_identity_mismatch")
    return dict(generated,textbook_example_id=slot["textbook_example_id"],source_anchor_id=slot["source_anchor_id"])

def stages_for_card_variant(skill,operation,seed):
    slot=next((r for r in catalog().values() if r["skill_id"]==skill and r["operation"]==operation),None)
    if slot is None:
        raise ValueError("junior_stage_type_unavailable")
    return variant(slot,seed)

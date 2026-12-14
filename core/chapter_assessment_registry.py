"""Shared registry for chapter and ordinary Skill assessment variants."""
from flask import current_app, g, has_app_context
from unicodedata import normalize

from core.chapter_self_practice import _ASSESSMENT, _chapter


def enabled():
    return has_app_context() and bool(current_app.config.get("CHAPTER_GENERATED_ASSESSMENT"))


def b4_source(row):
    from core.b4_chapter_assessment_variants import assessment_kind

    if getattr(row,"source_volume",None)!="數學B4" or row.problem_type!="self_assessment":
        return None
    label=_ASSESSMENT.fullmatch(normalize("NFKC",row.source_description or "").strip())
    chapter=_chapter(row.source_chapter)
    if not label or not chapter or label[1] and int(label[1])!=chapter:
        return None
    position=int(label[2])
    kind=assessment_kind(chapter,position)
    return (kind,chapter,position) if kind else None


def b4_owner(row, source):
    if source and source[1]==3 and source[2] in {5,6,7}:
        # Count/interval reading is already published on this Skill. Do not
        # count a second copy on the graph-construction card.
        return "vh_數學B4_StatisticalChartReading"
    return row.skill_id


def b4_assessment_routes(skill):
    from core.b4_textbook_catalog import active_b4_textbook_ids
    from models import TextbookExample,db

    if not enabled() or not skill.startswith("vh_數學B4_"):
        return {}
    if "_generated_b4_assessment_routes" not in g:
        bank={}
        active=active_b4_textbook_ids(db.session)
        if active:
            for row in TextbookExample.query.filter(
                    TextbookExample.id.in_(active),TextbookExample.source_volume=="數學B4",
                    TextbookExample.source_curriculum=="vocational",TextbookExample.problem_type=="self_assessment"):
                meta=b4_source(row)
                if meta:
                    kind,chapter,pos=meta
                    bank.setdefault(b4_owner(row,meta),{}).setdefault(kind,[]).append((chapter,pos))
        g._generated_b4_assessment_routes=bank
    return g._generated_b4_assessment_routes.get(skill,{})


def legacy_extra_routes(skill):
    from core.legacy_chapter_source_variants import MISSING

    if not enabled() or not skill.startswith(("vh_數學B1_","vh_數學B2_","vh_數學B3_")):
        return {}
    prefix=skill.split("_",2)[1]
    bounds={"數學B1":(4500,4715),"數學B2":(11716,11896),"數學B3":(11900,12300)}
    lo,hi=bounds[prefix]
    return {kind:id for id,(suffix,kind) in MISSING.items() if lo<=id<hi and skill==f"vh_{prefix}_{suffix}"}


def legacy_extra_specs(skill):
    return [{"component_id":f"legacy_chapter_variant_{id}","source_kind":"self_assessment","problem_type_id":kind}
            for kind,id in legacy_extra_routes(skill).items()]


def generate_card_assessment(skill,kind,seed):
    """Return the generator for a type already selected by staged practice."""
    if not enabled() or not kind:
        return None
    if skill.startswith("vh_數學B4_"):
        source=b4_assessment_routes(skill).get(kind)
        if source:
            from core.b4_chapter_assessment_variants import generate
            return generate(skill,*source[seed%len(source)],seed)
        return None
    from core.chapter_self_practice_legacy import assessment_candidates
    from core.legacy_chapter_source_variants import FIXED,generate
    from core.practice_type_mastery import normalize_type_id
    from core.practice_type_rotation import get_practice_type_pool

    if kind in assessment_candidates(skill):
        from core.recovered_chapter_assessment_variants import generate as recovered
        return recovered(skill,kind,seed)
    source=legacy_extra_routes(skill).get(kind)
    if source:
        return generate(skill,kind,source,seed)
    for rt,entries in get_practice_type_pool(skill).items():
        if normalize_type_id(rt)!=kind:
            continue
        ids=[e.get("textbook_example_id") for e in entries]
        if ids and all(n in FIXED for n in ids):
            return generate(skill,kind,ids[seed%len(ids)],seed)
    return None

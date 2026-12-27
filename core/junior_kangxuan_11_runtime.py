"""Runtime wiring for reviewed and promoted Kangxuan 1-1 only."""
from hashlib import sha256
from importlib import import_module
from pathlib import Path
from flask import g, has_request_context
from core.junior_kangxuan_11_candidate import DOMAIN_KEY, OPERATIONS, SKILLS, resolve_catalog

VOLUME="數學1上"
CHAPTER="1 整數的運算"
SECTION="1-1 負數與數線"

def _approved_runtime(domain_key=DOMAIN_KEY, operations=OPERATIONS, skills=SKILLS):
    from core.registry.promoted_capability_store import load_store
    from core.registry.taxonomy_registry import get_confirmed_skill_binding
    try:
        entry=load_store()["domains"].get(domain_key)
        if not entry or not entry.get("approved_by") or not entry.get("bundle_sha256") or set(entry.get("operations",{}))!=set(operations) or set(entry.get("skill_bindings",{}))!=set(skills):
            return False
        module=import_module(entry["domain_module"])
        root=Path(module.__file__).resolve().parent
        files=entry.get("package_files",{})
        if set(files)!={"__init__.py","domain.py"}:
            return False
        if any(sha256((root/file).read_bytes()).hexdigest()!=digest for file,digest in files.items()):
            return False
        return all((get_confirmed_skill_binding(skill) or {}).get("fixed_domain_key")==domain_key for skill in skills)
    except (ValueError,LookupError,OSError,ImportError,AttributeError,TypeError):
        return False

def _fresh_catalog():
    if not _approved_runtime():
        return {}
    from models import TextbookExample
    return resolve_catalog(TextbookExample.query.filter_by(
        source_curriculum="junior_high",source_volume=VOLUME,source_chapter=CHAPTER,source_section=SECTION
    ).all())

def _fresh_catalog_12():
    from core import junior_kangxuan_12_candidate as domain
    from models import TextbookExample
    if not _approved_runtime(domain.DOMAIN_KEY, domain.OPERATIONS, domain.SKILLS):
        return {}
    curriculum, volume, chapter, section = domain.SCOPE
    return domain.resolve_catalog(TextbookExample.query.filter_by(
        source_curriculum=curriculum, source_volume=volume, source_chapter=chapter, source_section=section
    ).all())


def _fresh_catalog_13():
    from core import junior_kangxuan_13_candidate as domain
    from models import TextbookExample
    if not _approved_runtime(domain.DOMAIN_KEY, domain.OPERATIONS, domain.SKILLS):
        return {}
    curriculum, volume, chapter, section = domain.SCOPE
    return domain.resolve_catalog(TextbookExample.query.filter_by(
        source_curriculum=curriculum, source_volume=volume, source_chapter=chapter, source_section=section
    ).all())


def _fresh_catalog_14():
    from core import junior_kangxuan_14_candidate as domain
    from models import TextbookExample
    if not _approved_runtime(domain.DOMAIN_KEY, domain.OPERATIONS, domain.SKILLS):
        return {}
    curriculum, volume, chapter, section = domain.SCOPE
    return domain.resolve_catalog(TextbookExample.query.filter_by(
        source_curriculum=curriculum, source_volume=volume, source_chapter=chapter, source_section=section
    ).all())


def _fresh_catalog_21():
    from core import junior_kangxuan_21_candidate as domain
    from models import TextbookExample
    if not _approved_runtime(domain.DOMAIN_KEY, domain.OPERATIONS, domain.SKILLS):
        return {}
    curriculum, volume, chapter, section = domain.SCOPE
    return domain.resolve_catalog(TextbookExample.query.filter_by(
        source_curriculum=curriculum, source_volume=volume, source_chapter=chapter, source_section=section
    ).all())


def _fresh_catalog_22():
    from core import junior_kangxuan_22_candidate as domain
    from models import TextbookExample
    if not _approved_runtime(domain.DOMAIN_KEY, domain.OPERATIONS, domain.SKILLS):
        return {}
    curriculum, volume, chapter, section = domain.SCOPE
    return domain.resolve_catalog(TextbookExample.query.filter_by(
        source_curriculum=curriculum, source_volume=volume, source_chapter=chapter, source_section=section
    ).all())


def _fresh_catalog_23():
    from core import junior_kangxuan_23_candidate as domain
    from models import TextbookExample
    if not _approved_runtime(domain.DOMAIN_KEY, domain.OPERATIONS, domain.SKILLS):
        return {}
    curriculum, volume, chapter, section = domain.SCOPE
    return domain.resolve_catalog(TextbookExample.query.filter_by(
        source_curriculum=curriculum, source_volume=volume, source_chapter=chapter, source_section=section
    ).all())


def _fresh_catalog_24():
    from core import junior_kangxuan_24_candidate as domain
    from models import TextbookExample
    if not _approved_runtime(domain.DOMAIN_KEY, domain.OPERATIONS, domain.SKILLS):
        return {}
    curriculum, volume, chapter, section = domain.SCOPE
    return domain.resolve_catalog(TextbookExample.query.filter_by(
        source_curriculum=curriculum, source_volume=volume, source_chapter=chapter, source_section=section
    ).all())


def _fresh_catalog_31():
    from core import junior_kangxuan_31_candidate as domain
    from models import TextbookExample
    if not _approved_runtime(domain.DOMAIN_KEY, domain.OPERATIONS, domain.SKILLS):
        return {}
    curriculum, volume, chapter, section = domain.SCOPE
    return domain.resolve_catalog(TextbookExample.query.filter_by(
        source_curriculum=curriculum, source_volume=volume, source_chapter=chapter, source_section=section
    ).all())


def _fresh_catalog_32():
    from core import junior_kangxuan_32_candidate as domain
    from models import TextbookExample
    if not _approved_runtime(domain.DOMAIN_KEY, domain.OPERATIONS, domain.SKILLS):
        return {}
    curriculum, volume, chapter, section = domain.SCOPE
    return domain.resolve_catalog(TextbookExample.query.filter_by(
        source_curriculum=curriculum, source_volume=volume, source_chapter=chapter, source_section=section
    ).all())


def _fresh_catalog_33():
    from core import junior_kangxuan_33_candidate as domain
    from models import TextbookExample
    if not _approved_runtime(domain.DOMAIN_KEY, domain.OPERATIONS, domain.SKILLS):
        return {}
    curriculum, volume, chapter, section = domain.SCOPE
    return domain.resolve_catalog(TextbookExample.query.filter_by(
        source_curriculum=curriculum, source_volume=volume, source_chapter=chapter, source_section=section
    ).all())


def catalog(section=SECTION):
    if not has_request_context():
        return {}
    from core.junior_kangxuan_12_candidate import SCOPE as second_scope
    if section == second_scope[3]:
        if not hasattr(g,"junior_kx12_stage_catalog"):
            g.junior_kx12_stage_catalog = _fresh_catalog_12()
        return g.junior_kx12_stage_catalog
    from core.junior_kangxuan_13_candidate import SCOPE as third_scope
    if section == third_scope[3]:
        if not hasattr(g,"junior_kx13_stage_catalog"):
            g.junior_kx13_stage_catalog = _fresh_catalog_13()
        return g.junior_kx13_stage_catalog
    from core.junior_kangxuan_14_candidate import SCOPE as fourth_scope
    if section == fourth_scope[3]:
        if not hasattr(g,"junior_kx14_stage_catalog"):
            g.junior_kx14_stage_catalog = _fresh_catalog_14()
        return g.junior_kx14_stage_catalog
    from core.junior_kangxuan_21_candidate import SCOPE as factors_scope
    if section == factors_scope[3]:
        if not hasattr(g,"junior_kx21_stage_catalog"):
            g.junior_kx21_stage_catalog = _fresh_catalog_21()
        return g.junior_kx21_stage_catalog
    from core.junior_kangxuan_22_candidate import SCOPE as cycles_scope
    if section == cycles_scope[3]:
        if not hasattr(g,"junior_kx22_stage_catalog"):
            g.junior_kx22_stage_catalog = _fresh_catalog_22()
        return g.junior_kx22_stage_catalog
    from core.junior_kangxuan_23_candidate import SCOPE as fraction_scope
    if section == fraction_scope[3]:
        if not hasattr(g,"junior_kx23_stage_catalog"):
            g.junior_kx23_stage_catalog = _fresh_catalog_23()
        return g.junior_kx23_stage_catalog
    from core.junior_kangxuan_24_candidate import SCOPE as exponent_scope
    if section == exponent_scope[3]:
        if not hasattr(g,"junior_kx24_stage_catalog"):
            g.junior_kx24_stage_catalog = _fresh_catalog_24()
        return g.junior_kx24_stage_catalog
    from core.junior_kangxuan_31_candidate import SCOPE as linear_scope
    if section == linear_scope[3]:
        if not hasattr(g,"junior_kx31_stage_catalog"):
            g.junior_kx31_stage_catalog = _fresh_catalog_31()
        return g.junior_kx31_stage_catalog
    from core.junior_kangxuan_32_candidate import SCOPE as equation_scope
    if section == equation_scope[3]:
        if not hasattr(g,"junior_kx32_stage_catalog"):
            g.junior_kx32_stage_catalog = _fresh_catalog_32()
        return g.junior_kx32_stage_catalog
    from core.junior_kangxuan_33_candidate import SCOPE as application_scope
    if section == application_scope[3]:
        if not hasattr(g,"junior_kx33_stage_catalog"):
            g.junior_kx33_stage_catalog = _fresh_catalog_33()
        return g.junior_kx33_stage_catalog
    if section != SECTION:
        from core.junior_kangxuan_1down_runtime import catalog as one_down_catalog
        return one_down_catalog(section)
    if not hasattr(g,"junior_kx11_stage_catalog"):
        g.junior_kx11_stage_catalog=_fresh_catalog()
    return g.junior_kx11_stage_catalog

def card_catalog(skill):
    if str(skill or "").startswith("jh_數學3下_"):
        from core.junior_kangxuan_3down_runtime import card_catalog as three_down_cards
        return three_down_cards(skill)
    if str(skill or "").startswith("jh_數學3上_"):
        from core.junior_kangxuan_3up_runtime import card_catalog as three_up_cards
        return three_up_cards(skill)
    if str(skill or "").startswith("jh_數學2下_"):
        from core.junior_kangxuan_2down_runtime import card_catalog as two_down_cards
        return two_down_cards(skill)
    if str(skill or "").startswith("jh_數學2上_"):
        from core.junior_kangxuan_2up_runtime import card_catalog as two_up_cards
        return two_up_cards(skill)
    if str(skill or "").startswith("jh_數學1下_"):
        from core.junior_kangxuan_1down_runtime import card_catalog as one_down_cards
        return one_down_cards(skill)
    from core.junior_kangxuan_12_candidate import SKILLS as second_skills, SCOPE as second_scope
    if skill in SKILLS:
        return catalog()
    if skill in second_skills:
        return catalog(second_scope[3])
    from core.junior_kangxuan_13_candidate import SKILLS as third_skills, SCOPE as third_scope
    if skill in third_skills:
        return catalog(third_scope[3])
    from core.junior_kangxuan_14_candidate import SKILLS as fourth_skills, SCOPE as fourth_scope
    if skill in fourth_skills:
        return catalog(fourth_scope[3])
    from core.junior_kangxuan_21_candidate import SKILLS as factors_skills, SCOPE as factors_scope
    if skill in factors_skills:
        return catalog(factors_scope[3])
    from core.junior_kangxuan_22_candidate import SKILLS as cycles_skills, SCOPE as cycles_scope
    if skill in cycles_skills:
        return catalog(cycles_scope[3])
    from core.junior_kangxuan_23_candidate import SKILLS as fraction_skills, SCOPE as fraction_scope
    if skill in fraction_skills:
        return catalog(fraction_scope[3])
    from core.junior_kangxuan_24_candidate import SKILLS as exponent_skills, SCOPE as exponent_scope
    if skill in exponent_skills:
        return catalog(exponent_scope[3])
    from core.junior_kangxuan_31_candidate import SKILLS as linear_skills, SCOPE as linear_scope
    if skill in linear_skills:
        return catalog(linear_scope[3])
    from core.junior_kangxuan_32_candidate import SKILLS as equation_skills, SCOPE as equation_scope
    if skill in equation_skills:
        return catalog(equation_scope[3])
    from core.junior_kangxuan_33_candidate import SKILLS as application_skills, SCOPE as application_scope
    if skill in application_skills:
        return catalog(application_scope[3])
    return {}


def filter_replaced_dashboard_cards(rows, curriculum, volume, chapter):
    """Hide only the obsolete 3-3 card after its full reviewed replacement is active."""
    from core.junior_kangxuan_33_candidate import SCOPE as scope, SKILLS as active_skills

    legacy = "jh_數學1上_ApplicationProblems_v2"
    if (curriculum, volume, chapter) != scope[:3]:
        return rows
    listed = {row["skill_id"] for row in rows if row.get("section") == scope[3]}
    if legacy not in listed or not set(active_skills) <= listed:
        return rows
    active = {row["skill_id"] for row in catalog(scope[3]).values() if row["graded"]}
    if active != set(active_skills):
        return rows
    return [row for row in rows if not (row["skill_id"] == legacy and row.get("section") == scope[3])]


def routes(skill):
    return {(row.get("mastery_type") or row["operation"]):row["stage"] for row in card_catalog(skill).values()
            if row["skill_id"]==skill and row["graded"]}


def worksheet(section=SECTION):
    return sorted((row for row in catalog(section).values() if row["worksheet_order"] is not None),
                  key=lambda row:row["worksheet_order"])


def worksheet_scope(volume, chapter, section=None):
    if volume=="數學3下":
        from core.junior_kangxuan_3down_runtime import worksheet_scope as three_down_worksheet
        return three_down_worksheet(volume,chapter,section)
    if volume=="數學3上":
        from core.junior_kangxuan_3up_runtime import worksheet_scope as three_up_worksheet
        return three_up_worksheet(volume,chapter,section)
    if volume=="數學2下":
        from core.junior_kangxuan_2down_runtime import worksheet_scope as two_down_worksheet
        return two_down_worksheet(volume,chapter,section)
    if volume=="數學2上":
        from core.junior_kangxuan_2up_runtime import worksheet_scope as two_up_worksheet
        return two_up_worksheet(volume,chapter,section)
    if volume=="數學1下":
        from core.junior_kangxuan_1down_runtime import worksheet_scope as one_down_worksheet
        return one_down_worksheet(volume,chapter,section)
    from core.junior_kangxuan_12_candidate import SCOPE as u12
    from core.junior_kangxuan_13_candidate import SCOPE as u13
    from core.junior_kangxuan_14_candidate import SCOPE as u14
    from core.junior_kangxuan_21_candidate import SCOPE as u21
    from core.junior_kangxuan_22_candidate import SCOPE as u22
    from core.junior_kangxuan_23_candidate import SCOPE as u23
    from core.junior_kangxuan_24_candidate import SCOPE as u24
    from core.junior_kangxuan_31_candidate import SCOPE as u31

    from core.junior_kangxuan_32_candidate import SCOPE as u32
    from core.junior_kangxuan_33_candidate import SCOPE as u33

    for _, book, unit, label in (("junior_high",VOLUME,CHAPTER,SECTION),u12,u13,u14,u21,u22,u23,u24,u31,u32,u33):
        if book!=volume or unit!=chapter or (section and section!=label):
            continue
        slots=worksheet(label)
        if slots:
            return label, slots
    return None, []


def chapter_slot(current):
    return next((row for row in card_catalog(current.get("skill_id")).values()
                 if row["worksheet_order"] is not None and row["skill_id"]==current["skill_id"]
                 and row["textbook_example_id"]==current.get("textbook_example_id")), None)


def verified_kx14_multiselect(current):
    from core.junior_kangxuan_14_candidate import anchor, skill_for
    if current.get("skill_id") != skill_for(24) or current.get("problem_type_id") != "junior_kx_14_src24":
        return False
    slot = card_catalog(current["skill_id"]).get(anchor(24)) or {}
    return (slot.get("operation") == current["problem_type_id"]
            and slot.get("textbook_example_id") == current.get("textbook_example_id")
            and current.get("answer_type") == "multi_choice")


_GENERATED_DRAWING_STUDIES={
    "junior_kx_1down_21_src06":("jh_數學1下_RectangularCoordinatePlaneAndCoordinateRepresentation","坐標作圖練習 1"),
    "junior_kx_1down_21_src07":("jh_數學1下_RectangularCoordinatePlaneAndCoordinateRepresentation","坐標作圖練習 2"),
    "junior_kx_1down_51_src09":("jh_數學1下_GroupedFrequencyDistributionAndCharts","直方圖作圖練習"),
    "junior_kx_1down_51_src12":("jh_數學1下_GroupedFrequencyDistributionAndCharts","次數分配折線圖作圖練習"),
    "junior_kx_1down_61_src03":("jh_數學1下_PointsLinesAnglesAndNotation","線段、射線、直線作圖"),
    "junior_kx_1down_61_src07":("jh_數學1下_Polygons","六邊形對角線作圖"),
    "junior_kx_1down_61_src16":("jh_數學1下_PerpendicularBisectorsAndLineSymmetricFigures","垂直軸鏡射作圖"),
    "junior_kx_1down_61_src17":("jh_數學1下_PerpendicularBisectorsAndLineSymmetricFigures","水平、垂直軸鏡射作圖"),
    "junior_kx_1down_61_src18":("jh_數學1下_PerpendicularBisectorsAndLineSymmetricFigures","斜向對稱軸作圖"),
    "junior_kx_1down_61_src19":("jh_數學1下_PerpendicularBisectorsAndLineSymmetricFigures","斜向鏡射圖形練習"),
    "junior_kx_1down_61_src20":("jh_數學1下_PerpendicularBisectorsAndLineSymmetricFigures","摺紙、剪紙展開作圖"),
    "junior_kx_1down_61_src22":("jh_數學1下_ThreeViewDrawings","積木三視圖作圖 1"),
    "junior_kx_1down_61_src23":("jh_數學1下_ThreeViewDrawings","積木三視圖作圖 2"),
    "junior_kx_1down_61_src31":("jh_數學1下_Polygons","五邊形對角線作圖"),
    "junior_kx_1down_61_src34":("jh_數學1下_PerpendicularBisectorsAndLineSymmetricFigures","對稱圖形作圖"),
}
def drawing_study_label(skill,operation):
    entry=_GENERATED_DRAWING_STUDIES.get(operation)
    return entry[1] if entry and entry[0]==skill else None

def variant(slot,seed,*,allow_drawing_study=False):
    from core.gencode.registered_operation_dispatch import dispatch_registered_operation
    from core.junior_kangxuan_12_candidate import DOMAIN_KEY as second_domain_key, SKILLS as second_skills

    skill=slot["skill_id"]
    current=card_catalog(skill).get(slot["source_anchor_id"])
    drawing_study = (allow_drawing_study and not slot["graded"] and drawing_study_label(skill,slot.get("operation")))
    if current != slot or (not slot["graded"] and not drawing_study):
        raise ValueError("junior_source_binding_unavailable")
    from core.junior_kangxuan_13_candidate import DOMAIN_KEY as third_domain_key, SKILLS as third_skills
    from core.junior_kangxuan_14_candidate import DOMAIN_KEY as fourth_domain_key, SKILLS as fourth_skills
    from core.junior_kangxuan_21_candidate import DOMAIN_KEY as factors_domain, SKILLS as factors_skills
    from core.junior_kangxuan_22_candidate import DOMAIN_KEY as cycles_domain, SKILLS as cycles_skills
    from core.junior_kangxuan_23_candidate import DOMAIN_KEY as fraction_domain, SKILLS as fraction_skills
    from core.junior_kangxuan_24_candidate import DOMAIN_KEY as exponent_domain, SKILLS as exponent_skills
    from core.junior_kangxuan_31_candidate import DOMAIN_KEY as linear_domain, SKILLS as linear_skills
    from core.junior_kangxuan_32_candidate import DOMAIN_KEY as equation_domain, SKILLS as equation_skills
    from core.junior_kangxuan_33_candidate import DOMAIN_KEY as application_domain, SKILLS as application_skills
    selected_domain=next((key for key,skills in (
        (second_domain_key,second_skills),(third_domain_key,third_skills),(fourth_domain_key,fourth_skills),(factors_domain,factors_skills),(cycles_domain,cycles_skills),(fraction_domain,fraction_skills),(exponent_domain,exponent_skills),(linear_domain,linear_skills),(equation_domain,equation_skills),(application_domain,application_skills)
    ) if skill in skills),DOMAIN_KEY)
    if skill.startswith("jh_數學3下_"):
        from core.junior_kangxuan_3down_runtime import domain_for_skill
        domain=domain_for_skill(skill)
        if domain is None:raise ValueError("junior_3down_domain_unavailable")
        selected_domain=domain.DOMAIN_KEY
    if skill.startswith("jh_數學3上_"):
        from core.junior_kangxuan_3up_runtime import domain_for_skill
        domain=domain_for_skill(skill)
        if domain is None:raise ValueError("junior_3up_domain_unavailable")
        selected_domain=domain.DOMAIN_KEY
    if skill.startswith("jh_數學2下_"):
        from core.junior_kangxuan_2down_runtime import domain_for_skill
        domain=domain_for_skill(skill)
        if domain is None:raise ValueError("junior_2down_domain_unavailable")
        selected_domain=domain.DOMAIN_KEY
    if skill.startswith("jh_數學2上_"):
        from core.junior_kangxuan_2up_runtime import domain_for_skill
        domain=domain_for_skill(skill)
        if domain is None:raise ValueError("junior_2up_domain_unavailable")
        selected_domain=domain.DOMAIN_KEY
    if skill.startswith("jh_數學1下_"):
        from core.junior_kangxuan_1down_runtime import domain_for_skill
        domain=domain_for_skill(skill)
        if domain is None:raise ValueError("junior_1down_domain_unavailable")
        selected_domain=domain.DOMAIN_KEY
    _,generated=dispatch_registered_operation(selected_domain,slot["operation"],seed=seed)
    if generated.get("component_id")!=slot["source_anchor_id"] or generated.get("problem_type_id")!=slot["operation"]:
        raise ValueError("junior_variant_identity_mismatch")
    if drawing_study:
        if generated.get("graded") is not False or generated.get("answer_type") != "drawing":
            raise ValueError("junior_drawing_study_contract_mismatch")
        generated.update(check_mode="ungraded_self_study", records_skill_mastery=False,
                         junior_reviewed_reference_only=True)
    return dict(generated,textbook_example_id=slot["textbook_example_id"],source_anchor_id=slot["source_anchor_id"])


def is_coordinate_drawing_study(question):
    if (not drawing_study_label(question.get("skill_id"),question.get("problem_type_id"))
            or question.get("check_mode") != "ungraded_self_study"):
        return False
    slot = card_catalog(question["skill_id"]).get(question.get("component_id")) or {}
    return (slot.get("graded") is False and slot.get("skill_id") == question["skill_id"]
            and slot.get("operation") == question["problem_type_id"]
            and slot.get("textbook_example_id") == question.get("textbook_example_id"))


def stages_for_card_variant(skill,operation,seed):
    from random import Random
    candidates=[row for row in card_catalog(skill).values() if row["graded"] and row["skill_id"]==skill
                and (row.get("mastery_type") or row["operation"])==operation]
    if not candidates:
        raise ValueError("junior_stage_type_unavailable")
    return variant(Random(seed).choice(candidates),seed)

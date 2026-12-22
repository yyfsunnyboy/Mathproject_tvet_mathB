"""Math3A Unit 05 candidate: reachable only in an explicit scratch Flask test app."""
from hashlib import sha256
import json
from pathlib import Path
from tempfile import gettempdir

from flask import current_app, g, has_app_context

DOMAIN="general_high.math3a_exponential_functions"
RELEASE_PROFILE=Path(__file__).resolve().parents[1]/"configs/general_high_math3a_u05_release_profile.json"
MANUAL_IDS=frozenset({2101491,2101492,2101494,2101495})
SKILLS=frozenset({"gh_ExponentialFunctionsAndTheirGraphs","gh_ApplicationsOfExponentialFunctions"})


def enabled():
    if not has_app_context() or not current_app.testing or current_app.config.get("MATH3A_U05_ISOLATED_CANDIDATE") is not True:
        return False
    from models import db

    expected=current_app.config.get("MATH3A_U05_ISOLATED_DB")
    if not expected:
        return False
    url=db.engine.url
    if url.drivername!="sqlite" or not url.database:
        return False
    path=Path(url.database).resolve()
    return (path==Path(expected).resolve() and path.name=="u05-candidate-runtime.sqlite"
            and path.is_relative_to(Path(gettempdir()).resolve()))


def _released_runtime():
    from core.registry.domain_operation_registry import get_domain_spec
    from core.registry.taxonomy_registry import get_confirmed_skill_binding

    if get_domain_spec(DOMAIN) is None or any(
            (get_confirmed_skill_binding(skill) or {}).get("fixed_domain_key")!=DOMAIN for skill in SKILLS):
        return None
    from core.domain.promoted.math3a_u05_exponential_functions.domain import PINS, planned_type
    from models import TextbookExample

    profile=json.loads(RELEASE_PROFILE.read_text(encoding="utf8"))
    if (profile.get("status")!="released" or set(profile["skills"])!=SKILLS or len(profile["worksheet"])!=15
            or (profile["curriculum"],profile["volume"],profile["unit"])!=(PINS["curriculum"],PINS["volume"],PINS["chapter"])):
        return None
    planned=[]
    for skill,stages in profile["skills"].items():
        for stage in ("basic","advanced"):
            planned.extend((sid,skill,spec["operation"]) for spec in stages[stage].values() for sid in spec["examples"])
    for slot in profile["worksheet"]:
        if slot["records_skill_mastery"] is not False:
            return None
        planned.append((slot["example"],slot["skill"],slot["type"]))
    pins=PINS["sources"]
    manual={str(sid) for sid in MANUAL_IDS}
    if (len(planned)!=28 or {str(sid) for sid,_,_ in planned}!=set(pins)-manual
            or any(pins[str(sid)]["skill"]!=skill or planned_type(sid)!=op for sid,skill,op in planned)):
        return None
    rows=TextbookExample.query.filter_by(source_curriculum=PINS["curriculum"],
                                        source_volume=PINS["volume"],source_chapter=PINS["chapter"]).all()
    if len(rows)!=32 or {str(row.id) for row in rows}!=set(pins):
        return None
    for row in rows:
        pin=pins[str(row.id)]
        if (row.source_section!=PINS["section"] or row.skill_id!=pin["skill"]
                or row.source_description!=pin["source_description"]
                or sha256(row.problem_text.encode("utf8")).hexdigest()!=pin["stem_sha256"]):
            return None
    profile["isolated_math3a_u05_candidate"]=True  # Reuse existing staged worksheet UI.
    profile["reviewed_math3a_u05_release"]=True
    return None,profile,{int(sid):pin["local_key"] for sid,pin in pins.items()}


def _verified_runtime():
    if not has_app_context():
        return None
    isolated=enabled()
    release=(not current_app.testing and not current_app.config.get("MATH3A_U05_ISOLATED_CANDIDATE")) or (
        isolated and current_app.config.get("MATH3A_U05_RELEASE_SMOKE") is True)
    if not isolated and not release:
        return None
    if "math3a_u05_runtime" in g:
        return g.math3a_u05_runtime
    g.math3a_u05_runtime=None
    if release:
        try:
            g.math3a_u05_runtime=_released_runtime()
        except (OSError,ValueError,TypeError,LookupError):
            current_app.logger.exception("Math3A U05 release provenance check failed")
        return g.math3a_u05_runtime
    path=current_app.config.get("MATH3A_U05_ISOLATED_SNAPSHOT")
    digest=current_app.config.get("MATH3A_U05_ISOLATED_SNAPSHOT_SHA256")
    if not path or not digest:
        return None
    from core.math3a_u05_candidate_binding import COVERAGE, ReviewedBinding
    from core.question_image_assets import parse_notes_dict
    from models import TextbookExample

    try:
        scope=COVERAGE["curriculum"],COVERAGE["volume"],COVERAGE["chapter"]
        binding=ReviewedBinding(path,expected_sha256=digest)
        identity=binding.db_identity()
        rows=TextbookExample.query.filter_by(source_curriculum=scope[0],source_volume=scope[1],source_chapter=scope[2]).all()
        if len(rows)!=len(identity) or {r.id for r in rows}!=set(identity):
            return None
        for row in rows:
            pin=identity[row.id]
            anchor=parse_notes_dict(row.notes).get("question_anchor")
            if (not isinstance(anchor,dict) or any(anchor.get(key)!=pin[key] for key in ("anchor_id","source_order"))
                    or any(getattr(row,key)!=pin[key] for key in ("skill_id","problem_text","source_description","problem_type"))):
                return None
        by_id=binding.label_keys_by_id()
        profile={"curriculum":scope[0],"volume":scope[1],"unit":scope[2],"isolated_math3a_u05_candidate":True,
                 "status":"isolated_not_released","skills":COVERAGE["skills"],"worksheet":COVERAGE["worksheet"]}
        g.math3a_u05_runtime=(binding,profile,by_id)
    except (OSError,ValueError,TypeError,LookupError):
        current_app.logger.exception("Math3A U05 candidate provenance check failed")
    return g.math3a_u05_runtime


def catalog():
    loaded=_verified_runtime()
    return loaded[1] if loaded else None


def manual_plot_pin(sid):
    """An authenticated U05 scratch/released scope must match before manual plot delivery."""
    loaded=_verified_runtime() if sid in MANUAL_IDS else None
    if not loaded:
        return None
    binding,profile,_=loaded
    if profile.get("reviewed_math3a_u05_release"):
        from core.domain.promoted.math3a_u05_exponential_functions.domain import PINS
        pin=PINS["sources"].get(str(sid))
        return dict(pin,volume=PINS["volume"],chapter=PINS["chapter"]) if pin else None
    identity=binding.db_identity().get(sid)
    return dict(identity,stem_sha256=sha256(identity["problem_text"].encode("utf8")).hexdigest(),
                volume=profile["volume"],chapter=profile["unit"]) if identity else None


def staged(skill):
    profile=catalog() if skill in SKILLS else None
    routes,operations={},{}
    if profile:
        for stage in ("basic","advanced"):
            for mastery,spec in profile["skills"][skill][stage].items():
                routes[mastery]=(stage,tuple(f"src_{sid}" for sid in spec["examples"]))
                operations[mastery]=spec["operation"]
        for slot in profile["worksheet"]:
            if slot["skill"]==skill:
                routes[slot["mastery_type"]]=("assessment",(f"src_{slot['example']}",))
                operations[slot["mastery_type"]]=slot["type"]
    return routes,operations


def generate(skill,component,seed,*,operation=None):
    from core.math3a_u05_candidate_binding import COVERAGE

    loaded=_verified_runtime() if skill in SKILLS else None
    if not loaded or not isinstance(component,str) or not component.startswith("src_"):
        raise ValueError("Math3A U05 isolated candidate unavailable")
    binding,profile,by_id=loaded
    sid=int(component.removeprefix("src_"))
    key=by_id.get(sid)
    if not key or sid in MANUAL_IDS or component!=f"src_{sid}":
        raise ValueError("Math3A U05 source outside pinned scope")
    expected=COVERAGE["sources"][key]
    if skill!=expected["skill_id"] or (operation is not None and operation!=expected["operation"]):
        raise ValueError("Math3A U05 operation ownership mismatch")
    if profile.get("reviewed_math3a_u05_release"):
        from core.gencode.registered_operation_dispatch import dispatch_registered_operation

        _,result=dispatch_registered_operation(DOMAIN,expected["operation"],seed=seed,
                                 constraints={"source_id":sid,"skill_id":skill})
        return result
    result=binding.build_local(key,0 if seed is None else seed)
    result.update(source_kind="gencode_isolated_candidate",graded=True,reuse_textbook_image=False)
    contract=result["answer_contract"]
    result["answer_type"]=contract["answer_type"]
    result["correct_answer"]=result["answer"]
    return result


def is_question(question):
    return (question.get("skill_id") in SKILLS
            and str(question.get("problem_type_id","")).startswith("m3a_u05_"))


def is_verified_question(question):
    if not is_question(question):
        return False
    from core.math3a_u05_candidate_binding import COVERAGE

    loaded=_verified_runtime()
    sid=question.get("textbook_example_id")
    if not loaded or type(sid) is not int or sid in MANUAL_IDS:
        return False
    key=loaded[2].get(sid)
    expected=COVERAGE["sources"].get(key)
    if loaded[1].get("reviewed_math3a_u05_release"):
        from core.domain.promoted.math3a_u05_exponential_functions.domain import CHECKER
        if (question.get("answer_contract") or {}).get("checker_key")!=CHECKER:
            return False
    return bool(expected and question.get("component_id")==f"src_{sid}"
                and question["skill_id"]==expected["skill_id"]
                and question["problem_type_id"]==expected["operation"])


def grade(question,submitted):
    profile=catalog() if is_question(question) else None
    if not profile or not is_verified_question(question):
        return None
    from agent_domains_candidate.math3a_u05_exponential_functions import checkers

    if profile.get("reviewed_math3a_u05_release"):
        from core.domain.promoted.math3a_u05_exponential_functions.domain import grade_verified_details
        try:
            verdict,parts=grade_verified_details(question,submitted)
        except (OSError,TypeError,LookupError,ValueError):
            return None
    else:
        verdict,parts=checkers.grade_details(question,submitted)
    from core.math3a_external_qa_runtime_adapter import adapt_grade

    return adapt_grade("u05", question, submitted, {"correct":verdict,"per_part_results":parts,
            "result":"答對了！" if verdict else "還不對，可以再試一次。"})

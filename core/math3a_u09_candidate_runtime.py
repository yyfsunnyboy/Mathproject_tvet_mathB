"""Math3A Unit 09 exact isolated or registered-release runtime."""
from hashlib import sha256
import json
from pathlib import Path
from tempfile import gettempdir

from flask import current_app, g, has_app_context

DOMAIN="general_high.math3a_vector_operations"
RELEASE_PROFILE=Path(__file__).resolve().parents[1]/"configs/general_high_math3a_u09_release_profile.json"
SKILLS=frozenset({"gh_VectorDotProduct","gh_OrthogonalProjection","gh_CauchySchwarzInequality","gh_AngleBetweenTwoLines"})
MANUAL_IDS=frozenset({2101654,2101669})


def enabled():
    if not has_app_context() or not current_app.testing or current_app.config.get("MATH3A_U09_ISOLATED_CANDIDATE") is not True:
        return False
    from models import db

    expected=current_app.config.get("MATH3A_U09_ISOLATED_DB")
    if not expected:
        return False
    url=db.engine.url
    if url.drivername!="sqlite" or not url.database:
        return False
    path=Path(url.database).resolve()
    return (path==Path(expected).resolve() and path.name=="u09-candidate-runtime.sqlite"
            and path.is_relative_to(Path(gettempdir()).resolve()))


def _released_runtime():
    from core.registry.domain_operation_registry import get_domain_spec
    from core.registry.taxonomy_registry import get_confirmed_skill_binding

    if get_domain_spec(DOMAIN) is None or any(
            (get_confirmed_skill_binding(skill) or {}).get("fixed_domain_key")!=DOMAIN for skill in SKILLS):
        return None
    from core.domain.promoted.math3a_u09_vector_operations.domain import PINS, planned_type
    from models import TextbookExample

    profile=json.loads(RELEASE_PROFILE.read_text(encoding="utf8"))
    if (profile.get("status")!="released" or set(profile["skills"])!=SKILLS or len(profile["worksheet"])!=18
            or (profile["curriculum"],profile["volume"],profile["unit"])!=(PINS["curriculum"],PINS["volume"],PINS["chapter"])):
        return None
    planned=[]
    for skill,stages in profile["skills"].items():
        for stage in ("basic","advanced"):
            planned.extend((sid,skill,spec["operation"]) for spec in stages[stage].values() for sid in spec["examples"])
    pins=PINS["sources"]
    for index,slot in enumerate(profile["worksheet"], start=30):
        if (slot["records_skill_mastery"] is not False or slot["source_order"] != index
                or pins[str(slot["example"])]["source_order"] != index):
            return None
        planned.append((slot["example"],slot["skill"],slot["type"]))
    for skill,stages in profile["skills"].items():
        for stage in ("basic","advanced"):
            for mastery,spec in stages[stage].items():
                if len(spec["examples"]) != 1 or mastery != spec["operation"]:
                    return None
                sid=spec["examples"][0]
                order=pins[str(sid)]["source_order"]
                if not 1 <= order <= 29 or pins[str(sid)]["stage"] != stage or spec["source_order"] != order:
                    return None
    if (len(planned)!=45 or {str(sid) for sid,_,_ in planned}!=set(pins)-{str(sid) for sid in MANUAL_IDS}
            or any(pins[str(sid)]["skill"]!=skill or planned_type(sid)!=op for sid,skill,op in planned)):
        return None
    rows=TextbookExample.query.filter_by(source_curriculum=PINS["curriculum"],
                                        source_volume=PINS["volume"],source_chapter=PINS["chapter"]).all()
    if len(rows)!=47 or {str(row.id) for row in rows}!=set(pins):
        return None
    for row in rows:
        pin=pins[str(row.id)]
        if (row.source_section!=PINS["section"] or row.skill_id!=pin["skill"]
                or row.source_description!=pin["source_description"]
                or sha256(row.problem_text.encode("utf8")).hexdigest()!=pin["stem_sha256"]):
            return None
    profile["isolated_math3a_u09_candidate"]=True  # Reuse existing staged worksheet UI.
    profile["reviewed_math3a_u09_release"]=True
    return None,profile,{int(sid):pin["local_key"] for sid,pin in pins.items()}


def _verified_runtime():
    if not has_app_context():
        return None
    isolated=enabled()
    release=(not current_app.testing and not current_app.config.get("MATH3A_U09_ISOLATED_CANDIDATE")) or (
        isolated and current_app.config.get("MATH3A_U09_RELEASE_SMOKE") is True)
    if not isolated and not release:
        return None
    if "math3a_u09_runtime" in g:
        return g.math3a_u09_runtime
    g.math3a_u09_runtime=None
    if release:
        try:
            g.math3a_u09_runtime=_released_runtime()
        except (OSError,ValueError,TypeError,LookupError):
            current_app.logger.exception("Math3A U09 release provenance check failed")
        return g.math3a_u09_runtime
    path=current_app.config.get("MATH3A_U09_ISOLATED_SNAPSHOT")
    digest=current_app.config.get("MATH3A_U09_ISOLATED_SNAPSHOT_SHA256")
    if not path or not digest:
        return None
    from core.math3a_u09_candidate_binding import COVERAGE, ReviewedBinding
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
            if (row.source_section!="9.平面向量的運算" or not isinstance(anchor,dict) or any(anchor.get(key)!=pin[key] for key in ("anchor_id","source_order"))
                    or any(getattr(row,key)!=pin[key] for key in ("skill_id","problem_text","source_description","problem_type"))):
                return None
        by_id=binding.label_keys_by_id()
        profile={"curriculum":scope[0],"volume":scope[1],"unit":scope[2],"isolated_math3a_u09_candidate":True,
                 "status":"isolated_not_released","skills":COVERAGE["skills"],"worksheet":COVERAGE["worksheet"]}
        g.math3a_u09_runtime=(binding,profile,by_id)
    except (OSError,ValueError,TypeError,LookupError):
        current_app.logger.exception("Math3A U09 candidate provenance check failed")
    return g.math3a_u09_runtime


def catalog():
    loaded=_verified_runtime()
    return loaded[1] if loaded else None


def manual_plot_pin(sid):
    """An authenticated U09 scratch/released scope must match before manual plot delivery."""
    loaded=_verified_runtime() if sid in MANUAL_IDS else None
    if not loaded:
        return None
    binding,profile,_=loaded
    if profile.get("reviewed_math3a_u09_release"):
        from core.domain.promoted.math3a_u09_vector_operations.domain import PINS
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


def _source_plan(profile, key):
    if profile.get("reviewed_math3a_u09_release"):
        from core.domain.promoted.math3a_u09_vector_operations.domain import PINS

        return PINS["sources"].get(key)
    from core.math3a_u09_candidate_binding import COVERAGE

    return COVERAGE["sources"].get(key)


def generate(skill,component,seed,*,operation=None):
    loaded=_verified_runtime() if skill in SKILLS else None
    if not loaded or not isinstance(component,str) or not component.startswith("src_"):
        raise ValueError("Math3A U09 isolated candidate unavailable")
    binding,profile,by_id=loaded
    sid=int(component.removeprefix("src_"))
    key=by_id.get(sid)
    if not key or sid in MANUAL_IDS or component!=f"src_{sid}":
        raise ValueError("Math3A U09 source outside pinned scope")
    expected=_source_plan(profile,key)
    if not expected or skill!=expected["skill_id"] or (operation is not None and operation!=expected["operation"]):
        raise ValueError("Math3A U09 operation ownership mismatch")
    if profile.get("reviewed_math3a_u09_release"):
        from core.gencode.registered_operation_dispatch import dispatch_registered_operation

        _,result=dispatch_registered_operation(DOMAIN,expected["operation"],seed=seed,
                                 constraints={"source_id":sid,"skill_id":skill})
        return _display_question(result)
    result=binding.build_local(key,0 if seed is None else seed)
    result.update(source_kind="gencode_isolated_candidate",graded=True,reuse_textbook_image=False)
    contract=result["answer_contract"]
    result["answer_type"]=contract["answer_type"]
    result["correct_answer"]=result["answer"]
    return _display_question(result)


def _display_question(result):
    """Omit a coefficient of 1 or -1 before a vector in the delivered stem."""
    from core.gencode.resources.rational_display import sanitize_trivial_vector_coefficients

    displayed = dict(result)
    for field in ("question_text", "new_question_text"):
        if isinstance(displayed.get(field), str):
            displayed[field] = sanitize_trivial_vector_coefficients(displayed[field])
    return displayed


def is_question(question):
    return (question.get("skill_id") in SKILLS
            and str(question.get("problem_type_id","")).startswith("m3a_u09_"))


def is_verified_question(question):
    if not is_question(question):
        return False
    loaded=_verified_runtime()
    sid=question.get("textbook_example_id")
    if not loaded or type(sid) is not int or sid in MANUAL_IDS:
        return False
    key=loaded[2].get(sid)
    expected=_source_plan(loaded[1],key)
    if loaded[1].get("reviewed_math3a_u09_release"):
        from core.domain.promoted.math3a_u09_vector_operations.domain import CHECKER
        if (question.get("answer_contract") or {}).get("checker_key")!=CHECKER:
            return False
    return bool(expected and question.get("component_id")==f"src_{sid}"
                and question["skill_id"]==expected["skill_id"]
                and question["problem_type_id"]==expected["operation"])


def grade(question,submitted):
    profile=catalog() if is_question(question) else None
    if not profile or not is_verified_question(question):
        return None
    if profile.get("reviewed_math3a_u09_release"):
        from core.domain.promoted.math3a_u09_vector_operations.domain import grade_verified_details
        try:
            verdict,parts=grade_verified_details(question,submitted)
        except (OSError,TypeError,LookupError,ValueError):
            return None
    else:
        from core.math3a_u09_candidate_binding import grade_local

        verdict,parts=grade_local(question,submitted)
    return {"correct":verdict,"per_part_results":parts,
            "result":"答對了！" if verdict else "還不對，可以再試一次。"}

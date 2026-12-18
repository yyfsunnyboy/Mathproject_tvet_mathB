from pathlib import Path
from types import ModuleType, SimpleNamespace
import json
import sys

import pytest

from core import general_high_practice_policy as policy
from core.fixed_textbook_practice import stem_sha256
from core.gencode import runtime_skill_wrapper as wrapper

SID = "gh_AcuteAngleTrigonometricRatios"
SRC = 2101218
STEM = "Reviewed source"
LABEL = "隨堂練習 1"
KIND = "lesson_verified_late"
OP = "gh_math2_special_sines_and_inverse_angle"


@pytest.fixture
def trial(tmp_path, monkeypatch, request):
    multiple = getattr(request, "param", False)
    sid, src, operation = (
        ("gh_BasicTrigonometricIdentities", 2101231, "gh_math2_trig_complement_identity_select")
        if multiple else (SID, SRC, OP)
    )
    from app import create_app
    from config import Config
    from core import practice_type_rotation
    from core.generator_route_resolver import RuntimeRouteDecision
    from core import generator_route_resolver as practice
    from core.gencode import skill_fixed_domain_authority
    from models import SkillCurriculum, SkillInfo, TextbookExample, User, db

    monkeypatch.setenv("MATHPROJECT_MATH2_ISOLATED_PREVIEW", "1")
    monkeypatch.delenv("MATHPROJECT_MATH2_LATE_STAGED", raising=False)
    monkeypatch.setenv("SEED_DB_ONLY", "1")
    monkeypatch.setenv("SECRET_KEY", "isolated-late-math2-stage-test-key")
    dbpath = tmp_path / "isolated.db"
    uri = f"sqlite:///{dbpath.as_posix()}"
    monkeypatch.setenv("MATHPROJECT_DATABASE_URI", uri)
    monkeypatch.setattr(Config, "SQLALCHEMY_DATABASE_URI", uri)

    caches = (policy._profiles, policy._catalog, policy._late_stage_profiles, policy._validated_routes)
    for cache in caches:
        cache.cache_clear()

    chapter_unit = next(u for u in policy._profiles() if u["volume"] == "數學2" and u["unit"].startswith("單元10"))
    chapter = chapter_unit["unit"]
    fixture = {"schema":1, "units":[{"curriculum":"general", "volume":"數學2", "unit":chapter,
        "worksheet":[], "skills":{sid:{"domain":"test.late", "basic":{KIND:{"operation":operation,"examples":[src]}},
        "advanced":{}, "sources":{str(src):{"role":"lesson", "source_sha256":stem_sha256(STEM),"source_label":LABEL}}}}}]}
    real_read = Path.read_text

    def config_read(path, *args, **kwargs):
        if path.name == "general_high_math2_late_staged.json":
            return json.dumps(fixture)
        if path.name == "gencode_promoted_capabilities.json":
            data = json.loads(real_read(path, *args, **kwargs))
            data["domains"]["test.late"] = {"skill_bindings":{sid:{"default_curriculum_profile":"general_high"}}}
            return json.dumps(data)
        return real_read(path, *args, **kwargs)

    monkeypatch.setattr(Path, "read_text", config_read)
    fallback_resolve = skill_fixed_domain_authority.resolve_domain_authority
    monkeypatch.setattr(skill_fixed_domain_authority, "resolve_domain_authority",
        lambda requested_sid, *a, **kw: SimpleNamespace(binding_status="confirmed",curriculum_profile="general_high",
          fixed_domain_key="test.late",selected_operation=operation)
        if requested_sid == sid else fallback_resolve(requested_sid,*a,**kw))
    spec = {"component_id":f"src_{src}", "textbook_example_id":src,"problem_type_id":operation}
    fallback_pool = practice_type_rotation.get_practice_type_pool
    monkeypatch.setattr(practice_type_rotation, "get_practice_type_pool",
        lambda requested_sid, *a, **kw: {operation:[spec]} if requested_sid == sid else fallback_pool(requested_sid,*a,**kw))

    def generate(level=1, seed=None, **kw):
        return wrapper.dispatch_generate(sid,[spec["component_id"]],[spec],v3_package_root="fixture",level=level,seed=seed,**kw)

    original_router = wrapper._load_v3_skill_router
    def fixture_router(skill, root):
        if skill != sid:
            return original_router(skill, root)

        def payload(**kw):
            base = {"component_id":kw["component_id"],"problem_type_id":operation,
                "skill_id":sid,"question_text":"Compute 2+3.","answer_type":"rational","answer":"5",
                "correct_answer":"5","checker":"rational_checker","textbook_example_id":src}
            if multiple:
                options = [{"key": key, "label": key, "text": f"Statement {key}"} for key in "ABCDE"]
                base.update(question_text="Select every true statement.", answer_type="multi_choice",
                    presentation_mode="multi_choice", answer=["A","E"], correct_answer=["A","E"],
                    choices=options, checker="choice_label_checker",
                    answer_contract={"answer_type":"multi_choice","presentation_mode":"multi_choice",
                                     "checker":"choice_label_checker","choices":options})
            return base

        return SimpleNamespace(generate=payload)
    monkeypatch.setattr(wrapper, "_load_v3_skill_router", fixture_router)
    # The published candidate now has a real facade file in this checkout.
    # get_skill() reloads cached modules if this mtime marker is missing.
    facade = ModuleType(f"skills.{sid}")
    facade_file = Path(__file__).resolve().parents[1] / "skills" / f"{sid}.py"
    if facade_file.is_file():
        facade.__file__ = str(facade_file)
        facade.__runtime_mtime_ns__ = facade_file.stat().st_mtime_ns
    facade.generate = generate
    facade.GENERATOR_KEYS = [spec["component_id"]]
    facade.GENERATOR_SPECS = [spec]
    facade.check_calls = []

    def check(answer, expected, question_payload=None):
        facade.check_calls.append((answer, expected, question_payload))
        return wrapper.check_answer(answer, expected, payload=question_payload)

    facade.check = check
    monkeypatch.setitem(sys.modules, facade.__name__, facade)
    original_decision = practice.resolve_runtime_route_decision
    monkeypatch.setattr(practice, "resolve_runtime_route_decision",
        lambda **kw: RuntimeRouteDecision(mode="v3", skill_id=sid, module=facade, wrapper_loaded=True)
        if kw["skill_id"] == sid else original_decision(**kw))
    app = create_app(production=True)
    app.config.update(TESTING=True, SESSION_COOKIE_SECURE=False)
    with app.app_context():
        assert Path(db.engine.url.database) == dbpath
        user = User(username="isolated_late_math2", password_hash="unused", role="student", curriculum_code="general")
        db.session.add(user)
        db.session.add(SkillInfo(skill_id=sid,skill_en_name=sid,skill_ch_name=sid,category="test",
            description="test",gemini_prompt="test",is_active=True))
        db.session.add(SkillCurriculum(skill_id=sid,curriculum="general",grade=1,volume="數學2",
            chapter=chapter,section=chapter,display_order=1))
        db.session.add(TextbookExample(id=src,skill_id=sid,source_curriculum="general",
            source_volume="數學2",source_chapter=chapter,source_section=chapter,source_description=LABEL,problem_text=STEM,problem_type="calculation"))
        db.session.commit()
        uid=user.id
    client=app.test_client()
    with client.session_transaction() as sess:
        sess.update(_user_id=str(uid),_fresh=True,current_curriculum="general")
    yield app, client, chapter_unit, generate
    for cache in caches:
        cache.cache_clear()


def test_late_stage_gate_uses_student_question_and_grade_routes(trial, monkeypatch):
    from models import db, TextbookExample

    app, client, chapter_unit, generate = trial
    with app.test_request_context():
        assert policy.general_high_stage_routes(SID) == {}
        with pytest.raises(RuntimeError, match="late_math2_candidate_not_released"):
            generate(component_id=f"src_{SRC}")
    monkeypatch.setenv("MATHPROJECT_MATH2_LATE_STAGED", "1")
    policy._catalog.cache_clear()
    args={"skill":SID,"mode":"type_rotation","level":1}
    q=client.get("/get_next_question",query_string=args)
    assert q.status_code==200, q.get_json()
    payload=q.get_json()
    assert payload.get("mastery_problem_type_id")==KIND, payload
    assert payload["practice_stage"]=="basic"
    assert payload["component_id"]==f"src_{SRC}" and payload["question_text"]=="Compute 2+3."
    assert "correct_answer" not in payload
    request = {"skill_id":SID,"question_uid":payload["question_uid"]}
    wrong = client.post("/check_answer", json={**request,"answer":"6"})
    assert wrong.status_code == 200 and not wrong.get_json()["correct"]
    outcome=client.post("/check_answer",json={**request,"answer":"5"})
    assert outcome.get_json()["correct"], outcome.get_json()
    calls = sys.modules[f"skills.{SID}"].check_calls
    assert [(str(answer), str(expected)) for answer,expected,_ in calls] == [("6","5"),("5","5")]
    assert all(contract["problem_type_id"] == OP for _,_,contract in calls)
    with app.app_context():
        assert policy.general_high_chapter_preview("數學2",chapter_unit["unit"]) is chapter_unit
        source=db.session.get(TextbookExample,SRC)
        source.problem_text="Changed without review"
        db.session.commit()
        assert policy.general_high_stage_routes(SID) == {}
        with pytest.raises(RuntimeError, match="late_math2_candidate_not_released"):
            generate(component_id=f"src_{SRC}")
    denied=client.get("/get_next_question",query_string={**args,"component_id":f"src_{SRC}"})
    assert denied.status_code != 200 or denied.get_json().get("component_id") != f"src_{SRC}"


def test_candidate_identity_is_reserved_for_general_high_late_id_range():
    assert policy.is_late_math2_candidate_component("gh_GeneralizedAngle", "src_2101255")
    assert policy.is_late_math2_candidate_component("gh_SineLaw", "src_2101342")
    assert not policy.is_late_math2_candidate_component("gh_DefinitionOfRadianMeasure", "src_2101343")
    assert not policy.is_late_math2_candidate_component("vh_example", "src_2101218")
    assert not policy.is_late_math2_candidate_component("gh_Sequence", "src_12681")

@pytest.mark.parametrize("trial", [True], indirect=True)
def test_reviewed_u10_staged_multiselect_checks_all_issued_labels(trial, monkeypatch):
    _, client, _, _ = trial
    monkeypatch.setenv("MATHPROJECT_MATH2_LATE_STAGED", "1")
    policy._catalog.cache_clear()
    sid = "gh_BasicTrigonometricIdentities"
    args = {"skill": sid, "mode": "type_rotation", "level": 1}
    q = client.get("/get_next_question", query_string=args)
    assert q.status_code == 200, q.get_json()
    item = q.get_json()
    assert item["component_id"] == "src_2101231"
    assert item["presentation_mode"] == "multi_choice"
    assert [choice["label"] for choice in item["choices"]] == list("ABCDE")
    assert "correct_answer" not in item

    common = {"skill_id":sid, "question_uid":item["question_uid"]}
    for answer in (["A"], ["E","A","A"], ["E","A","B"], ["E","A","F"], "Statement E"):
        response = client.post("/check_answer", json={**common,"answer":answer})
        assert response.status_code == 200 and not response.get_json()["correct"], response.get_json()
    passed = client.post("/check_answer", json={**common,"answers":["E","A"]})
    assert passed.status_code == 200 and passed.get_json()["correct"], passed.get_json()


def test_staging_facade_smoke_does_not_require_live_inventory(trial, monkeypatch):
    from core import practice_type_rotation

    app, _, _, generate = trial
    monkeypatch.setenv("MATHPROJECT_MATH2_LATE_STAGED", "1")
    policy._catalog.cache_clear()

    def missing_inventory(*args, **kwargs):
        raise LookupError("candidate is present only in the staging facade")

    monkeypatch.setattr(practice_type_rotation, "get_practice_type_pool", missing_inventory)
    with app.test_request_context():
        assert policy.general_high_stage_routes(SID) == {}
        component = f"src_{SRC}"
        assert generate(component_id=component)["component_id"] == component
        for source, operation in ((SRC+1,OP),(SRC,"other_operation")):
            spec = {"component_id":component,"textbook_example_id":source,"problem_type_id":operation}
            with pytest.raises(RuntimeError, match="late_math2_candidate_not_released"):
                wrapper.dispatch_generate(SID,[component],[spec],v3_package_root="fixture",component_id=component)

def test_compiled_style_router_can_choose_concrete_candidate_without_explicit_id(trial, monkeypatch):
    app, _, _, facade = trial
    monkeypatch.setenv("MATHPROJECT_MATH2_LATE_STAGED", "1")
    policy._catalog.cache_clear()
    component = f"src_{SRC}"
    namespace = {"component":component,"operation":OP,"skill":SID}
    program = """
def generate(level=1, seed=None, component_id=None, **kwargs):
    actual = component_id or component
    return {"component_id": actual, "problem_type_id": operation, "skill_id": skill}
"""
    exec(compile(program, "staging_router/__init__.py", "exec"), namespace)
    monkeypatch.setattr(wrapper, "_load_v3_skill_router",
        lambda *_: SimpleNamespace(generate=namespace["generate"]))
    with app.test_request_context():
        assert facade(seed=42)["component_id"] == component
        assert facade(seed=42,component_id=component)["component_id"] == component
        for invalid in ("src_2101219","legacy_component",""):
            namespace["component"] = invalid
            with pytest.raises(RuntimeError,match="unverified_late_math2_candidate_payload"):
                facade(seed=42)
        namespace["component"] = component
        namespace["operation"] = "wrong_operation"
        with pytest.raises(RuntimeError,match="unverified_late_math2_candidate_payload"):
            facade(seed=42)
        namespace["operation"] = OP
        namespace["skill"] = "gh_different_skill"
        with pytest.raises(RuntimeError,match="unverified_late_math2_candidate_payload"):
            facade(seed=42)

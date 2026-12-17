from pathlib import Path
from types import SimpleNamespace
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
def trial(tmp_path, monkeypatch):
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
        "worksheet":[], "skills":{SID:{"domain":"test.late", "basic":{KIND:{"operation":OP,"examples":[SRC]}},
        "advanced":{}, "sources":{str(SRC):{"role":"lesson", "source_sha256":stem_sha256(STEM),"source_label":LABEL}}}}}]}
    real_read = Path.read_text

    def config_read(path, *args, **kwargs):
        if path.name == "general_high_math2_late_staged.json":
            return json.dumps(fixture)
        if path.name == "gencode_promoted_capabilities.json":
            data = json.loads(real_read(path, *args, **kwargs))
            data["domains"]["test.late"] = {"skill_bindings":{SID:{"default_curriculum_profile":"general_high"}}}
            return json.dumps(data)
        return real_read(path, *args, **kwargs)

    monkeypatch.setattr(Path, "read_text", config_read)
    fallback_resolve = skill_fixed_domain_authority.resolve_domain_authority
    monkeypatch.setattr(skill_fixed_domain_authority, "resolve_domain_authority",
        lambda sid, *a, **kw: SimpleNamespace(binding_status="confirmed",curriculum_profile="general_high",
          fixed_domain_key="test.late",selected_operation=OP) if sid == SID else fallback_resolve(sid,*a,**kw))
    spec = {"component_id":f"src_{SRC}", "textbook_example_id":SRC,"problem_type_id":OP}
    fallback_pool = practice_type_rotation.get_practice_type_pool
    monkeypatch.setattr(practice_type_rotation, "get_practice_type_pool",
        lambda sid, *a, **kw: {OP:[spec]} if sid == SID else fallback_pool(sid,*a,**kw))

    def generate(level=1, seed=None, **kw):
        return wrapper.dispatch_generate(SID,[spec["component_id"]],[spec],v3_package_root="fixture",level=level,seed=seed,**kw)

    original_router = wrapper._load_v3_skill_router
    def fixture_router(skill, root):
        return SimpleNamespace(generate=lambda **kw: {"component_id":kw["component_id"],"problem_type_id":OP,
            "skill_id":SID,"question_text":"Compute 2+3.","answer_type":"rational","answer":"5",
            "correct_answer":"5","checker":"rational_checker","textbook_example_id":SRC}) if skill == SID else original_router(skill, root)
    monkeypatch.setattr(wrapper, "_load_v3_skill_router", fixture_router)
    facade = SimpleNamespace(generate=generate, check=lambda answer, expected, *a, **kw: str(answer) == str(expected), GENERATOR_KEYS=[spec["component_id"]], GENERATOR_SPECS=[spec])
    monkeypatch.setitem(sys.modules, f"skills.{SID}", facade)
    original_decision = practice.resolve_runtime_route_decision
    monkeypatch.setattr(practice, "resolve_runtime_route_decision",
        lambda **kw: RuntimeRouteDecision(mode="v3", skill_id=SID, module=facade, wrapper_loaded=True)
        if kw["skill_id"] == SID else original_decision(**kw))
    app = create_app(production=True)
    app.config.update(TESTING=True, SESSION_COOKIE_SECURE=False)
    with app.app_context():
        assert Path(db.engine.url.database) == dbpath
        user = User(username="isolated_late_math2", password_hash="unused", role="student", curriculum_code="general")
        db.session.add(user)
        db.session.add(SkillInfo(skill_id=SID,skill_en_name=SID,skill_ch_name=SID,category="test",
            description="test",gemini_prompt="test",is_active=True))
        db.session.add(SkillCurriculum(skill_id=SID,curriculum="general",grade=1,volume="數學2",
            chapter=chapter,section=chapter,display_order=1))
        db.session.add(TextbookExample(id=SRC,skill_id=SID,source_curriculum="general",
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
    assert "correct_answer" not in payload
    request = {"skill_id":SID,"question_uid":payload["question_uid"]}
    wrong = client.post("/check_answer", json={**request,"answer":"6"})
    assert wrong.status_code == 200 and not wrong.get_json()["correct"]
    outcome=client.post("/check_answer",json={**request,"answer":"5"})
    assert outcome.get_json()["correct"], outcome.get_json()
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
    assert not policy.is_late_math2_candidate_component("vh_example", "src_2101218")
    assert not policy.is_late_math2_candidate_component("gh_Sequence", "src_12681")

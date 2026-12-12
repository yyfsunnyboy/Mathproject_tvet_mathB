"""B2 reuses the tested B1 stage UI without changing the mastery ledger schema."""
from importlib import import_module
from pathlib import Path

import pytest

from core.b1_practice_stages import LABELS, _b2_archived_stages, is_staged_skill, pick_stage
from core.practice_type_mastery import get_skill_type_progress, list_required_problem_types, normalize_type_id

B2 = "vh_數學B2_"
SKILLS = sorted(p.stem for p in (Path(__file__).resolve().parents[1] / "skills").glob(B2 + "*.py"))


def test_b2_inventory_is_exactly_partitioned_and_empty_stages_skip():
    assert len(SKILLS) == 42
    for sid in SKILLS:
        registry = set(list_required_problem_types(sid))
        assert is_staged_skill(sid) and registry
        p = get_skill_type_progress(0, sid)
        assigned = [pt for stage in p["stages"] for pt in stage["types"]]
        assert [stage["label"] for stage in p["stages"]] == list(LABELS.values())
        assert len(assigned) == len(registry) == p["total_types"]
        assert set(assigned) == registry
        assert pick_stage(p["stages"]) == next(stage for stage in p["stages"] if stage["total"])
        for stage in p["stages"]:
            if not stage["total"]:
                assert not stage["unlocked"] and not stage["complete"]
                assert pick_stage(p["stages"], stage["id"]) is None
    assert not is_staged_skill(B2+"SubSection_1_4_1")
    assert not is_staged_skill("vh_數學B3_SubSection_4_1_1")


@pytest.fixture
def student_app(tmp_path, monkeypatch):
    from app import create_app
    from config import Config
    from models import SkillInfo, User, db

    monkeypatch.setattr(Config, "SQLALCHEMY_DATABASE_URI", f"sqlite:///{tmp_path / 'b2-stage.db'}")
    app = create_app()
    app.config.update(TESTING=True)
    with app.app_context():
        user = User(username="staged_b2", password_hash="x", role="student", curriculum_code="vocational")
        db.session.add(user)
        for sid in SKILLS:
            db.session.add(SkillInfo(skill_id=sid, skill_en_name=sid, skill_ch_name=sid,
                                     category="fixture", description="fixture", gemini_prompt="fixture", is_active=True))
        db.session.flush()
        uid = user.id
        db.session.commit()
    client = app.test_client()
    with client.session_transaction() as sess:
        sess.update(_user_id=str(uid), _fresh=True)
    return app, client, uid


def test_student_can_open_every_b2_card_and_receive_its_first_type(student_app):
    app, client, uid = student_app
    for sid in SKILLS:
        with app.app_context():
            stages = get_skill_type_progress(uid, sid)["stages"]
            expected = pick_stage(stages)
        page = client.get(f"/practice/{sid}")
        body = page.get_data(as_text=True)
        assert page.status_code == 200 and 'id="b1-stage-panel"' in body, sid
        for stage in stages:
            assert f"{stage['label']} 0/{stage['total']}" in body, sid
        served = client.get("/get_next_question", query_string={
            "skill": sid, "mode": "type_rotation", "gen_seed": 7, "level": 1,
        })
        q = served.get_json()
        assert served.status_code == 200 and q["practice_stage"] == expected["id"], (sid, q)
        assert normalize_type_id(q["problem_type_id"]) == expected["types"][0], (sid, q)


def test_real_source_takes_precedence_over_archive_not_the_choice_count(student_app):
    from core.practice_type_rotation import get_practice_type_pool
    from models import TextbookExample, db

    app, _, uid = student_app
    sid = B2 + "SubSection_3_2_2"
    with app.app_context():
        target = [(pt, row) for pt, rows in get_practice_type_pool(sid).items()
                  for row in rows if row["textbook_example_id"] == 11821]
        assert len(target) == 1  # If ownership is revisited, choose an equivalent source fixture.
        pt = normalize_type_id(target[0][0])
        assert "assessment" in _b2_archived_stages()[11821]
        assert pt in get_skill_type_progress(uid, sid)["stages"][2]["types"]
        # Local explicit source metadata wins for this record, not choice format.
        related = get_practice_type_pool(sid)[target[0][0]]
        for row in related:
            db.session.add(TextbookExample(id=row["textbook_example_id"], skill_id=sid,
                                          source_curriculum="vocational", source_volume="數學B2",
                                          source_chapter="第3章 向量", source_section="3-2 向量",
                                          source_description="3-2習題 基礎題 1",
                                          problem_type="basic_exercise", problem_text="fixture"))
        db.session.commit()
        assert pt in get_skill_type_progress(uid, sid)["stages"][0]["types"]


def test_basic_only_b2_card_completes_without_empty_review(student_app):
    app, client, uid = student_app
    sid = B2 + "RatioAndRatioValue"
    mod = import_module("skills." + sid)
    query = {"skill": sid, "mode": "type_rotation", "gen_seed": 7, "level": 1}
    with app.app_context():
        start = get_skill_type_progress(uid, sid)["stages"]
    stage = pick_stage(start)
    assert stage["total"] == 1
    for empty in (s for s in start if not s["total"]):
        assert client.get("/get_next_question", query_string={**query, "review_stage": empty["id"]}).status_code == 400
    q = client.get("/get_next_question", query_string=query).get_json()
    generated = mod.generate(component_id=q["component_id"], seed=7)
    answer = generated["correct_answer"]
    out = client.post("/check_answer", json={"skill_id": sid, "question_uid": q["question_uid"],
                                            "problem_type_id": q["problem_type_id"], "answer": answer}).get_json()
    assert out["correct"] and out["skill_complete"]
    assert out["mastered_types"] == out["total_types"] == 1
    assert next(s for s in out["practice_stages"] if s["id"] == stage["id"])["complete"]


def test_pure_b2_merges_preserve_evidence_without_migrating_records(student_app):
    from models import StudentProblemTypeMastery, db

    app, _, uid = student_app
    sid = B2 + "SubSection_2_2_3"
    former = "solve_height_decimal_from_sight_line_elevation"
    current = "solve_height_from_sight_line_elevation"
    with app.app_context():
        db.session.add(StudentProblemTypeMastery(
            user_id=uid, skill_id=sid, problem_type_id=former, status="MASTERED",
        ))
        db.session.commit()
        p = get_skill_type_progress(uid, sid)
        assert p["mastered_count"] == 1
        assert former not in list_required_problem_types(sid)
        assert next(r for r in p["types"] if r["problem_type_id"] == current)["status"] == "MASTERED"
        assert StudentProblemTypeMastery.query.filter_by(user_id=uid, skill_id=sid).one().problem_type_id == former


@pytest.mark.parametrize(("eid", "old", "new"), [
    (11655, "SubSection_1_4_3", "SubSection_1_4_4"),
    (11671, "SubSection_1_4_4", "SubSection_1_4_3"),
    (11673, "SubSection_1_4_4", "CalculatingFunctionValuesUsingCalculator"),
    (11697, "SubSection_2_2_5", "SubSection_2_2_3"),
])
def test_old_direct_practice_link_follows_published_owner(student_app, eid, old, new):
    from urllib.parse import parse_qs, unquote, urlsplit
    from models import TextbookExample, db

    app, client, _ = student_app
    with app.app_context():
        db.session.add(TextbookExample(
            id=eid, skill_id=B2+old, source_curriculum="vocational", source_volume="數學B2",
            source_chapter="fixture", source_section="fixture", source_description="fixture",
            problem_text="Old locally bound row",
        ))
        db.session.commit()
    page = client.get(f"/practice/{B2+old}", query_string={"textbook_example_id": eid})
    assert page.status_code == 302
    url = urlsplit(page.location)
    assert unquote(url.path) == f"/practice/{B2+new}"
    assert parse_qs(url.query) == {"component_id": [f"src_{eid}"]}
    old_api = client.get("/get_next_question", query_string={"skill": B2+old, "component_id": f"src_{eid}"})
    assert old_api.status_code == 409 and old_api.get_json()["error_code"] == "B2_COMPONENT_MOVED"
    api = client.get("/get_next_question", query_string={"skill": B2+new, "textbook_example_id": eid, "gen_seed": 7})
    assert api.status_code == 200 and api.get_json()["component_id"] == f"src_{eid}"
    with app.app_context():
        assert db.session.get(TextbookExample, eid).skill_id == B2+old

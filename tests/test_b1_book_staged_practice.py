"""Full B1 staged coverage and the simple-card / empty-stage behavior."""
from importlib import import_module
from pathlib import Path

import pytest

from core.b1_practice_stages import LABELS, pick_stage
from core.practice_type_mastery import get_skill_type_progress, list_required_problem_types, normalize_type_id

B1 = "vh_數學B1_"
SKILLS = sorted(p.stem for p in (Path(__file__).resolve().parents[1] / "skills").glob(B1 + "*.py"))


def test_every_real_b1_type_has_a_single_stage():
    from core.gencode.services.generator_problem_type_inventory import inventory_skill_generator_problem_types

    templates = count = 0
    for sid in SKILLS:
        expected = set(list_required_problem_types(sid))
        p = get_skill_type_progress(0, sid)
        templates += inventory_skill_generator_problem_types(sid)["usable_generator_count"]
        if not expected:
            assert p["stages"] == []
            continue
        assert [stage["label"] for stage in p["stages"]] == list(LABELS.values())
        stage_ids = [pt for stage in p["stages"] for pt in stage["types"]]
        assert len(stage_ids) == len(set(stage_ids)) == p["total_types"]
        assert set(stage_ids) == expected
        count += len(stage_ids)
        for stage in p["stages"]:
            assert not stage["total"] or stage["pending"] == stage["types"]
            if not stage["total"]:
                assert not stage["unlocked"] and not stage["complete"]
    assert count == 173
    assert templates == 319


@pytest.mark.parametrize("skill", ["AbsoluteValue", "SlopeOfALine", "PolynomialArithmeticOperations"])
def test_student_page_and_delivery_in_each_chapter(tmp_path, monkeypatch, skill):
    from app import create_app
    from config import Config
    from models import SkillInfo, User, db

    monkeypatch.setattr(Config, "SQLALCHEMY_DATABASE_URI", f"sqlite:///{tmp_path / 'stage.db'}")
    app = create_app()
    app.config.update(TESTING=True)
    sid = B1 + skill
    with app.app_context():
        user = User(username="book_stage", password_hash="x", role="student", curriculum_code="vocational")
        db.session.add(user)
        db.session.add(SkillInfo(skill_id=sid, skill_en_name=sid, skill_ch_name=skill,
                                 category="fixture", description="fixture", gemini_prompt="fixture", is_active=True))
        db.session.flush()
        uid = user.id
        db.session.commit()
        progress = get_skill_type_progress(uid, sid)
        stage = pick_stage(progress["stages"])
        assert stage and stage["id"] == "basic"
    client = app.test_client()
    with client.session_transaction() as sess:
        sess.update(_user_id=str(uid), _fresh=True)
    body = client.get(f"/practice/{sid}").get_data(as_text=True)
    assert 'id="b1-stage-panel"' in body
    for row in progress["stages"]:
        assert f"{row['label']} 0/{row['total']}" in body
        if not row["total"]:
            assert f'data-b1-review-link="{row["id"]}"' not in body
    if skill == "AbsoluteValue":
        assert "基礎 0/2" in body and "進階 0/0" in body and "評量 0/0" in body
        bad_review = client.get("/get_next_question", query_string={"skill": sid, "review_stage": "assessment"})
        assert bad_review.status_code == 400

    mod = import_module(f"skills.{sid}")
    query = {"skill": sid, "level": 1, "gen_seed": 7, "mode": "type_rotation"}
    for index in range(stage["total"]):
        served = client.get("/get_next_question", query_string=query)
        q = served.get_json()
        assert served.status_code == 200 and q["practice_stage"] == "basic", q
        assert normalize_type_id(q["problem_type_id"]) == stage["types"][index]
        answer = mod.generate(seed=7, component_id=q["component_id"])["correct_answer"]
        out = client.post("/check_answer", json={"skill_id": sid, "question_uid": q["question_uid"],
                                                "problem_type_id": q["problem_type_id"], "answer": answer}).get_json()
        assert out["correct"] is True, out
        assert out["practice_stages"][0]["mastered"] == index + 1
        if skill == "AbsoluteValue":
            assert out["skill_complete"] is (index == 1)
    if skill != "AbsoluteValue":
        q = client.get("/get_next_question", query_string=query).get_json()
        assert q["practice_stage"] == "advanced"
        review = client.get("/get_next_question", query_string={**query, "review_stage": "basic"}).get_json()
        assert review["practice_stage"] == "basic"
        with app.app_context():
            assert get_skill_type_progress(uid, sid)["stages"][0]["complete"]


def test_other_volumes_and_shells_are_unchanged():
    from core.b1_practice_stages import is_staged_skill, practice_stages

    assert not is_staged_skill("vh_數學B3_SubSection_4_1_1")
    assert not is_staged_skill("vh_數學B1_SubSection332")
    assert practice_stages("vh_數學B3_SubSection_4_1_1", [
        {"problem_type_id": "sample", "status": "MASTERED"},
    ]) == []


def test_pick_stage_auto_skips_empty_stages():
    stages = [
        {"id": "basic", "total": 0, "complete": False, "unlocked": False},
        {"id": "advanced", "total": 1, "complete": True, "unlocked": True},
        {"id": "assessment", "total": 0, "complete": False, "unlocked": False},
    ]
    assert pick_stage(stages) == stages[1]
    assert pick_stage(stages, "basic") is None
    assert pick_stage(stages, "advanced") == stages[1]


def test_regular_student_delivery_for_every_published_b1_skill(tmp_path, monkeypatch):
    """Catch facade-specific routing overrides, not just theoretical inventory coverage."""
    from app import create_app
    from config import Config
    from models import SkillInfo, User, db

    monkeypatch.setattr(Config, "SQLALCHEMY_DATABASE_URI", f"sqlite:///{tmp_path / 'b1-first-question.db'}")
    app = create_app()
    app.config.update(TESTING=True)
    with app.app_context():
        user = User(username="all_b1_stages", password_hash="x", role="student", curriculum_code="vocational")
        db.session.add(user)
        by_skill = {}
        for sid in SKILLS:
            stage = pick_stage(get_skill_type_progress(0, sid)["stages"])
            if stage is not None:
                by_skill[sid] = stage
                db.session.add(SkillInfo(skill_id=sid, skill_en_name=sid, skill_ch_name=sid,
                                         category="fixture", description="fixture", gemini_prompt="fixture", is_active=True))
        db.session.flush()
        uid = user.id
        db.session.commit()
    assert len(by_skill) == 34

    client = app.test_client()
    with client.session_transaction() as sess:
        sess.update(_user_id=str(uid), _fresh=True)
    for sid, stage in by_skill.items():
        response = client.get("/get_next_question", query_string={
            "skill": sid, "level": 1, "gen_seed": 7, "mode": "type_rotation",
        })
        q = response.get_json()
        assert response.status_code == 200, (sid, q)
        assert q.get("practice_stage") == stage["id"], (sid, q)
        assert normalize_type_id(q["problem_type_id"]) == stage["types"][0], (sid, q)

"""Isolated student-entry regressions from the B1 final-acceptance discrepancies."""

import re
from fractions import Fraction
from importlib import import_module

import pytest

from core.practice_type_mastery import get_skill_type_progress, list_required_problem_types
from scripts.audit_b1_live_card_evidence import audit

FUNCTION = "vh_數學B1_FunctionConcept"
DIVISION = "vh_數學B1_DivisionPointCoordinates"
REMAINDER = "vh_數學B1_RemainderTheorem"
CHAPTER_1 = "1 坐標系與函數圖形"
SECTION_12 = "1-2 平面坐標系與線型函數"
CHAPTER_3 = "3 式的運算"
SECTION_32 = "3-2 除法原理與餘式定理"


@pytest.fixture
def student_entry(tmp_path, monkeypatch):
    from app import create_app
    from config import Config
    from models import SkillCurriculum, SkillInfo, TextbookExample, User, db

    db_path = tmp_path / "stage-repair.sqlite3"
    monkeypatch.setattr(Config, "SQLALCHEMY_DATABASE_URI", f"sqlite:///{db_path}")
    app = create_app()
    app.config.update(TESTING=True)
    with app.app_context():
        user = User(username="b1_stage_repair", password_hash="x", role="student", curriculum_code="vocational")
        db.session.add(user)
        for sid, name, section, order in (
            (FUNCTION, "函數的概念", SECTION_12, 2),
            (DIVISION, "分點坐標", SECTION_12, 5),
            (REMAINDER, "餘式定理", SECTION_32, 1),
        ):
            db.session.add(SkillInfo(
                skill_id=sid, skill_en_name=sid, skill_ch_name=name, category=section,
                description="孤立測試", gemini_prompt="fixture", order_index=order, is_active=True,
            ))
        db.session.flush()
        uid = user.id
        for sid, chapter, section in ((DIVISION, CHAPTER_1, SECTION_12), (REMAINDER, CHAPTER_3, SECTION_32)):
            db.session.add(SkillCurriculum(
                skill_id=sid, curriculum="vocational", grade=10, volume="數學B1",
                chapter=chapter, section=section, display_order=5,
            ))
        for eid, sid, chapter, section, title, kind in (
            (4430, FUNCTION, CHAPTER_1, SECTION_12, "自由落體", "textbook_example"),
            (4431, FUNCTION, CHAPTER_1, SECTION_12, "虎克定律", "textbook_example"),
            (4512, DIVISION, CHAPTER_1, SECTION_12, "第1章自我評量 4", "self_assessment"),
            (4513, DIVISION, CHAPTER_1, SECTION_12, "第1章自我評量 5", "self_assessment"),
            # Synthetic labels to reproduce the observed counts, not an assertion about live source labels.
            (4643, REMAINDER, CHAPTER_3, SECTION_32, "基礎題 1", "basic_exercise"),
            (4645, REMAINDER, CHAPTER_3, SECTION_32, "基礎題 2", "basic_exercise"),
            (4628, REMAINDER, CHAPTER_3, SECTION_32, "第3章自我評量 9", "self_assessment"),
        ):
            db.session.add(TextbookExample(
                id=eid, skill_id=sid, source_curriculum="vocational", source_volume="數學B1",
                source_chapter=chapter, source_section=section, source_description=title,
                problem_type=kind, problem_text="fixture",
            ))
        db.session.commit()
    client = app.test_client()
    with client.session_transaction() as sess:
        sess.update(_user_id=str(uid), _fresh=True)
    return app, client, uid, db_path


def _chapter(client, chapter=CHAPTER_1):
    return client.get("/dashboard", query_string={
        "view": "curriculum", "curriculum": "vocational", "volume": "數學B1", "chapter": chapter,
    }).get_data(as_text=True)


def _next(client, skill, seed=7, **extra):
    response = client.get("/get_next_question", query_string={
        "skill": skill, "mode": "type_rotation", "gen_seed": seed, **extra,
    })
    assert response.status_code == 200, response.get_json()
    return response.get_json()


def _grade(client, skill, question, answer):
    response = client.post("/check_answer", json={
        "skill_id": skill, "question_uid": question["question_uid"],
        "problem_type_id": question["problem_type_id"], "answer": answer,
    })
    assert response.status_code == 200
    return response.get_json()


def test_verified_unbound_card_is_visible_and_both_stages_are_gradable(student_entry):
    from core.practice_type_mastery import resolve_next_b1_practice_skill
    from models import SkillCurriculum
    app, client, uid, _ = student_entry
    assert "函數的概念" in _chapter(client)
    assert "基礎 0/1" in _chapter(client) and "進階 0/1" in _chapter(client)
    assert client.get(f"/practice/{FUNCTION}").status_code == 200
    mod = import_module(f"skills.{FUNCTION}")
    first = _next(client, FUNCTION)
    assert first["practice_stage"] == "basic" and first["component_id"] == "src_4430"
    assert _grade(client, FUNCTION, first, mod.generate(seed=7, component_id="src_4430")["correct_answer"])["correct"]
    second = _next(client, FUNCTION)
    assert second["practice_stage"] == "advanced" and second["component_id"] == "src_4431"
    x0, y0, x1 = map(int, re.search(r"為 \$(\d+)\$ 公分時，外力為 \$(\d+)\$ 牛頓，則伸長量為 \$(\d+)\$", second["question_text"]).groups())
    expected = Fraction(y0, x0) * x1
    choices = second["choices"]
    assert len({c["text"] for c in choices}) == 4
    matching = [c["label"] for c in choices if str(expected) in (c["text"], c["text"].strip("$"))]
    assert len(matching) == 1
    assert _grade(client, FUNCTION, second, matching[0])["skill_complete"]
    with app.app_context():
        assert SkillCurriculum.query.filter_by(skill_id=FUNCTION).count() == 0
        assert "piecewise_utility_bill_savings_choice" not in list_required_problem_types(FUNCTION)
        assert resolve_next_b1_practice_skill(FUNCTION, uid)["skill_id"] == DIVISION


@pytest.mark.parametrize("override", ["inactive", "unconfirmed_source", "existing_other_chapter", "existing_correct"])
def test_no_inferred_card_when_explicit_placement_or_readiness_disagrees(student_entry, override):
    from models import SkillCurriculum, SkillInfo, TextbookExample, db
    from core.utils import get_skills_by_volume_chapter
    app, _, _, _ = student_entry
    with app.app_context():
        if override == "inactive":
            db.session.get(SkillInfo, FUNCTION).is_active = False
        if override == "unconfirmed_source":
            db.session.delete(db.session.get(TextbookExample, 4431))
        if override in {"existing_other_chapter", "existing_correct"}:
            chapter = CHAPTER_1 if override == "existing_correct" else "2 直線方程式"
            db.session.add(SkillCurriculum(
                skill_id=FUNCTION, curriculum="vocational", grade=10, volume="數學B1",
                chapter=chapter, section=SECTION_12, display_order=9,
            ))
        db.session.commit()
        rows = [r for r in get_skills_by_volume_chapter("數學B1", CHAPTER_1, "vocational") if r["skill_id"] == FUNCTION]
        if override == "existing_correct":
            assert len(rows) == 1 and rows[0]["display_order"] == 9
        else:
            assert not rows


def test_stage_evidence_explains_differences_without_writes(student_entry):
    app, client, uid, path = student_entry
    before = path.read_bytes()
    diag = audit(path)
    assert path.read_bytes() == before
    assert diag["function_concept"]["chapter_card_visible"]
    assert diag["function_concept"]["explicit_bindings"] == []
    assert diag["cards"][DIVISION]["code_only_defaults"] == {"basic": 4, "advanced": 1, "assessment": 0}
    assert diag["cards"][REMAINDER]["code_only_defaults"] == {"basic": 5, "advanced": 6, "assessment": 5}
    for sid, expected, chapter in (
        (DIVISION, (3, 0, 2), CHAPTER_1),
        (REMAINDER, (7, 3, 6), CHAPTER_3),
    ):
        assert tuple(diag["cards"][sid]["database_effective"].values()) == expected
        with app.app_context():
            p = get_skill_type_progress(uid, sid)
        assert tuple(s["total"] for s in p["stages"]) == expected
        assert sum(expected) == p["total_types"] == len(list_required_problem_types(sid))
        body = _chapter(client, chapter)
        for label, total in zip(("基礎", "進階", "評量"), expected):
            assert f"{label} 0/{total}" in body


def test_4641_explicitly_names_second_function_and_keeps_multipart_grading(student_entry):
    _, client, _, _ = student_entry
    q = _next(client, REMAINDER, component_id="src_4641")
    assert q["component_id"] == "src_4641"
    question = q["question_text"]
    assert "(2) 另設多項式$f(x)$除以" in question
    assert re.search(r"試求\$f\(-?\d+\)\$之值", question)
    correct = import_module(f"skills.{REMAINDER}").generate(seed=7, component_id="src_4641")["correct_answer"]
    assert len(correct) == 2 and _grade(client, REMAINDER, q, correct)["correct"]

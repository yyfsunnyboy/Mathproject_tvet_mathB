from pathlib import Path
import json
import os
import re
import sqlite3

import pytest

from core.general_high_practice_policy import (
    _catalog, _profiles, _validated_routes, general_high_chapter_preview,
    general_high_stage_routes, general_high_preview_enabled,
)

CHAPTER = "單元1 數列與遞迴關係"
SKILLS = ("gh_Sequence", "gh_RecursiveRelation", "gh_MathematicalInduction")
EXPECTED_ORDER = [12677,12678,12679,12693,12680,12681,12682,12683,12684,12694,
                  12695,12696,12697,12698,12685,12706,12699]


@pytest.fixture
def student(tmp_path, monkeypatch):
    from app import create_app
    from config import Config
    from models import SkillCurriculum, SkillInfo, TextbookExample, User, db

    src = Path(os.environ.get("MATHPROJECT_MATH2_READONLY_SOURCE_FIXTURE") or (Path(__file__).resolve().parents[1] / "instance/kumon_math.db"))
    if not src.is_file():
        pytest.skip("Math 2 textbook snapshot not available")
    with sqlite3.connect(src.as_uri()+"?mode=ro&immutable=1",uri=True) as conn:
        conn.row_factory = sqlite3.Row
        rows=[dict(row) for row in conn.execute("""select * from textbook_examples
            where source_curriculum='general' and source_volume='數學2' and source_chapter=?""",(CHAPTER,))]
    if len(rows)!=39:
        pytest.skip("Math 2 Unit 1 source rows not available")
    monkeypatch.setenv("MATHPROJECT_MATH2_ISOLATED_PREVIEW","1")
    _profiles.cache_clear()
    _catalog.cache_clear()
    _validated_routes.cache_clear()
    d=tmp_path/"test-math2.db"
    monkeypatch.setenv("MATHPROJECT_DATABASE_URI", f"sqlite:///{d.as_posix()}")
    monkeypatch.setattr(Config,"SQLALCHEMY_DATABASE_URI",f"sqlite:///{d.as_posix()}")
    monkeypatch.setenv("SEED_DB_ONLY","1")
    monkeypatch.setenv("SECRET_KEY","isolated-math2-unit1-preview-test-key")
    app=create_app(production=True)
    app.config.update(TESTING=True,SESSION_COOKIE_SECURE=False)
    with app.app_context():
        assert Path(db.engine.url.database).resolve()==d
        u=User(username="math2_preview_isolated",password_hash="unused",role="student",curriculum_code="general")
        db.session.add(u)
        for i,sid in enumerate(SKILLS,1):
            db.session.add(SkillInfo(skill_id=sid,skill_en_name=sid,skill_ch_name=sid,
                                     category="math2-test",description="test",gemini_prompt="test",is_active=True))
            db.session.add(SkillCurriculum(skill_id=sid,curriculum="general",grade=1,volume="數學2",
                                            chapter=CHAPTER,section=CHAPTER,display_order=i))
        cols={c.name for c in TextbookExample.__table__.columns}
        for row in rows:
            db.session.add(TextbookExample(**{k:v for k,v in row.items() if k in cols}))
        db.session.commit()
        uid=int(u.id)
    client=app.test_client()
    with client.session_transaction() as sess:
        sess.update(_user_id=str(uid),_fresh=True,current_curriculum="general")
    try:
        yield client
    finally:
        _profiles.cache_clear()
        _catalog.cache_clear()
        _validated_routes.cache_clear()


def test_default_off(monkeypatch):
    from flask import Flask
    monkeypatch.delenv("MATHPROJECT_MATH2_ISOLATED_PREVIEW",raising=False)
    _profiles.cache_clear()
    _catalog.cache_clear()
    try:
        with Flask(__name__).app_context():
            assert general_high_chapter_preview("數學2",CHAPTER) is None
            assert any(u["volume"]=="數學1" for u in _profiles())
    finally:
        _profiles.cache_clear()
        _catalog.cache_clear()


def test_real_worksheet_route_all_slots_and_separate_stage_ids(student):
    from _practice_served_question import stored_question

    with student.application.app_context():
        assert general_high_chapter_preview("數學2",CHAPTER) is not None
        assert not general_high_preview_enabled(SKILLS[-1])
        assert not general_high_stage_routes(SKILLS[-1])
        routes=[general_high_stage_routes(skill) for skill in SKILLS[:2]]
        assert sum(1 for m in routes for stage,_ in m.values() if stage=="assessment")==13
        assert sum(1 for m in routes for stage,_ in m.values() if stage=="basic")==6
        assert sum(1 for m in routes for stage,_ in m.values() if stage=="advanced")==11
    def question(pos):
        resp=student.get("/chapter-self-practice",query_string=dict(volume="數學2",chapter=CHAPTER,item=pos))
        assert resp.status_code==200, (pos,resp.get_data(as_text=True)[:180])
        raw=resp.get_data(as_text=True)
        match=re.search(r"const CHAPTER_QUESTION = (\{.*?\}|null);",raw)
        assert match, pos
        data=json.loads(match[1])
        assert data and data["textbook_example_id"]==EXPECTED_ORDER[pos-1],(pos,data)
        return data
    before=[]
    for pos in range(1,18):
        q=question(pos)
        if pos in {10,12,14,16}:
            assert q["graded"] is False,(pos,q)
            ref=student.post("/check_answer",json=dict(skill_id=q["skill_id"],
                question_uid=q["question_uid"],reference_only=True)).get_json()
            assert ref["graded"] is False and ref["reference_solution"], (pos,ref)
        else:
            assert q.get("graded") is not False
            before.append((pos,q["question_text"]))
            if pos==6:
                canonical=stored_question(q)["correct_answer"]
                verdict=student.post("/check_answer",json=dict(skill_id=q["skill_id"],
                   question_uid=q["question_uid"],answer=canonical)).get_json()
                assert verdict["correct"],verdict
    resp=student.post("/chapter-self-practice",query_string=dict(volume="數學2",chapter=CHAPTER,item=6),
                      data={"action":"regenerate"})
    assert resp.status_code==303
    assert question(6)["question_text"]!=dict(before)[6]
    assert question(7)["question_text"]==dict(before)[7]
    from models import StudentProblemTypeMastery,db
    with student.application.app_context():
        assert db.session.query(StudentProblemTypeMastery).count()==0


def test_induction_reference_card_available_but_never_awards_mastery(student):
    from core.fixed_textbook_practice import math2_preview_reference_for_row
    from models import StudentProblemTypeMastery,TextbookExample,db

    with student.application.app_context():
        row=db.session.get(TextbookExample,12704)
        assert math2_preview_reference_for_row(row)["mode"]=="ungraded"
        old=row.problem_text
        row.problem_text=old+"A changed stem"
        assert math2_preview_reference_for_row(row) is None
        db.session.rollback()
    r=student.get("/get_next_question",query_string=dict(
        skill=SKILLS[-1],textbook_example_id=12704,level=1,mode="type_rotation"))
    q=r.get_json()
    assert r.status_code==200 and q["textbook_example_id"]==12704, q
    assert q["check_mode"]=="ungraded_self_study", q
    result=student.post("/check_answer",json=dict(skill_id=SKILLS[-1],
        question_uid=q["question_uid"],reference_only=True)).get_json()
    assert result["graded"] is False and result["reference_solution"], result
    with student.application.app_context():
        assert db.session.query(StudentProblemTypeMastery).count()==0



def test_textbook_finger_counting_stays_original_with_figure(student):
    from _practice_served_question import stored_question
    from core.fixed_textbook_practice import math2_preview_reference_for_row
    from models import TextbookExample, db
    with student.application.app_context():
        assert math2_preview_reference_for_row(db.session.get(TextbookExample, 12673))
        assert all("src_12673" not in ids for _, ids in general_high_stage_routes(SKILLS[0]).values())
    args = dict(skill=SKILLS[0], textbook_example_id=12673, level=1, mode="type_rotation")
    r = student.get("/get_next_question", query_string=args)
    q = r.get_json()
    assert r.status_code == 200 and q["textbook_example_id"] == 12673, q
    assert q["check_mode"] == "ungraded_self_study" and "999" in q["question_text"]
    paths = q.get("image_assets") or q.get("images")
    assert paths, q
    path = next(x["url"] for x in paths)
    result_img = student.get(path)
    assert result_img.status_code == 200 and result_img.content_type == "image/png"
    import hashlib
    assert hashlib.sha256(result_img.data).hexdigest() == "ad007c36cc5c547c4dbec5f40c6fdbc1d954b6850023d581996f9622f5fdd947"
    result = student.post("/check_answer", json=dict(
        skill_id=SKILLS[0], question_uid=q["question_uid"], reference_only=True)).get_json()
    assert result["graded"] is False and "中指" in json.dumps(result["reference_solution"], ensure_ascii=False)



def test_finger_counting_falls_back_only_to_exact_reviewed_crop(student, monkeypatch):
    from core import question_image_assets
    from core.fixed_textbook_practice import math2_reviewed_reference_media, math2_preview_reference_for_row
    from models import TextbookExample, db
    monkeypatch.setattr(question_image_assets, "list_student_image_assets_from_notes", lambda *_a, **_k: [])
    q = student.get("/get_next_question", query_string=dict(
        skill=SKILLS[0], textbook_example_id=12673, level=1, mode="type_rotation"
    )).get_json()
    assert q["check_mode"] == "ungraded_self_study"
    path = q["image_assets"][0]["url"]
    assert path.endswith("/math2_u1_12673_verified_finger_count.png")
    assert student.get(path).status_code == 200
    with student.application.app_context():
        e = math2_preview_reference_for_row(db.session.get(TextbookExample, 12673))
        assert math2_reviewed_reference_media(e)
        assert not math2_reviewed_reference_media({**e, "reviewed_source_figure": {
            **e["reviewed_source_figure"], "sha256": "0" * 64,
        }})


def test_chapter_arithmetic_handwriting_http_retry_and_wrong_process(student, monkeypatch):
    import base64
    import io
    import math
    from fractions import Fraction
    from PIL import Image, ImageDraw
    from core.routes import adaptive_api
    from models import StudentProblemTypeMastery, db

    r = student.get("/chapter-self-practice", query_string=dict(volume="數學2", chapter=CHAPTER, item=6))
    q = json.loads(re.search(r"const CHAPTER_QUESTION = (\{.*?\}|null);", r.get_data(as_text=True))[1])
    def latex_number(value):
        value = re.sub(r"\\frac\{(-?\d+)\}\{(\d+)\}", r"\1/\2", value)
        return Fraction(value.replace(" ", "").replace("−", "-"))

    (i, a_i), (j, a_j) = [
        (int(index), latex_number(value))
        for index, value in re.findall(r"a_\{(\d+)\}=([^$]+)\$", q["question_text"])
    ]

    d = (a_j-a_i) / (j-i)
    a1 = a_i - (i-1)*d
    n = math.floor(a1 / -d) + 2
    assert a1+(n-2)*d >= 0 > a1+(n-1)*d
    ink = Image.new("RGB", (120, 80), "white")
    ImageDraw.Draw(ink).line([(10, 12), (25, 30), (36, 11)], fill="black", width=5)
    out = io.BytesIO()
    ink.save(out, format="PNG")
    png = "data:image/png;base64," + base64.b64encode(out.getvalue()).decode()
    grouped = f"(1) {a1}, {d}\n(2) {n}"
    keys = dict(skill_id=q["skill_id"], question_uid=q["question_uid"])

    def recognize(tag, text, lines):
        mocked = dict(recognized_answer=text, confidence=.98, process_correct=True,
                      mode="solution_with_steps" if lines else "final_answer_only", recognized_steps=lines)
        monkeypatch.setattr(adaptive_api, "_call_ai_handwriting_checker", lambda p, c: mocked)
        resp = student.post("/api/practice/ai-check-handwriting", json={
            **keys, "image_base64": png, "handwriting_submission_id": tag,
        })
        assert resp.status_code == 200
        return resp.get_json()

    partial = recognize("incomplete", f"(1) {a1}, {d}", [])
    assert not partial["should_record_attempt"] and partial["normalized_answer"]["part_3"] == ""
    wrong = recognize("wrong", grouped, ["2 + 3 = 9"])
    assert wrong["final_answer_correct"] and not wrong["process_correct"]
    assert not wrong["should_record_attempt"] and wrong["first_error_step"] == 1
    fixed = recognize("fixed", grouped, ["2 + 3 = 5"])
    assert fixed["should_record_attempt"] and fixed["is_correct"]
    result = student.post("/check_answer", json={
        **keys, "answers": fixed["normalized_answer"], "handwriting_submission_id": "fixed",
    })
    assert result.status_code == 200 and result.get_json()["correct"]
    with student.application.app_context():
        assert db.session.query(StudentProblemTypeMastery).count() == 0



def test_public_math2_preview_never_exposes_late_scratch_ids(monkeypatch):
    from flask import Flask
    monkeypatch.delenv("MATHPROJECT_MATH2_ISOLATED_PREVIEW", raising=False)
    monkeypatch.setenv("MATHPROJECT_MATH2_PUBLIC_PREVIEW", "1")
    for f in (_profiles, _catalog, _validated_routes):
        f.cache_clear()
    try:
        with Flask(__name__).app_context():
            math2 = [u for u in _profiles() if u["volume"] == "數學2"]
            assert len(math2) == 9
            assert all(s["example"] < 2100000 for u in math2 for s in u["worksheet"])
            assert sum(len(u["worksheet"]) for u in math2) == 128
    finally:
        for f in (_profiles, _catalog, _validated_routes):
            f.cache_clear()



def test_ink_draft_does_not_follow_a_new_variant(student):
    def draft_key(pos):
        response = student.get("/chapter-self-practice", query_string=dict(
            volume="數學2", chapter=CHAPTER, item=pos,
        ))
        assert response.status_code == 200
        payload = json.loads(re.search(r"const CHAPTER_ASSESSMENT = (\{.*?\}|null);",
                                       response.get_data(as_text=True))[1])
        return payload["ink_draft_key"]

    original = draft_key(6)
    assert re.fullmatch(r"[a-f0-9]{64}", original)
    assert draft_key(7) != original
    assert draft_key(6) == original
    response = student.post("/chapter-self-practice", query_string=dict(
        volume="數學2", chapter=CHAPTER, item=6,
    ), data={"action":"regenerate"})
    assert response.status_code == 303
    assert draft_key(6) != original

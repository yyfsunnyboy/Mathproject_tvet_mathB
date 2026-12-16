import json

import pytest

from core.gh_remainder_handwriting import agreed_scalar, first_wrong_line
from core.handwriting_ai_check import HandwritingCheckContext, build_handwriting_check_response

SID = "gh_RemainderTheorem"


def response(expected, recognized, *, steps=(), mode="solution_with_steps", **extra):
    ctx = HandwritingCheckContext(skill_id=SID, correct_answer=expected)
    return build_handwriting_check_response(
        image_base64="ink",
        ctx=ctx,
        ai_result=dict(recognized_answer=recognized, recognized_steps=list(steps),
                       mode=mode, confidence=.99, process_correct=True, **extra),
    )


def test_exact_report_two_part_remainder_preserves_labels_and_grades_final_values():
    exp = {"part_1": "-7785", "part_2": "6"}
    partial = response(exp, {"part_1": "f(-3)=32(-3)^5+4(-3)+3"}, mode="process_only")
    assert partial["completion_state"] == "in_progress" and not partial["should_record_attempt"]
    ink = {"part_1": "f(-3) = -7785", "part_2": "f(1/2) = 6"}
    final = response(exp, ink, steps=[
        "(1) f(-3) = 32(-3)^5 + 4(-3) + 3 = -7776 - 12 + 3 = -7785",
        "(2) f(1/2) = 32(1/2)^5 + 4(1/2) + 3 = 1 + 2 + 3 = 6",
    ])
    assert final["recognized_answer"] == ink
    assert final["normalized_answer"] == exp
    wrong = response(exp, {**ink, "part_2": "f(1/2) = 7"})
    assert wrong["normalized_answer"]["part_2"] == "7"


def test_exact_report_multiline_scalar_ocr_and_wrong_power():
    worked = ["f(3) = 9963 - 10503", "+ 612 - 96 - 19", "= -43"]
    assert agreed_scalar("-43", "\n".join(worked), worked) == "-43"
    assert not agreed_scalar("-43", "\n".join(worked[:-1] + ["= -48"]), worked)
    assert first_wrong_line(worked) is None
    assert first_wrong_line(["f(3) = -40 - 3 = -43", "-43"]) is None
    assert not agreed_scalar("16", "7×9=16", ["7+9=16"])
    assert not agreed_scalar("16", "16", ["7+9=17"])
    clean = ["f(-1/3) = -3 - 1/3 + 1 - 4", "= -6 - 1/3", "= -19/3"]
    assert agreed_scalar("-19/3", r"f(-\frac{1}{3})=-\frac{19}{3}", clean) == "-19/3"
    for bad in ("3^2 = 8", r"3^{2}=8", "3²＝8"):
        out = response("-19/3", "-19/3", steps=["x=-1/3", bad] + clean)
        assert out["completion_state"] == "needs_process_revision"
        assert not out["is_correct"] and not out["should_record_attempt"]
        assert out["process_correct"] is False and out["first_error_step"] == 2
    assert first_wrong_line(clean) is None
    assert first_wrong_line(["5/3=1.67", "x=2", "1/0=3", "2^(2^9)=1"]) is None


@pytest.fixture
def student(tmp_path, monkeypatch):
    from app import create_app
    from config import Config
    from models import SkillCurriculum, SkillInfo, User, db
    db_path = tmp_path / "ink.db"
    monkeypatch.setattr(Config, "SQLALCHEMY_DATABASE_URI", f"sqlite:///{db_path.as_posix()}")
    monkeypatch.setenv("MATHPROJECT_DATABASE_URI", f"sqlite:///{db_path.as_posix()}")
    monkeypatch.setenv("SEED_DB_ONLY", "1")
    monkeypatch.setenv("SECRET_KEY", "isolated-u8-ink-student-route-key")
    app = create_app(production=True)
    app.config.update(TESTING=True, SESSION_COOKIE_SECURE=False)
    with app.app_context():
        assert db.engine.url.database.replace("\\", "/") == db_path.as_posix()
        user = User(username="u8_ink_acceptance", password_hash="unused", role="student", curriculum_code="general")
        db.session.add(user)
        db.session.add(SkillInfo(skill_id=SID, skill_en_name=SID, skill_ch_name=SID,
                                category="test", description="test", gemini_prompt="test", is_active=True))
        db.session.add(SkillCurriculum(skill_id=SID, curriculum="general", grade=1, volume="數學1",
                                       chapter="單元8 多項式除法原理", section="8.多項式除法原理", display_order=1))
        db.session.commit()
        uid = user.id
    client = app.test_client()
    with client.session_transaction() as sess:
        sess.update(_user_id=str(uid), _fresh=True, current_curriculum="general")
    return client


def test_student_http_ocr_to_official_grade_without_losing_mastery(student, monkeypatch):
    import core.ai_analyzer as analyzer
    from _practice_served_question import stored_question

    class OCR:
        calls = []

        def generate_content(self, prompt, image_path=None):
            self.calls.append(prompt)
            assert image_path
            return type("Response", (), {"text": json.dumps(self.payload.pop(0))})()

    ocr = OCR()
    monkeypatch.setattr(analyzer, "get_ai_client", lambda role: ocr)
    monkeypatch.setattr(analyzer, "get_ai_prompt_with_source", lambda: ("Read {context}", "test"))

    def next_q():
        q = student.get("/get_next_question", query_string={"skill": SID,
                        "mode": "type_rotation", "level": 1}).get_json()
        return q, stored_question(q)["correct_answer"]

    def recognize(q, tag, *vision_results):
        ocr.payload = list(vision_results)
        common = dict(skill_id=SID, question_uid=q["question_uid"], handwriting_submission_id=tag)
        ret = student.post("/api/practice/ai-check-handwriting",
                           json=dict(common, image_base64="data:image/png;base64,AAAA"))
        assert ret.status_code == 200, ret.get_json()
        assert not ocr.payload
        result = ret.get_json()
        if tag == "multipart":
            assert isinstance(result["normalized_answer"], dict), result
        return common, result

    def grade(common, recognition):
        assert recognition["should_record_attempt"] is True
        answer = recognition["normalized_answer"]
        payload = dict(common, answer=answer)
        if isinstance(answer, dict):
            payload["answers"] = answer
        res = student.post("/check_answer", json=payload)
        assert res.status_code == 200 and res.get_json()["correct"], res.get_json()
        return res.get_json()

    import random
    choose = random.choice

    def choose_component(items):
        # Select the actual multi-input variant within its normal staged
        # family, without an explicit component URL that bypasses mastery.
        if isinstance(items, (list, tuple)) and "src_12525" in items:
            return "src_12525"
        return choose(items)

    monkeypatch.setattr(random, "choice", choose_component)
    initial = None
    # The introductory choice route can appear first. Finish it through the
    # normal endpoint before looking for the input route.
    for _ in range(3):
        q, exp = next_q()
        if isinstance(exp, dict):
            break
        initial = student.post("/check_answer",
            json=dict(skill_id=SID, question_uid=q["question_uid"], answer=exp)).get_json()
        assert initial["correct"], initial
    else:
        pytest.fail("multipart remainder question was never served")
    keys = list(exp)
    partial = {"mode": "process_only", "recognized_answer": {keys[0]: "f(-3)=4+5"},
               "recognized_steps": ["(1) f(-3)=4+5"], "confidence": .97}
    _, result = recognize(q, "partial", partial)
    assert result["completion_state"] == "in_progress" and not result["should_record_attempt"]

    ink = {key: f"f({i+1}) = {n}" for i, (key, n) in enumerate(exp.items())}
    common, result = recognize(q, "multipart",
        {"mode": "solution_with_steps", "recognized_answer": ink,
         "recognized_steps": list(ink.values()), "confidence": .99})
    assert result["normalized_answer"] == {k: str(v) for k, v in exp.items()}, result
    grading = grade(common, result)
    before = (initial or {}).get("mastered_types") or q.get("mastered_types") or 0
    assert grading["mastered_types"] == before + 1, grading


@pytest.mark.parametrize("written,steps,canonical", [
    ("f(3) = 9963 - 10503\n+612 - 96 - 19\n= -43",
     ["f(3) = 9963 - 10503", "+612 - 96 - 19", "= -43"], "-43"),
    (r"f(-\frac{1}{3})=-\frac{19}{3}",
     ["f(-1/3) = -3 - 1/3 + 1 - 4", "= -6 - 1/3", "= -19/3"], "-19/3"),
])
def test_independent_vision_read_resolves_formatting_without_bypassing_genuine_disagreement(
    monkeypatch, written, steps, canonical
):
    import core.ai_analyzer as analyzer
    from flask import Flask
    from core.gencode.runtime_skill_wrapper import check_answer

    def analyze_independent_read(other):
        payloads = iter([
            {"mode": "solution_with_steps", "recognized_answer": canonical, "recognized_steps": steps,
             "confidence": .99},
            {"recognized_answer": other},
        ])

        class Vision:
            def generate_content(self, _prompt, image_path=None):
                assert image_path
                return type("Response", (), {"text": json.dumps(next(payloads))})()

        monkeypatch.setattr(analyzer, "get_ai_client", lambda role: Vision())
        monkeypatch.setattr(analyzer, "get_ai_prompt_with_source", lambda: ("{context}", "test"))
        monkeypatch.setattr("core.database_runtime.release_db_session_before_external_call", lambda *a, **k: None)
        with Flask(__name__).app_context():
            return analyzer.analyze("data:image/png;base64,AAAA", "Synthetic student work", None,
                                    remainder_ink=True)

    raw = analyze_independent_read(written)
    assert not raw.get("recognition_uncertain") and raw["recognized_steps"] == steps
    ctx = HandwritingCheckContext(skill_id=SID, correct_answer=canonical,
                                  answer_type="rational", checker="rational_checker")
    verified = build_handwriting_check_response(image_base64="ink", ctx=ctx, ai_result=raw,
                                               checker=check_answer)
    assert verified["is_correct"] and verified["should_record_attempt"]
    conflict = analyze_independent_read("42")
    blocked = build_handwriting_check_response(image_base64="ink", ctx=ctx, ai_result=conflict)
    assert blocked["completion_state"] == "recognition_uncertain" and not blocked["should_record_attempt"]
    assert "再按" in blocked["feedback"] and "直接在答題欄輸入" in blocked["feedback"]

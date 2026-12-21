"""U05 y-axis reflection: the answer display is separate from the exact checker."""
import json
from pathlib import Path
import re

import pytest

from core.gencode.answer_grading import attach_correct_answer_feedback
from core.practice_student_payload import student_question_payload


SID = 2101496
SKILL = "gh_ExponentialFunctionsAndTheirGraphs"
OP = "m3a_u05_reflect_exponential_in_y_axis"


def _trusted(base="4"):
    return {
        "skill_id": SKILL,
        "component_id": f"src_{SID}",
        "textbook_example_id": SID,
        "problem_type_id": OP,
        "answer_type": "multi_part",
        "answer": {"f": base},
        "correct_answer": {"f": base},
        "answer_contract": {
            "answer_type": "multi_part",
            "parts": [{"key": "f", "label": "f(x)", "checker": "exponential_function"}],
        },
    }


@pytest.mark.parametrize(("base", "display"), [
    ("4", "4^{x}"),
    ("1/4", r"\left(\frac{1}{4}\right)^{x}"),
])
def test_reflection_display_does_not_change_grading_or_leak_before_submit(base, display):
    question = _trusted(base)
    public = student_question_payload(question)
    assert not ({"answer", "correct_answer", "correct_answer_display", "display_answer"} & public.keys())
    result = attach_correct_answer_feedback({"correct": False}, question)
    assert result["correct_answer_display"]["items"] == [{"key": "f", "label": "f(x)", "value": display}]
    assert "correct_answer_display" not in attach_correct_answer_feedback({"correct": True}, question)
    assert question["correct_answer"]["f"] == base
    other = dict(question, textbook_example_id=99, component_id="src_99")
    assert attach_correct_answer_feedback({"correct": False}, other)["correct_answer_display"]["items"][0]["value"] == base


def test_released_reflection_feedback_at_student_http_endpoint(tmp_path, monkeypatch):
    from hashlib import sha256

    from app import create_app
    from config import Config
    from core.domain.promoted.math3a_u05_exponential_functions.domain import PINS
    from core.math3a_u05_candidate_binding import COVERAGE
    from models import SkillInfo, TextbookExample, User, db

    snapshot = Path(__file__).resolve().parents[1] / "instance/u05_verified_source/verified-stage1.json"
    if not snapshot.exists():
        pytest.skip("Reviewed local Stage 1 snapshot required for exact released HTTP rehearsal")
    raw = snapshot.read_bytes()
    assert sha256(raw).hexdigest() == COVERAGE["snapshot_sha256"]
    rows = json.loads(raw)["rows"]
    storage = tmp_path / "u05-candidate-runtime.sqlite"
    monkeypatch.setattr(Config, "SQLALCHEMY_DATABASE_URI", f"sqlite:///{storage}")
    app = create_app()
    app.config.update(TESTING=True, MATH3A_U05_ISOLATED_CANDIDATE=True,
                      MATH3A_U05_RELEASE_SMOKE=True, MATH3A_U05_ISOLATED_DB=str(storage))
    with app.app_context():
        for sid in {row["skill_id"] for row in rows}:
            db.session.add(SkillInfo(skill_id=sid, skill_en_name=sid, skill_ch_name=sid,
                                     category="qa", description="qa", gemini_prompt="qa", is_active=True))
        db.session.flush()
        for row in rows:
            db.session.add(TextbookExample(
                **{k: row[k] for k in ("id", "skill_id", "problem_text", "source_description", "problem_type", "detailed_solution")},
                source_curriculum=PINS["curriculum"], source_volume=PINS["volume"],
                source_chapter=PINS["chapter"], source_section=PINS["section"],
                notes=json.dumps({"question_anchor": {k: row[k] for k in ("anchor_id", "source_order")}, "image_assets": []}),
            ))
        user = User(username="u05_feedback_qa", password_hash="not-used", role="student", curriculum_code="general")
        db.session.add(user)
        db.session.commit()
        uid = user.id
    client = app.test_client()
    with client.session_transaction() as session:
        session.update(_user_id=str(uid), _fresh=True)
    def next_question(seed):
        response = client.get("/get_next_question", query_string={
            "skill": SKILL, "component_id": f"src_{SID}", "gen_seed": seed, "mode": "type_rotation",
        })
        item = response.get_json()
        assert response.status_code == 200 and item["component_id"] == f"src_{SID}", item
        return item

    for seed in range(1, 24):
        item = next_question(seed)
        if re.search(r"\\frac\s*\{\s*1\s*\}\s*\{\s*4\s*\}", item["question_text"]):
            break
    else:
        pytest.fail("No reviewed variant with reflected base 4")
    assert not {"answer", "correct_answer", "display_answer", "correct_answer_display", "reference_solution"} & item.keys()

    def submit(answer):
        result = client.post("/check_answer", json={
            "question_uid": item["question_uid"], "skill_id": SKILL, "problem_type_id": OP, "answer": {"f": answer},
        })
        assert result.status_code == 200
        return result.get_json()

    for wrong in ("(-1/4)^x", "4"):
        result = submit(wrong)
        assert not result["correct"]
        assert result["correct_answer_display"]["items"] == [{"key": "f", "label": "f(x)", "value": "4^{x}"}]
    for right in ("4^x", "(1/4)^(-x)"):
        # The graded-success question UID is consumed; use independent attempts.
        item = next_question(seed)
        result = submit(right)
        assert result["correct"]
        assert "correct_answer_display" not in result

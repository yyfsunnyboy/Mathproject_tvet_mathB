"""Recognized steps stay intact, and handwriting context follows the question lifecycle."""

from __future__ import annotations

import base64
import io
import json
from pathlib import Path

import pytest
from werkzeug.security import generate_password_hash

from core.handwriting_ai_check import (
    RECOGNITION_INCOMPLETE_REPLY,
    ink_band_count,
    join_recognized_work,
    recognition_is_last_line_only,
)
from models import User, db

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture()
def tutor_app(tmp_path):
    import config as config_module
    from app import create_app

    db_path = tmp_path / "handwriting-lifecycle.db"
    previous_uri = config_module.Config.SQLALCHEMY_DATABASE_URI
    config_module.Config.SQLALCHEMY_DATABASE_URI = "sqlite:///" + str(db_path).replace("\\", "/")
    try:
        app = create_app()
        app.config.update(TESTING=True)
        yield app
    finally:
        config_module.Config.SQLALCHEMY_DATABASE_URI = previous_uri


def test_join_recognized_work_keeps_every_line():
    work = join_recognized_work(
        "x=4",
        ["3x-5=7", "3x=12", "x=4"],
    )
    assert work.splitlines() == ["3x-5=7", "3x=12", "x=4"]
    assert recognition_is_last_line_only(work, ink_bands=4) is False


def test_last_line_only_needs_multiple_ink_bands():
    image = _two_band_png()
    assert ink_band_count(image) >= 2
    assert recognition_is_last_line_only("x=4", ink_band_count(image)) is True
    assert recognition_is_last_line_only("3x=12\nx=4", ink_band_count(image)) is False
    assert recognition_is_last_line_only("x=4", ink_bands=1) is False


def test_handwriting_transient_lifecycle_keeps_same_question():
    script = _lifecycle_script() + """
const steps = ['3x-5=7', '3x=12', 'x=4'];
let state = applyHandwritingTransientLifecycle(null, {
  type: 'ai-check-result',
  questionUid: 'q1',
  recognizedSteps: steps,
  normalizedAnswer: 'x=4',
  recognitionIncomplete: false,
});
state = applyHandwritingTransientLifecycle(state, { type: 'rerender', questionUid: 'q1' });
if (!state || state.recognizedSteps.join('|') !== steps.join('|')) {
  throw new Error('same-question rerender cleared work');
}
state = applyHandwritingTransientLifecycle(state, { type: 'rerender', questionUid: 'q2' });
if (state !== null) throw new Error('next question identity kept old work');
state = applyHandwritingTransientLifecycle({ questionUid: 'q2', recognizedSteps: ['x≤2'] }, { type: 'next-question' });
if (state !== null) throw new Error('next-question button kept old work');
state = applyHandwritingTransientLifecycle({ questionUid: 'q2', recognizedSteps: ['x≤2'] }, { type: 'clear-canvas' });
if (state !== null) throw new Error('clear-canvas kept old work');
state = applyHandwritingTransientLifecycle({ questionUid: 'q1', recognizedSteps: ['x≤2'], recognitionIncomplete: true }, {
  type: 'ai-check-start', questionUid: 'q1', submissionId: 'hw-new'
});
if (state.recognizedSteps.length !== 0 || state.recognitionIncomplete !== false) {
  throw new Error('new AI check did not overwrite old work');
}
state = applyHandwritingTransientLifecycle(state, {
  type: 'ai-check-result',
  questionUid: 'q1',
  recognizedSteps: ['2x>8', 'x>4'],
  normalizedAnswer: 'x>4',
  recognitionIncomplete: false,
});
if (JSON.stringify(state).includes('x≤2')) throw new Error('stale step survived a new check');
if (state.recognizedSteps[0] !== '2x>8') throw new Error('new steps were not stored');

function chatPayload(handwritingTransientState, questionUid) {
  const currentQuestion = { question_uid: questionUid };
  const activeHandwriting = handwritingTransientState
    && handwritingTransientState.questionUid === String((currentQuestion && currentQuestion.question_uid) || '')
    ? handwritingTransientState
    : null;
  return {
    student_answer: (activeHandwriting?.recognizedSteps || []).length
      ? activeHandwriting.recognizedSteps.join('\\n')
      : (activeHandwriting?.normalizedAnswer || ''),
    recognized_steps: activeHandwriting?.recognizedSteps || [],
    recognition_incomplete: activeHandwriting?.recognitionIncomplete === true,
  };
}
const previous = applyHandwritingTransientLifecycle(null, {
  type: 'ai-check-result',
  questionUid: 'q-old',
  recognizedSteps: ['x≤2'],
  normalizedAnswer: 'x≤2',
  recognitionIncomplete: false,
});
const nextQuestion = applyHandwritingTransientLifecycle(previous, { type: 'next-question' });
const nextPayload = JSON.stringify(chatPayload(nextQuestion, 'q-new'));
if (nextPayload.includes('x≤2')) throw new Error('previous student_work leaked into the next /chat_ai payload');
"""
    _run_node(script)


def test_student_visible_reply_rejects_raw_json():
    html = (ROOT / "templates" / "index.html").read_text(encoding="utf-8")
    start = html.index("function stripTutorMarkdownFences")
    end = html.index("function showSuggestions", start)
    script = html[start:end] + """
if (studentVisibleReply({reply: '先把常數移到右邊。'}, 'fallback') !== '先把常數移到右邊。') {
  throw new Error('plain reply was hidden');
}
const unwrapped = studentVisibleReply('{"reply":"先移項","follow_up_prompts":[]}', 'fallback');
if (unwrapped !== '先移項' || unwrapped.includes('{') || unwrapped.includes('"reply"')) {
  throw new Error('raw JSON was shown: ' + unwrapped);
}
if (studentVisibleReply('{"reply": "先移項", "follow_up_prompts": [', 'fallback') !== 'fallback') {
  throw new Error('truncated raw JSON was shown');
}
const latex = '距離公式是 $\\\\sqrt{x^2+y^2}$，你寫的 $\\\\frac{3+(-1)}{2}=1$ 正確。';
const shown = studentVisibleReply({reply: latex}, 'fallback');
if (shown === 'fallback' || !shown.includes('\\\\sqrt{x^2+y^2}') || !shown.includes('\\\\frac{3+(-1)}{2}')) {
  throw new Error('LaTeX reply was hidden: ' + shown);
}
if (studentVisibleReply({reply: '這一步 correct status 都對'}, 'fallback') === 'fallback') {
  throw new Error('plain words were mistaken for schema keys');
}
"""
    _run_node(script)


def test_incomplete_recognition_skips_second_stage(tutor_app, monkeypatch):
    client = _login(tutor_app)
    question_uid = _issue_question(tutor_app, "3x - 5 = 7", "x=4")
    calls = _block_second_stage(monkeypatch)
    response = client.post(
        "/analyze_handwriting",
        json={
            "image_data_url": "data:image/png;base64," + _png_b64(_two_band_png()),
            "normalized_answer": "x=4",
            "recognized_steps": ["x=4"],
            "question_uid": question_uid,
            "question_text": "3x - 5 = 7",
            "expected_answer": "tampered",
        },
    )
    assert response.status_code == 200
    body = response.get_json()
    assert calls["n"] == 0
    assert body["reply"] == RECOGNITION_INCOMPLETE_REPLY
    assert "兩個條件" not in body["reply"]
    assert "x≤2" not in body["reply"]


def test_correct_work_skips_second_stage(tutor_app, monkeypatch):
    client = _login(tutor_app)
    question_uid = _issue_question(tutor_app, "2x - 1 > 7", "x>4")
    calls = _block_second_stage(monkeypatch)
    response = client.post(
        "/analyze_handwriting",
        json={
            "image_data_url": "data:image/png;base64," + _png_b64(_two_band_png()),
            "normalized_answer": "x>4",
            "recognized_steps": ["2x>8", "x>4"],
            "question_uid": question_uid,
            "question_text": "2x - 1 > 7",
            "expected_answer": "tampered",
        },
    )
    assert response.status_code == 200
    body = response.get_json()
    assert calls["n"] == 0
    assert body["handwriting_status"] == "correct"
    assert "2x>8" in body["handwriting_analysis"]["recognized_expression"]


def test_wrong_work_quotes_only_actual_steps(tutor_app, monkeypatch):
    client = _login(tutor_app)
    question_uid = _issue_question(tutor_app, "2x + 3 = 11", "x=4")

    class _Reply:
        text = json.dumps({"reply": "你寫了 x≤2。下一步先改這一筆？", "is_process_correct": False, "correct": False})

    calls = {"n": 0}

    def fake(*_args, **_kwargs):
        calls["n"] += 1
        return _Reply()

    monkeypatch.setattr("core.routes.analysis.call_ai", fake)
    monkeypatch.setattr("core.routes.analysis.call_google_model", fake)
    response = client.post(
        "/analyze_handwriting",
        json={
            "image_data_url": "data:image/png;base64," + _png_b64(_two_band_png()),
            "normalized_answer": "2x=6",
            "recognized_steps": ["2x+3=11", "2x=6"],
            "question_uid": question_uid,
            "question_text": "2x + 3 = 11",
            "expected_answer": "tampered",
        },
    )
    assert response.status_code == 200
    body = response.get_json()
    assert calls["n"] == 1
    assert "x≤2" not in body["reply"]
    assert "兩個條件" not in body["reply"]
    assert "2x+3=11" in body["handwriting_analysis"]["recognized_expression"]


def _login(app):
    with app.app_context():
        if User.query.filter_by(username="hw_life").one_or_none() is None:
            db.session.add(User(
                username="hw_life",
                password_hash=generate_password_hash("pass1234"),
                role="student",
            ))
            db.session.commit()
    client = app.test_client()
    login = client.post("/login", data={"username": "hw_life", "password": "pass1234"})
    assert login.status_code == 302
    return client


def _issue_question(app, question_text: str, correct_answer: str, *, skill_id="test", problem_type_id="") -> str:
    from core.practice_question_store import _STORE

    with app.app_context():
        user_id = User.query.filter_by(username="hw_life").one().id
    question_uid = f"hw-life-{len(_STORE.get(f'user:{user_id}', {}))}"
    _STORE.setdefault(f"user:{user_id}", {})[question_uid] = {
        "question_uid": question_uid,
        "skill_id": skill_id,
        "problem_type_id": problem_type_id,
        "question_text": question_text,
        "correct_answer": correct_answer,
        "status": "generated",
    }
    return question_uid


def _block_second_stage(monkeypatch):
    calls = {"n": 0}

    def fail(*_args, **_kwargs):
        calls["n"] += 1
        raise AssertionError("second stage should not run")

    monkeypatch.setattr("core.routes.analysis.call_ai", fail)
    monkeypatch.setattr("core.routes.analysis.call_google_model", fail)
    return calls


def _two_band_png() -> bytes:
    from PIL import Image

    image = Image.new("L", (80, 80), 255)
    pixels = image.load()
    for x in range(8, 72):
        pixels[x, 12] = 0
        pixels[x, 13] = 0
        pixels[x, 52] = 0
        pixels[x, 53] = 0
    return _png_bytes(image)


def _png_bytes(image) -> bytes:
    buffer = io.BytesIO()
    image.save(buffer, format="PNG")
    return buffer.getvalue()


def _png_b64(image_bytes: bytes) -> str:
    return base64.b64encode(image_bytes).decode("ascii")


def _lifecycle_script() -> str:
    html = (ROOT / "templates" / "index.html").read_text(encoding="utf-8")
    start = html.index("function applyHandwritingTransientLifecycle")
    end = html.index("let handwritingSubmissionSequence", start)
    return html[start:end]


def _node_binary() -> str:
    import os
    import shutil

    found = shutil.which("node")
    if found:
        return found
    local = os.environ.get("LOCALAPPDATA", "")
    candidate = Path(local) / "Programs" / "cursor" / "resources" / "app" / "resources" / "helpers" / "node.exe"
    if candidate.is_file():
        return str(candidate)
    raise AssertionError("node is required for the handwriting lifecycle check")


def _run_node(script: str) -> None:
    import subprocess

    node = _node_binary()
    completed = subprocess.run([node, "-e", script], check=False, capture_output=True, text=True)
    assert completed.returncode == 0, completed.stderr or completed.stdout

ELLIPSE_OPERATION = "elective_a2_u06_origin_foci_axis_equation"
ELLIPSE_SKILL = "gh_EllipseEquationCenteredAtOrigin"


@pytest.mark.parametrize("work", [
    "(x^2)/(2916)+(y^2)/(8100)=1",
    r"\frac{x^2}{2916}+\frac{y^2}{8100}=1",
    "8100x²+2916y²=23619600",
])
def test_ellipse_diagram_and_fraction_bands_do_not_block_transcription(work):
    assert recognition_is_last_line_only(work, 4, problem_type_id=ELLIPSE_OPERATION) is False
    assert recognition_is_last_line_only("x=4", 4, problem_type_id=ELLIPSE_OPERATION) is True
    assert recognition_is_last_line_only("x^2+y^2=", 4, problem_type_id=ELLIPSE_OPERATION) is True
    assert recognition_is_last_line_only("", 4, problem_type_id=ELLIPSE_OPERATION) is False
    assert recognition_is_last_line_only(work, 4) is True


def _ellipse_fraction_and_diagram_png():
    from PIL import Image, ImageDraw
    im = Image.new("RGB", (640, 360), "white")
    d = ImageDraw.Draw(im)
    d.ellipse((65, 20, 185, 160), outline="black", width=3)
    d.line((20, 90, 220, 90), fill="black", width=3)
    d.line((125, 10, 125, 170), fill="black", width=3)
    for x, den, var in ((300, "2916", "x^2"), (420, "8100", "y^2")):
        d.text((x + 10, 86), var, fill="black")
        d.line((x, 105, x + 85, 105), fill="black", width=3)
        d.text((x + 10, 120), den, fill="black")
    d.text((395, 103), "+", fill="black")
    d.text((520, 103), "=1", fill="black")
    d.line((280, 220, 535, 220), fill="black", width=3)
    return _png_bytes(im)


def test_ellipse_actual_analyze_route_retains_recognized_equation(tutor_app, monkeypatch):
    client = _login(tutor_app)
    question_uid = _issue_question(tutor_app, "Find an ellipse equation.", "x^2/5184+y^2/8100=1",
                                   skill_id=ELLIPSE_SKILL, problem_type_id=ELLIPSE_OPERATION)
    image = _ellipse_fraction_and_diagram_png()
    assert ink_band_count(image) >= 2
    work = "(x^2)/(2916)+(y^2)/(8100)=1"
    calls = []
    from core.routes import analysis
    original = analysis._handwriting_structured_analysis
    def spy(expr, *args, **kwargs):
        calls.append(expr)
        return original(expr, *args, **kwargs)
    monkeypatch.setattr(analysis, "_handwriting_structured_analysis", spy)
    class Reply:
        text = json.dumps({"reply": "先確認短半軸，再代入平方關係。", "correct": False})
    monkeypatch.setattr(analysis, "call_ai", lambda *a, **k: Reply())
    monkeypatch.setattr(analysis, "call_google_model", lambda *a, **k: Reply())
    response = client.post("/analyze_handwriting", json={"image_data_url": "data:image/png;base64," + _png_b64(image),
        "normalized_answer": work, "recognized_steps": [work], "question_uid": question_uid})
    assert response.status_code == 200, response.get_json()
    body = response.get_json()
    assert calls == [work], body
    assert not body.get("recognition_incomplete"), body
    assert body["correct"] is False
    assert body["reply"] != RECOGNITION_INCOMPLETE_REPLY

def test_ellipse_exact_reported_variant_ocr_and_tutor(tutor_app, monkeypatch):
    """Use the reported production seed with synthetic ink and a captured OCR-shaped response."""
    from core.domain.promoted.elective_a2_u06_ellipse import domain
    from core.practice_question_store import _STORE
    from core.routes import adaptive_api, analysis
    client = _login(tutor_app)
    question_uid = _issue_question(tutor_app, "ellipse", "", skill_id=ELLIPSE_SKILL, problem_type_id=ELLIPSE_OPERATION)
    sid = 2102631
    payload = domain.build_source(seed=17, domain_operation=ELLIPSE_OPERATION, constraints={"source_id": sid})["payload"]
    assert "144" in payload["question_text"] and "(0,54)" in payload["question_text"]
    correct = dict(payload["correct_answer"])
    assert "5184" in correct["p2"]
    work = "(x^2)/(2916)+(y^2)/(8100)=1"
    wrong = dict(correct, p2=work)
    ok, details = domain.grade_verified_details(payload, wrong)
    assert ok is False and [row["correct"] for row in details] == [True, False]
    assert domain.grade_verified_details(payload, correct)[0] is True
    with tutor_app.app_context():
        uid = User.query.filter_by(username="hw_life").one().id
    stored = _STORE[f"user:{uid}"][question_uid]
    stored.update(payload, question_uid=question_uid, status="generated", skill=ELLIPSE_SKILL)
    with client.session_transaction() as ses:
        ses.update(current_data=stored, current_question_uid=question_uid, current_skill_id=ELLIPSE_SKILL)
    picture = "data:image/png;base64," + _png_b64(_ellipse_fraction_and_diagram_png())
    monkeypatch.setattr(adaptive_api, "_call_ai_handwriting_checker", lambda *a, **k: {
        "recognized_answer": work, "recognized_steps": [work], "mode": "final_answer_only", "confidence": 0.99,
    })
    recognition = client.post("/api/practice/ai-check-handwriting", json={"image_data_url": picture, "question_uid": question_uid})
    assert recognition.status_code == 200, recognition.get_json()
    rec = recognition.get_json()
    assert not rec["recognition_incomplete"], rec
    assert rec["recognized_answer"] == work and rec["is_correct"] is False
    assert rec["completion_state"] == "in_progress"
    original = analysis._handwriting_structured_analysis
    seen = []
    def spy(expr, *a, **k):
        seen.append(expr)
        return original(expr, *a, **k)
    monkeypatch.setattr(analysis, "_handwriting_structured_analysis", spy)
    class Reply:
        text = json.dumps({"reply": "先確認短半軸，再代入平方關係。", "correct": False})
    monkeypatch.setattr(analysis, "call_ai", lambda *a, **k: Reply())
    monkeypatch.setattr(analysis, "call_google_model", lambda *a, **k: Reply())
    response = client.post("/analyze_handwriting", json={"image_data_url": picture,
        "normalized_answer": rec["normalized_answer"], "recognized_steps": rec["recognized_steps"],
        "question_uid": question_uid})
    assert response.status_code == 200, response.get_json()
    result = response.get_json()
    assert seen == [], result  # Do not let the tutor guess which subquestion an unlabeled equation belongs to.
    assert not result.get("recognition_incomplete") and not result["correct"], result
    assert result["handwriting_analysis"]["recognized_expression"] == work
    assert result["handwriting_analysis"]["analysis_source"] == "ellipse_unlabeled_equation"
    assert "若你正在做第 (2) 小題" in result["reply"] and "短軸長除以 2" in result["reply"]
    assert "5184" not in result["reply"]  # No final answer disclosure.


def test_ellipse_no_transcript_allows_image_recognition(tutor_app, monkeypatch):
    client = _login(tutor_app)
    work = "x^2/5184+y^2/8100=1"
    question_uid = _issue_question(tutor_app, "Find the ellipse equation.", work,
        skill_id=ELLIPSE_SKILL, problem_type_id=ELLIPSE_OPERATION)
    from core.routes import analysis
    vision = []
    class Reply:
        text = json.dumps({"expression": work})
    def recognize(*a, **k):
        if k.get("image_path"):
            vision.append(True)
            return Reply()
        # This synthetic single-equation envelope is not an issued multipart
        # checker contract. Only test the actual image retry, not its grade.
        return type("Feedback", (), {"text": json.dumps({"reply": "已讀到方程式。", "correct": False})})()
    monkeypatch.setattr(analysis, "call_ai", recognize)
    monkeypatch.setattr(analysis, "call_google_model", recognize)
    response = client.post("/analyze_handwriting", json={"image_data_url": "data:image/png;base64," + _png_b64(_ellipse_fraction_and_diagram_png()),
        "normalized_answer": "", "recognized_steps": [], "question_uid": question_uid})
    assert response.status_code == 200, response.get_json()
    assert vision == [True]
    assert not response.get_json().get("recognition_incomplete")
    assert response.get_json()["handwriting_analysis"]["recognized_expression"] == work
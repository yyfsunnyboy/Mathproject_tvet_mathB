import base64
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageDraw
import pytest


@pytest.fixture
def practice(tmp_path, monkeypatch):
    from app import create_app
    from config import Config
    from core.domain.promoted.math3a_u01_radians.domain import build_source, planned_type
    from core.practice_question_store import _STORE, get_practice_owner_key
    from models import PracticeAttempt, StudentProblemTypeMastery, User, db

    isolated = tmp_path / "math3a-handwriting.sqlite"
    uri = "sqlite:///" + isolated.as_posix()
    monkeypatch.setenv("MATHPROJECT_DATABASE_URI", uri)
    monkeypatch.setattr(Config, "SQLALCHEMY_DATABASE_URI", uri)
    monkeypatch.setenv("SEED_DB_ONLY", "1")
    monkeypatch.setenv("SECRET_KEY", "isolated-math3a-handwriting-test-only")
    app = create_app(production=True)
    app.config.update(TESTING=True, SESSION_COOKIE_SECURE=False, WTF_CSRF_ENABLED=False)
    with app.app_context():
        assert Path(db.engine.url.database).resolve() == isolated
        user = User(username="qa_m3a_handwriting", password_hash="fixture",
                    role="student", curriculum_code="general")
        db.session.add(user)
        db.session.commit()
        uid = user.id

    source_id = 2101347
    q = build_source(seed=3, domain_operation=planned_type(source_id),
                     constraints={"source_id": source_id})["payload"]
    q["question_uid"] = "math3a-ink-checked"
    assert q["answer"] == {"arc": "10*pi/3", "area": "20*pi/3"}

    @app.before_request
    def remember_server_question():
        owner = get_practice_owner_key()
        monkeypatch.setitem(_STORE, owner, {q["question_uid"]: dict(q)})

    client = app.test_client()
    with client.session_transaction() as session:
        session.update(_user_id=str(uid), _fresh=True, current_curriculum="general")

    yield app, client, q
    with app.app_context():
        assert db.session.query(PracticeAttempt).count() == 0
        assert db.session.query(StudentProblemTypeMastery).count() == 0


def _image(ink):
    image = Image.new("RGB", (240, 100), "white")
    if ink:
        ImageDraw.Draw(image).line((7, 23, 216, 28), fill="black", width=4)
    with BytesIO() as buffer:
        image.save(buffer, format="PNG")
        return "data:image/png;base64," + base64.b64encode(buffer.getvalue()).decode()


def test_math3a_handwriting_gates_verified_wrong_lines_without_rejecting_bare_answers(practice, monkeypatch):
    from core.routes import adaptive_api

    _, client, q = practice
    full = "(1) 10pi/3, (2) 20pi/3"

    def check(answer, steps=(), *, ink=True, process_correct=None, uncertain=False, **extra):
        monkeypatch.setattr(adaptive_api, "_call_ai_handwriting_checker", lambda *_: {
            "mode": "solution_with_steps" if steps else "final_answer_only",
            "confidence": .98,
            "recognized_answer": answer,
            "recognized_steps": list(steps),
            "process_correct": process_correct,
            "recognition_uncertain": uncertain,
            **extra,
        })
        response = client.post("/api/practice/ai-check-handwriting", json={
            "question_uid": q["question_uid"],
            "image_base64": _image(ink),
            # A JSON caller cannot override the trusted store identity.
            "skill_id": "gh_Other",
            "problem_type_id": "fake",
        })
        assert response.status_code == 200
        return response.get_json()

    for ai_verdict in (False, True, None):
        rejected = check(full, ("2+2=5", full), process_correct=ai_verdict, first_error_step=2)
        assert rejected["completion_state"] == "needs_process_revision"
        assert rejected["first_error_step"] == 1
        assert rejected["error_type"] == "arithmetic"
        assert rejected["final_answer_correct"] is True
        assert not rejected["is_correct"] and not rejected["should_record_attempt"]

    latex_error = check(full, ("work summary",), process_correct=True, recognized_latex=r"\(2+2=5\)")
    assert latex_error["completion_state"] == "needs_process_revision"
    assert not latex_error["should_record_attempt"]

    for norm in (check(full), check(full, ("2+2=4", full), process_correct=True),
                 check(full, ("r=4", "2.3+2.1=4.41", full), process_correct=False)):
        assert norm["completion_state"] == "completed"
        assert norm["is_correct"] and norm["should_record_attempt"]

    missing = check("(1) 10pi/3", ("2+2=5",), process_correct=False)
    assert missing["completion_state"] == "in_progress" and not missing["should_record_attempt"]
    blank = check("", ink=False)
    assert blank["completion_state"] == "blank" and not blank["vision_invoked"]
    uncertain = check(full, ("2+2=5",), uncertain=True)
    assert uncertain["completion_state"] == "recognition_uncertain" and not uncertain["should_record_attempt"]

    q.update(problem_type_id="unrelated", component_id="src_2101380")
    untargeted = check(full, ("2+2=5",), process_correct=True)
    assert untargeted["completion_state"] == "completed" and untargeted["is_correct"]

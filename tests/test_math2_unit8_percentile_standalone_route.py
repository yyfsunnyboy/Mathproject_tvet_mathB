from pathlib import Path


def test_math2_percentile_dependent_request_uses_standalone_generated_chart(tmp_path, monkeypatch):
    from app import create_app
    from config import Config
    from models import SkillInfo, User, db

    d = tmp_path / "u8-percentile.db"
    uri = f"sqlite:///{d.as_posix()}"
    monkeypatch.delenv("MATHPROJECT_MATH2_ISOLATED_PREVIEW", raising=False)
    monkeypatch.delenv("MATHPROJECT_MATH2_PUBLIC_PREVIEW", raising=False)
    monkeypatch.setenv("MATHPROJECT_DATABASE_URI", uri)
    monkeypatch.setenv("SEED_DB_ONLY", "1")
    monkeypatch.setenv("SECRET_KEY", "isolated-math2-u8-test-only-key-not-production")
    monkeypatch.setattr(Config, "SQLALCHEMY_DATABASE_URI", uri)
    app = create_app(production=True)
    app.config.update(TESTING=True, SESSION_COOKIE_SECURE=False)
    skill = "gh_VarianceAndStandardDeviation"
    with app.app_context():
        assert Path(db.engine.url.database).resolve() == d
        u = User(username="isolated_u8", password_hash="unused", role="student", curriculum_code="general")
        db.session.add(u)
        db.session.add(SkillInfo(skill_id=skill, skill_en_name=skill, skill_ch_name=skill,
                                 category="test", description="test", gemini_prompt="test", is_active=True))
        db.session.commit()
        uid = u.id
    with app.test_client() as client:
        with client.session_transaction() as sess:
            sess.update(_user_id=str(uid), _fresh=True, current_curriculum="general")
        r = client.get("/get_next_question", query_string={"skill":skill, "textbook_example_id":12930})
        q = r.get_json()
        assert r.status_code == 200, q
        assert q["component_id"] == "src_12930"
        assert q["visual_aids"] and q["choices"]
        assert not q.get("correct_answer")
        from core.practice_question_store import load_current_question

        expected = load_current_question()["correct_answer"]
        incorrect = next(c["label"] for c in q["choices"] if c["label"] != expected)
        body = {"skill_id": skill, "question_uid": q["question_uid"]}
        for answer, correct in ((incorrect, False), (expected, True)):
            graded = client.post("/check_answer", json={**body, "answer": answer})
            assert graded.status_code == 200
            assert graded.get_json()["correct"] is correct

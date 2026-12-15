
def test_general_high_top_review_starts_with_its_own_published_question():
    from app import create_app
    from models import User, db

    app = create_app()
    app.config.update(TESTING=True)
    with app.app_context():
        student = User(username="gh_review_start", password_hash="unused", role="student", curriculum_code="general")
        db.session.add(student)
        db.session.commit()
        uid = student.id
    client = app.test_client()
    with client.session_transaction() as session:
        session.update(_user_id=str(uid), _fresh=True)
    page = client.get("/adaptive_practice?mode=review&curriculum=general")
    assert page.status_code == 200 and "普高總複習" in page.text
    reply = client.post("/api/adaptive/submit_and_get_next",
                        json={"mode": "review", "curriculum": "general", "step_number": 0})
    data = reply.get_json()
    assert reply.status_code == 200, data
    q = data["new_question_data"]
    assert q["skill_id"].startswith("gh_")
    assert q["source"] == "general_high_review"
    assert q["question_text"] and "correct_answer" not in q

    with client.session_transaction() as session:
        private = session["adaptive_runtime"][data["session_id"]]
        expected = private["correct_answer"]
    assert expected != ""
    follow = client.post("/api/adaptive/submit_and_get_next", json={
        "mode": "review", "curriculum": "general", "step_number": 1,
        "session_id": data["session_id"], "user_answer": expected,
    })
    next_data = follow.get_json()
    assert follow.status_code == 200, next_data
    assert next_data["grading_analysis"]["is_correct"] is True
    assert next_data.get("new_question_data", {}).get("skill_id", "").startswith("gh_")

    invalid = client.post("/api/adaptive/submit_and_get_next", json={
        "mode": "review", "curriculum": "general", "step_number": 0,
        "skill_id": "jh_數學1上_FourArithmeticOperationsOfIntegers",
    })
    assert invalid.status_code == 400

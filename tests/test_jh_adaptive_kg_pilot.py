# -*- coding: utf-8 -*-
"""UI-only adaptive preview. All records are synthetic and database is isolated."""
from urllib.parse import quote

import pytest

SCOPE = {"curriculum": "junior_high", "volume": "數學1上", "chapter": "1 整數的運算"}
SKILL = "jh_數學1上_IntegerAdditionOperation"
OTHER = "jh_pilot_fixture_other"
ENTRY = "/adaptive/kg-pilot"
MARKER = "data-adaptive-pilot-entry"
HEADER = "data-adaptive-pilot-header"


@pytest.fixture(scope="module")
def student(tmp_path_factory):
    with pytest.MonkeyPatch.context() as mp:
        mp.setenv("SEED_DB_ONLY", "1")
        from app import create_app
        from config import Config
        from models import db, User, SkillCurriculum, SkillInfo
        uri = f"sqlite:///{(tmp_path_factory.mktemp('adaptive_ui') / 'pilot.db').as_posix()}"
        mp.setattr(Config, "SQLALCHEMY_DATABASE_URI", uri)
        app = create_app(production=False)
        app.config.update(TESTING=True, ADAPTIVE_PILOT_ENABLED=True, ADAPTIVE_PILOT_DB_URI=uri)
        assert app.config["SQLALCHEMY_DATABASE_URI"] == uri
        with app.app_context():
            u = User(username="adaptive_ui_fixture", password_hash="fixture", role="student",
                     curriculum_code="junior_high")
            db.session.add(u)
            for skill, title, chapter, section in (
                (SKILL, "整數加法", SCOPE["chapter"], "1-2 整數的加減"),
                (OTHER, "隔離測試技能", "2 分數的運算", "2-1 測試"),
            ):
                db.session.add(SkillInfo(skill_id=skill, skill_en_name=skill, skill_ch_name=title,
                    category=section, description=title, gemini_prompt="fixture", is_active=True))
                db.session.flush()
                db.session.add(SkillCurriculum(skill_id=skill, curriculum=SCOPE["curriculum"],
                    grade=7, volume=SCOPE["volume"], chapter=chapter, section=section, display_order=1))
            db.session.commit()
            uid = u.id
        client = app.test_client()
        with client.session_transaction() as sess:
            sess["_user_id"] = str(uid)
            sess["_fresh"] = True
        yield app, client


def test_chapter_card_has_one_preview_and_existing_entries(student):
    app, client = student
    volume = {k: v for k, v in SCOPE.items() if k != "chapter"}
    body = client.get("/dashboard", query_string={"view": "curriculum", **volume})
    assert body.status_code == 200
    html = body.get_data(as_text=True)
    assert html.count(MARKER) == 1
    assert "一般練習" in html and "自適應學習" in html
    assert "本章自我評量" in html or "本章總複習" in html
    assert "2 分數的運算" in html
    skills = client.get("/dashboard", query_string={"view": "curriculum", **SCOPE})
    assert skills.status_code == 200 and "整數加法" in skills.get_data(as_text=True)
    assert MARKER not in skills.get_data(as_text=True)


def test_preview_reuses_student_practice_template(student):
    _, client = student
    response = client.get(ENTRY, query_string=SCOPE, follow_redirects=True)
    assert response.status_code == 200
    assert response.request.path == "/practice/" + SKILL
    body = response.get_data(as_text=True)
    assert HEADER in body
    assert "異號整數加法" in body
    for marker in ('id="question-container"', 'id="answer-input"', 'id="submit-button"',
                   'id="handwriting-canvas"', 'id="tutor-model-label"'):
        assert marker in body, marker
    regular = client.get("/practice/" + quote(SKILL, safe=""))
    assert regular.status_code == 200
    regular_body = regular.get_data(as_text=True)
    assert HEADER not in regular_body
    for marker in ('id="question-container"', 'id="answer-input"', 'id="handwriting-canvas"'):
        assert marker in regular_body


def test_scope_and_default_disabled(student):
    app, client = student
    assert client.get(ENTRY, query_string={**SCOPE, "chapter": "2 分數的運算"}).status_code == 404
    assert client.get(ENTRY, query_string={**SCOPE, "curriculum": "general"}).status_code == 404
    assert client.get("/practice/" + OTHER, query_string={"adaptive_kg_pilot": "1"}).status_code == 404
    with pytest.MonkeyPatch.context() as mp:
        mp.setitem(app.config, "ADAPTIVE_PILOT_ENABLED", False)
        assert client.get(ENTRY, query_string=SCOPE).status_code == 404
        body = client.get("/dashboard", query_string={"view":"curriculum",
            "curriculum": SCOPE["curriculum"], "volume": SCOPE["volume"]}).get_data(as_text=True)
        assert MARKER not in body
        assert client.get("/practice/" + quote(SKILL, safe=""),
                          query_string={"adaptive_kg_pilot": "1"}).status_code == 404
    with pytest.MonkeyPatch.context() as mp:
        mp.setitem(app.config, "MATHPROJECT_ENV", "production")
        assert client.get(ENTRY, query_string=SCOPE).status_code == 404
    with pytest.MonkeyPatch.context() as mp:
        mp.setitem(app.config, "TESTING", False)
        assert client.get(ENTRY, query_string=SCOPE).status_code == 404


def test_anonymous_preview_requires_login(student):
    app, _ = student
    guest = app.test_client()
    response = guest.get(ENTRY, query_string=SCOPE)
    assert response.status_code == 302
    assert "login" in response.headers["Location"]

def test_api_closed_loop_and_guard(student):
    app,client=student
    client.get(ENTRY,query_string=SCOPE,follow_redirects=True)
    with client.session_transaction() as sess:
        token=sess["adaptive_pilot_token"]
    def call(action,**data):
        r=client.post("/adaptive/kg-pilot/event",json={"action":action,**data},headers={"X-Adaptive-Pilot":token})
        assert r.status_code==200,r.get_data(as_text=True)
        return r.json
    state=app.extensions["isolated_adaptive_pilot"][token]["state"]
    assert client.post("/adaptive/kg-pilot/event",json={"action":"next"}).status_code==403
    q=call("next")
    assert q==call("next")
    assert not ({"answer","correct_answer","givens","seed","kc_id","posterior","strategy"} & set(q))
    uid=q["question_uid"];expected=state.current["answer"]
    assert call("submit",question_uid=uid,answer="",request_id="miss")["pilot_state"]=="incomplete"
    assert not state.tracker.probabilities
    assert call("pause")["pilot_state"]=="paused"
    assert call("submit",question_uid=uid,answer=expected,request_id="paused")["pilot_state"]=="stale"
    assert call("resume")["pilot_state"]=="ready"
    assert call("next")==q
    wrong=str(int(expected)+1)
    result=call("submit",question_uid=uid,answer=wrong,request_id="wrong")
    assert result["correct"] is False and call("submit",question_uid=uid,answer=wrong,request_id="wrong")==result
    assert len(state.tracker.observations)==1
    diagnostic=call("next")
    assert diagnostic["pilot_phase"]=="diagnosis"
    assert diagnostic["answer_type"]=="single_choice"
    assert "answer" not in diagnostic
    dc=state.current["answer"]
    bad=next(c["label"] for c in diagnostic["choices"] if c["label"]!=dc)
    assert call("submit",question_uid=diagnostic["question_uid"],answer=bad,request_id="diagnosis")["correct"] is False
    offer=call("next")
    assert offer["pilot_state"]=="offer" and offer["can_support"]
    assert call("offer",accept=True)["guidance"]
    verify=call("next")
    assert verify["pilot_phase"]=="verification"
    call("hint",question_uid=verify["question_uid"])
    before=dict(state.tracker.observations)
    assert call("submit",question_uid=verify["question_uid"],answer=state.current["answer"],request_id="hinted")["correct"]
    assert state.tracker.observations==before
    for i in range(3):
        q=call("next")
        assert call("submit",question_uid=q["question_uid"],answer=state.current["answer"],request_id="fresh-"+str(i))["correct"]
    assert call("next")["pilot_state"]=="done"
    assert len(state.verified_strata)==3
    assert call("restart")["pilot_state"]=="ready"
    fresh=app.extensions["isolated_adaptive_pilot"][token]["state"]
    assert fresh is not state and not fresh.tracker.probabilities
    # Same synthetic account, different browser session must not access token.
    other=app.test_client()
    with client.session_transaction() as ss:uid=ss["_user_id"]
    with other.session_transaction() as ss:ss["_user_id"]=uid;ss["_fresh"]=True
    assert other.post("/adaptive/kg-pilot/event",json={"action":"next"},headers={"X-Adaptive-Pilot":token}).status_code==403
    # An expired session remains unknown and doesn't silently restart via POST.
    app.extensions["isolated_adaptive_pilot"][token]["at"]-=1801
    assert call("next")["pilot_state"]=="expired"
    guest=app.test_client()
    assert guest.post("/adaptive/kg-pilot/event",json={"action":"next"},headers={"X-Adaptive-Pilot":token}).status_code==404
    with pytest.MonkeyPatch.context() as mp:
        mp.setitem(app.config,"ADAPTIVE_PILOT_DB_URI","sqlite:///not-the-fixture.db")
        assert client.post("/adaptive/kg-pilot/event",json={"action":"next"},headers={"X-Adaptive-Pilot":token}).status_code==404

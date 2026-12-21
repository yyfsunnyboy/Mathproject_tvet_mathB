"""Flask U04 scratch tests with synthetic source IDs and one synthetic student."""
import json
import os
import re
from hashlib import sha256
from pathlib import Path

from PIL import Image
import pytest

from agent_domains_candidate.math3a_u04_superposition import binding as preview, source_contracts as src


@pytest.fixture
def trial(monkeypatch,tmp_path):
    from config import Config

    data_file=tmp_path/"u04-candidate-runtime.sqlite"
    uri="sqlite:///"+data_file.as_posix()
    monkeypatch.setenv("MATHPROJECT_DATABASE_URI",uri)
    monkeypatch.setattr(Config,"SQLALCHEMY_DATABASE_URI",uri)
    monkeypatch.setenv("SEED_DB_ONLY","1")
    monkeypatch.setenv("SECRET_KEY","isolated-synthetic-u04-test-32-minimum")
    from app import create_app
    from models import SkillCurriculum,SkillInfo,TextbookExample,User,db

    source={k:preview.COVERAGE[k] for k in ("curriculum","volume","chapter","publisher","source")}
    source["rows"]=[]
    for idx,key in enumerate(src.ORDER,1):
        pin=preview.COVERAGE["sources"][key]
        pics=[]
        if key in src.FIGURED:
            name=f"synthetic_{idx}.png"
            image=tmp_path/name
            Image.new("RGB",(8,8),(idx,0,idx)).save(image)
            pics.append({"file":name,"sha256":sha256(image.read_bytes()).hexdigest()})
        stem=f"Synthetic source stem {idx}." if key in src.FIGURED else src._content(key,0)[0]
        source["rows"].append({"id":idx,"source_label":pin["label"],"skill_id":pin["skill_id"],
                               "source_order":idx,"linked_example":pin["linked_example"],"anchor_id":f"synthetic_{idx}",
                               "source_description":f"{pin['label']} [source_type={pin['source_type']} | dedupe=synthetic]",
                               "problem_type":pin["source_type"],"problem_text":stem,"images":pics})
    if os.environ.get("MATH3A_U04_ACTUAL_FIXTURE")=="1":
        snap=Path(__file__).resolve().parents[1]/"instance/u04_verified_source/verified-stage1.json"
        data=snap.read_bytes()
        assert sha256(data).hexdigest()=="925a380cf3070b822162e2f404bd1229363d911e34d00bff8cc29b1a96699522"
        source=json.loads(data)
    else:
        snap=tmp_path/"synthetic_u04.json"
        data=json.dumps(source,ensure_ascii=False).encode("utf8")
        snap.write_bytes(data)
    app=create_app(production=True)
    app.config.update(TESTING=True,SESSION_COOKIE_SECURE=False,WTF_CSRF_ENABLED=False,
                      MATH3A_U04_ISOLATED_CANDIDATE=True,MATH3A_U04_ISOLATED_DB=data_file,
                      MATH3A_U04_ISOLATED_SNAPSHOT=snap,MATH3A_U04_ISOLATED_SNAPSHOT_SHA256=sha256(data).hexdigest())
    with app.app_context():
        assert Path(db.engine.url.database).resolve()==data_file.resolve()
        user=User(username="synthetic_u04",password_hash="unused",role="student",curriculum_code="general")
        db.session.add(user)
        for skill in set(src.OWNERS.values()):
            if db.session.get(SkillInfo,skill) is not None:
                continue
            db.session.add(SkillInfo(skill_id=skill,skill_en_name=skill,skill_ch_name=skill,
                                     category="qa",description="qa",gemini_prompt="qa"))
            db.session.add(SkillCurriculum(skill_id=skill,curriculum="general",grade=11,
                                           volume=source["volume"],chapter=source["chapter"],section="4"))
        for row in source["rows"]:
            anchor={k:row[k] for k in ("anchor_id","source_order")}
            db.session.add(TextbookExample(**{k:row[k] for k in ("id","skill_id","problem_text","source_description","problem_type")},
                         source_curriculum="general",source_volume=source["volume"],source_chapter=source["chapter"],
                         source_section="4",notes=json.dumps({"question_anchor":anchor})))
        db.session.commit()
        uid=user.id
    client=app.test_client()
    with client.session_transaction() as state:
        state.update(_user_id=str(uid),_fresh=True,current_curriculum="general")
        state["chapter_assessment_rounds"]={f"gh:{source['volume']}:{source['chapter']}":"synthetic-u04"}
    return app,client,source


def _safe(question):
    secrets = {"answer", "correct_answer", "reference_solution", "explanation_steps", "expected_answer", "answer_format_example"}
    if isinstance(question, dict):
        assert not secrets & question.keys()
        for value in question.values():
            _safe(value)
    elif isinstance(question, list):
        for value in question:
            _safe(value)


def _stored(app, client, question):
    from flask import session
    from core.practice_question_store import get_question_by_uid

    with client.session_transaction() as state:
        assert "current_answer" not in state
        pointers = dict(state)
    with app.test_request_context():
        session.update(pointers)
        row = get_question_by_uid(question["question_uid"], skill_id=question["skill_id"])
        assert row is not None
        return row


def _submit(client, question, answer):
    args = {k: question[k] for k in ("skill_id", "question_uid", "question_text_hash", "problem_type_id")}
    args["answers" if isinstance(answer, (dict, list)) else "answer"] = answer
    response = client.post("/check_answer", json=args)
    assert response.status_code == 200, response.get_data(as_text=True)[:300]
    return response.get_json()



def _chapter(client, source, pos, path=None):
    url = "/chapter-self-practice"
    query = {k: source[k] for k in ("volume", "chapter")}
    response = client.get(path) if path else client.get(url, query_string=dict(query, item=pos))
    assert response.status_code == 200, (pos, response.get_data(as_text=True)[:200])
    html = response.get_data(as_text=True)
    q = json.loads(re.search(r"const CHAPTER_QUESTION = (.*?);\s*\n", html)[1])
    mode = json.loads(re.search(r"const CHAPTER_ASSESSMENT = (.*?);\s*\n", html)[1])
    assert (pos, 14) == (mode["pos"], mode["total"])
    _safe(q)
    return q, mode


def test_guard_and_drift(trial):
    from core import math3a_u04_candidate_runtime as runtime
    from models import TextbookExample,db

    app,_,source=trial
    with app.test_request_context():
        assert runtime.enabled()
        assert runtime.catalog()["isolated_math3a_u04_candidate"]
        assert all(runtime.staged(skill)[0] for skill in runtime.SKILLS)
    for flag in ("TESTING","MATH3A_U04_ISOLATED_CANDIDATE","MATH3A_U04_ISOLATED_DB"):
        old=app.config[flag]
        app.config[flag]=False
        with app.test_request_context():
            assert runtime.catalog() is None
        app.config[flag]=old
    with app.app_context():
        db.session.get(TextbookExample,source["rows"][0]["id"]).problem_text+="drift"
        db.session.commit()
    with app.test_request_context():
        assert runtime.catalog() is None


def test_chapter_typed_native_fields_and_no_mastery(trial):
    from models import PracticeAttempt,db
    app,client,source=trial
    for pos in range(1,15):
        q,mode=_chapter(client,source,pos)
        assert q["textbook_example_id"]==source["rows"][13+pos]["id"]
        stored=_stored(app,client,q)
        assert _submit(client,q,"reject")["correct"] is False
        key=src.WORKSHEET[pos-1]
        if key=="b1":
            # In radians with the existing first-page keyboard equivalent syntax.
            from sympy import pi,simplify
            from agent_domains_candidate.math3a_u04_superposition import domain
            want={}
            from sympy import latex,sqrt
            from core.domain.promoted.math3a_u03_angle_formulas.candidates.checkers import parse_expr
            for field,(first,second) in stored["correct_answer"].items():
                first,second=parse_expr(first),parse_expr(second)
                r=sqrt(first**2+second**2)
                phase=next(i*pi/12 for i in range(24)
                           if all(simplify(x-y)==0 for x,y in zip(domain.coefficients(r,i*pi/12),(first,second))))
                want[field]=latex(r)+r"\sin(x+("+latex(phase)+"))"
        elif key.startswith("tf") or key=="a7":
            want=stored["correct_answer"]["choice"]
        else:
            want=stored["correct_answer"]
        assert _submit(client,q,want)["correct"] is True,(pos,want)
        if pos in (1,6,10,14):
            ref=client.post("/check_answer",json=dict(
                {k:q[k] for k in ("skill_id","question_uid","question_text_hash","problem_type_id")},
                reference_only=True)).get_json()
            assert ref["reference_solution"] and ref["graded"] is False
            if pos in (10,14):
                assert any(r"\(" in line for line in ref["reference_solution"])
        if pos in (10,11,14):
            assert mode["label"]=="教材原題｜可自動評分" and not mode["regenerate_url"]
        if pos in (10,14):
            assert q.get("image_base64") and q["visual_spec"]["placement"]=="stem_with_handwriting"
        if pos==11:
            assert q.get("image_base64") and q["visual_spec"]["placement"]=="stem"
    q1,_=_chapter(client,source,1)
    q2,_=_chapter(client,source,2)
    params={k:source[k] for k in ("volume","chapter")}
    reroll=client.post("/chapter-self-practice",query_string=dict(params,item=1),data={"action":"regenerate"})
    assert reroll.status_code==303
    assert _chapter(client,source,1,path=reroll.location)[0]["question_text"]!=q1["question_text"]
    assert _chapter(client,source,2)[0]["question_text"]==q2["question_text"]
    with app.app_context():
        assert db.session.query(PracticeAttempt).count()==0


def test_both_skill_entries(trial):
    app,client,source=trial
    for skill in (src.SKILL_PHASE,src.SKILL_EXTREMA):
        response=client.get("/get_next_question",query_string={"mode":"type_rotation","skill":skill,"gen_seed":0})
        assert response.status_code==200,response.get_data(as_text=True)[:300]
        q=response.get_json()
        assert q["practice_stage"]=="basic"
        _safe(q)
        stored=_stored(app,client,q)
        if skill == src.SKILL_PHASE:
            # Rotation may choose either source from the same mastery family.
            label = next(row["source_label"] for row in source["rows"]
                         if row["id"] == stored["textbook_example_id"])
            key = next(key for key, pin in preview.COVERAGE["sources"].items() if pin["label"] == label)
            want = {
                "ex1": "2sin(x+pi/6)",
                "pr1": {"p1": "2sin(x+pi/3)", "p2": "2sin(x+pi/4)"},
                "ex2": "2sin(x-pi/3)",
                "pr2": {"p1": "2sqrt(3)sin(x-pi/6)", "p2": "sqrt(2)sin(x-pi/4)"},
            }[key]
        else:
            want = stored["correct_answer"]
        assert _submit(client,q,want)["correct"] is True

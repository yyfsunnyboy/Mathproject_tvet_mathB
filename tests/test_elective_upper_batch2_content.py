"""Student-path regressions for independent elective A upper Batch 2 report."""
from hashlib import sha256
from base64 import b64decode
from pathlib import Path
import json
import re

import pytest
from werkzeug.security import generate_password_hash
from tests.test_elective_promoted_grading_dispatch import formal_app

ROOT=Path(__file__).resolve().parents[1]

def unit(index):
    return json.loads((ROOT/f"configs/general_high_elective_a1_u0{index}_candidate_coverage.json").read_text(encoding="utf8"))

@pytest.fixture
def student(formal_app):
    from models import User,db
    user=User(username="batch2-qa",role="student",curriculum_code="general",password_hash=generate_password_hash("scratch-only"))
    db.session.add(user);db.session.commit()
    with formal_app.test_client() as client:
        with client.session_transaction() as session:
            session["_user_id"]=str(user.id);session["_fresh"]=True
        yield client

def direct(client,index,key,seed=0):
    cfg=unit(index);pin=cfg["sources"][key]
    response=client.get("/get_next_question",query_string={"skill":pin["skill_id"],"component_id":f"src_{pin['id']}","nav_volume":cfg["volume"],"nav_chapter":cfg["chapter"],"gen_seed":seed})
    assert response.status_code==200
    return response.get_json()

def chapter(client,index,item):
    cfg=unit(index)
    response=client.get("/chapter-self-practice",query_string={"volume":cfg["volume"],"chapter":cfg["chapter"],"item":item})
    assert response.status_code==200
    return json.loads(re.search(r"const CHAPTER_QUESTION = (.*?);\s*\n",response.get_data(as_text=True)).group(1))

def stored(q):
    from core import practice_question_store as store
    with store._STORE_LOCK:
        for questions in store._STORE.values():
            row=questions.get(str(q["question_uid"]))
            if row:
                return row
    raise AssertionError("trusted question missing")

def submit(client,q,value):
    ids={k:q[k] for k in ("question_uid","question_text_hash","skill_id","problem_type_id") if k in q}
    res=client.post("/check_answer",json={**ids,"answer":value})
    assert res.status_code==200,(res.status_code,res.json)
    return res.json

def test_sqrt_coords_exact_and_unicode_with_student_route(student):
    from agent_domains_candidate.elective_a1_u04_function_properties.checkers import check_point_list
    assert check_point_list("(-sqrt(2)/2,-11/2);(sqrt(2)/2,-11/2)",r"(-\frac{\sqrt{2}}{2},-\frac{11}{2});(\frac{\sqrt{2}}{2},-\frac{11}{2})")
    for value in ("(-sqrt(3),-4);(sqrt(3),-4)","(-√3,-4);(√3,-4)"):
        q=direct(student,4,"ex7")
        row=stored(q); answers={p["key"]:p["answer"] for p in row["answer_contract"]["parts"] if p.get("scored",True)}
        answers["local_min_points"]="(-sqrt(3),4);(sqrt(3),4)"
        assert submit(student,q,answers)["correct"] is False
        answers["local_min_points"]=value
        assert submit(student,q,answers)["correct"] is True
    q=direct(student,4,"ex4",2)
    # f=2x⁴−6x²−2, f''=24x²−12; inflections x=±sqrt(2)/2, y=−9/2.
    actual=stored(q); ans={p["key"]:p["answer"] for p in actual["answer_contract"]["parts"] if p.get("scored",True)}
    ans["inflection"]="(-sqrt(2)/2,-9/2);(sqrt(2)/2,-9/2)"
    assert submit(student,q,ans)["correct"] is True
    assert not check_point_list("(-sqrt(3),-4);(sqrt(3),4)",r"(-\sqrt{3},-4);(\sqrt{3},-4)")
    assert not check_point_list("(-sqrt(3),-4);(sqrt(3),-4",r"(-\sqrt{3},-4);(\sqrt{3},-4)")

def test_readable_references_and_original_figures(student):
    for seed in range(1,21):
        for key in ("adv13","adv14"):
            q=direct(student,4,key,seed)
            ref=stored(q)["reference_solution"]
            assert "x--" not in ref and "x^{1}" not in ref,(key,seed,ref)
        q=direct(student,5,"ex1",seed)
        assert r"\(U_n\)" in q["question_text"] and r"\(L_n\)" in q["question_text"]
    q=direct(student,4,"ex7")
    assert "列表如下" not in stored(q)["reference_solution"]
    assert "極小點" in stored(q)["reference_solution"]
    for item in (12,14):
        q=chapter(student,5,item)
        row=stored(q)
        media=row.get("figure_media") or q.get("figure_media")
        assert media
        expected=unit(5)["worksheet"][item-1]["example"]
        pin=next(p for p in unit(5)["sources"].values() if p["id"]==expected)
        assert sha256(b64decode(media[0]["url"].split(",",1)[1])).hexdigest() in pin["figure_sha256"]
    q=chapter(student,6,9)
    assert r"y=2" in q["question_text"] and r"y=x^3-6x^2+2" in q["question_text"]
    row=stored(q); assert row["correct_answer"]=={"answer":"108"}
    assert submit(student,q,{"answer":"109"})["correct"] is False
    assert submit(student,q,{"answer":"108"})["correct"] is True

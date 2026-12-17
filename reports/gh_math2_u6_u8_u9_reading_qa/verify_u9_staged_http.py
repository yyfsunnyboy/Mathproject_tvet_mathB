"""Full U9 stage progression in actual student HTTP endpoints."""
from __future__ import annotations
import os,sys
from collections import Counter
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from verify_u9_exact_objective_http import (
    app,authenticated,attempt,db,load_current_question,request_fixed,uid,
)
from core.general_high_math2_u9_staged import unit
from core.general_high_practice_policy import _catalog,_validated_routes,general_high_stage_routes
from core.practice_type_mastery import get_skill_type_progress
from models import User,TextbookExample
skills=unit()["skills"]
with app.test_request_context():
    assert all(not general_high_stage_routes(sid) for sid in skills)
os.environ["MATHPROJECT_MATH2_MIDDLE_STAGED"]="1"
_catalog.cache_clear(); _validated_routes.cache_clear()
with app.app_context():
    u=User(username="u9_stage_progress_isolated", password_hash="unused", role="student", curriculum_code="general")
    db.session.add(u);db.session.commit();student_id=u.id
totals=Counter()
def wrong_value(ans):
    if isinstance(ans,dict):
        return {**ans,next(iter(ans)):"NOT_A_VALID_ANSWER"}
    if isinstance(ans,list):
        return ["Z"]
    if str(ans) in "ABCDE":
        return "B" if ans=="A" else "A"
    return "999999999"
with app.test_client() as client:
    with client.session_transaction() as sess:
        sess.update(_user_id=str(student_id),_fresh=True,current_curriculum="general")
    for sk in skills:
        with app.test_request_context():
            routes=general_high_stage_routes(sk)
        seen=set()
        assert routes
        for j in range(len(routes)):
            response=client.get("/get_next_question",query_string=dict(skill=sk,mode="type_rotation",gen_seed=17))
            q=response.get_json()
            assert response.status_code==200,(sk,j,response.status_code,q)
            k=q["mastery_problem_type_id"];c=q["component_id"]
            assert "correct_answer" not in q and k not in seen and c in routes[k][1]
            assert q["practice_stage"]==routes[k][0]
            totals[q["practice_stage"]]+=1
            seen.add(k)
            current=load_current_question();answer=current["correct_answer"]
            if len(c.split("_"))==2 and int(c.split("_")[1]) in (12950,12951,12952,12953,12959):
                assert "作圖供自我檢查，不自動評分" in q["question_text"]
                assert q["diagram_spec"]["type"]=="gh_scatter_blank_grid"
            bad=attempt(client,current,wrong_value(answer))
            assert bad.status_code==200 and bad.get_json()["correct"] is False,(c,bad.status_code,bad.get_json())
            good=attempt(client,current,",".join(map(str,answer)) if isinstance(answer,list) else answer)
            assert good.status_code==200 and good.get_json()["correct"] is True,(c,good.status_code,good.get_json())
            print("U9_STAGED_HTTP_PASS",c,k,q["practice_stage"],flush=True)
        assert seen==set(routes)
    assert dict(totals)==dict(basic=5,advanced=5,assessment=11)
    def mastery_counts():
        from flask import session
        with app.test_request_context():
            session["current_curriculum"]="general"
            return {sk:get_skill_type_progress(student_id,sk)["mastered_count"] for sk in skills}
    before=mastery_counts()
    assert sum(before.values())==21,before
    for rid,ans in ((12948,"A"),(12954,dict(part_1="D",part_2="B",part_3="A",part_4="C")),
                    (12960,"C"),(12963,dict(part_1="A",part_2="168"))):
        q,current=request_fixed(client,rid)
        assert not q.get("mastery_problem_type_id")
        assert attempt(client,current,ans).get_json()["correct"] is True
    q,current=request_fixed(client,12947)
    assert q["check_mode"]=="ungraded_self_study"
    assert mastery_counts()==before
with app.app_context():
    row=db.session.get(TextbookExample,12952)
    before=row.problem_text
    row.problem_text+=" "
    db.session.commit()
    assert not general_high_stage_routes("gh_CorrelationCoefficient")
    row.problem_text=before
    db.session.commit()
    assert general_high_stage_routes("gh_CorrelationCoefficient")
print("U9_STAGE_DONE",totals,"fixed attempts do not add mastery",flush=True)

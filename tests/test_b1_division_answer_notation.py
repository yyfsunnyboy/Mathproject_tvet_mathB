from importlib import import_module

from core.gencode.answer_grading import grade_answer_for_current_question
from core.gencode.answer_payload import refresh_runtime_question_session
from core.handwriting_ai_check import HandwritingCheckContext, deterministic_final_answer_check, normalize_multi_part_handwriting_answer
from test_b1_remainder_staged_practice import practice_session

REM="vh_數學B1_RemainderTheorem"
FAC="vh_數學B1_FactorTheorem"


def make(sid,cid):
    return refresh_runtime_question_session(import_module("skills."+sid).generate(seed=0,component_id=f"src_{cid}"))


def test_routed_notation_with_negative_cases():
    for sid, ids, prefix in (
        (REM,(4627,4644,4658,4669),("a","b")),
        (FAC,(4647,4652,4662),("a","b")),
        (FAC,(4646,4651,4661),("k",)),
        (REM,(4641,),("f(x)",)),
        (FAC,(4648,4653,4663),("f(x)",)),
        (REM,(4645,4659,4670),("r(x)",)),
    ):
        for cid in ids:
            q=make(sid,cid)
            raw=q["correct_answer"]
            yes={**raw,**{k:f"{name} ＝ {raw[k]}" for k,name in zip(raw,prefix)}}
            assert grade_answer_for_current_question(yes,q,sid)["correct"],(cid,yes)
            first=raw["part_1"]
            invalid=("z="+first,"a=b="+first,"f(2)="+first,f"{prefix[0]}={first}=1")
            if prefix[0]=="r(x)":
                invalid+=("f(x)="+first,)
            for value in invalid:
                assert not grade_answer_for_current_question({**raw,"part_1":value},q,sid)["correct"],(cid,value)


def test_symbolic_formats_and_different_function_or_argument():
    for cid in (4638,4640,4664,4666):
        q=make(REM,cid)
        answers=q["correct_answer"]
        for fmt in (lambda a:"$"+a+"$",lambda a:a.upper().replace("(","（").replace(")","）"),
                    lambda a:a.replace("(",r"\left(").replace(")",r"\right)")):
            assert grade_answer_for_current_question({k:fmt(a) for k,a in answers.items()},q,REM)["correct"]
        for wrong in (answers["part_2"],"g(-1)","f(-1)=0","f{-1}"):
            assert not grade_answer_for_current_question({**answers,"part_1":wrong},q,REM)["correct"]


def test_ocr_keeps_correct_or_wrong_field_variable():
    q=make(REM,4644)
    ctx=HandwritingCheckContext(skill_id=REM,component_id="src_4644",answer_type="multi_part",
        answer_contract=q["answer_contract"],correct_answer=q["correct_answer"])
    for raw in ({"part_1":"ａ＝２","part_2":"b=0"},"(1) a=2\n(2) b=0","b=0,a=2"):
        mapped=normalize_multi_part_handwriting_answer(raw,ctx)
        assert deterministic_final_answer_check(mapped,ctx),mapped
    for raw in ({"part_1":"b=2","part_2":"b=0"},"(1) b=2\n(2) a=0","z=2,b=0","a=2,a=0"):
        mapped=normalize_multi_part_handwriting_answer(raw,ctx)
        assert not deterministic_final_answer_check(mapped,ctx),mapped


def test_real_student_http_bad_label_then_correct(practice_session):
    from _practice_served_question import stored_answer
    _,client,_,_=practice_session
    for cid in (4644,4641,4645,4638):
        response=client.get("/get_next_question",query_string={"skill":REM,"component_id":f"src_{cid}","gen_seed":0})
        q=response.get_json()
        assert response.status_code==200 and q["component_id"]==f"src_{cid}",q
        assert "correct_answer" not in q
        raw=stored_answer(q)
        if cid==4644:
            assert [p["label"] for p in q["answer_contract"]["parts"]]==["a 之值","b 之值"]
            yes={"part_1":f"ａ＝{raw['part_1']}","part_2":f"b={raw['part_2']}"}
            bad={**raw,"part_1":f"b={raw['part_1']}"}
        elif cid==4638:
            yes={k:"$"+v.upper()+"$" for k,v in raw.items()}
            bad={**raw,"part_1":raw["part_2"]}
        else:
            yes={**raw,"part_1":f"{'f(x)' if cid==4641 else '餘式'}={raw['part_1']}"}
            bad={**raw,"part_1":f"z={raw['part_1']}"}
        body={"skill_id":REM,"question_uid":q["question_uid"]}
        wrong=client.post("/check_answer",json={**body,"answers":bad})
        assert wrong.status_code==200 and not wrong.get_json()["correct"],wrong.get_json()
        right=client.post("/check_answer",json={**body,"answers":yes})
        assert right.status_code==200 and right.get_json()["correct"],right.get_json()

def test_factor_theorem_real_student_inputs(practice_session):
    from _practice_served_question import stored_answer
    from models import SkillCurriculum, SkillInfo, db

    app,client,_,_=practice_session
    with app.app_context():
        db.session.add(SkillInfo(skill_id=FAC,skill_en_name=FAC,skill_ch_name="因式定理",
            category="fixture",description="fixture",gemini_prompt="fixture",is_active=True))
        db.session.add(SkillCurriculum(skill_id=FAC,curriculum="vocational",grade=10,volume="數學B1",
            chapter="3 多項式的運算",section="3-2 餘式定理與因式定理",display_order=2))
        db.session.commit()
    for cid in (4646,4647,4648):
        r=client.get("/get_next_question",query_string={"skill":FAC,"component_id":f"src_{cid}","gen_seed":0})
        q=r.get_json()
        assert r.status_code==200 and q["component_id"]==f"src_{cid}",q
        answer=stored_answer(q)
        prefix={4646:"k",4647:"a",4648:"y"}[cid]
        body={"skill_id":FAC,"question_uid":q["question_uid"]}
        wrong=client.post("/check_answer",json={**body,"answers":{**answer,"part_1":"q="+answer["part_1"]}})
        assert wrong.status_code==200 and not wrong.get_json()["correct"]
        right=client.post("/check_answer",json={**body,"answers":{**answer,"part_1":prefix+"="+answer["part_1"]}})
        assert right.status_code==200 and right.get_json()["correct"],right.get_json()

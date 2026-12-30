import json
from types import SimpleNamespace
import pytest
from core.junior_kangxuan_11_candidate import anchor, generate, reviewed_order, skill_for, stage, ORIGINAL_ONLY, DRAWING
from core.checkers.multi_part_answer_checker import check_multi_part_answer

def test_candidate_seed_variants():
    assert len({anchor(i) for i in range(4,38)})==34
    assert [stage(i) for i in range(31,38)].count("assessment")==6
    assert stage(33)=="reference"
    for order in range(4,38):
        if order in ORIGINAL_ONLY:
            with pytest.raises(ValueError):
                generate(order,1)
            continue
        assert len({repr(generate(order,seed).get("visual_spec"))+generate(order,seed)["question_text"] for seed in range(20)})>1
        for seed in range(20):
            p=generate(order,seed)
            assert p==generate(order,seed)
            if order in DRAWING:
                assert p["graded"] is False
                assert p["visual_spec"]["kind"]=="number_line_canvas"
                continue
            expected=p["correct_answer"]
            grade=lambda user:check_multi_part_answer(user,expected,answer_contract=p["answer_contract"])
            assert grade(expected)["is_correct"], (order,seed)
            wrong=dict(expected,part_1="999")
            assert not grade(wrong)["is_correct"], (order,seed)
            assert not grade(dict(list(expected.items())[1:]))["is_correct"]

def test_anchor_is_verified_against_private_receipt(monkeypatch):
    from core import junior_kangxuan_originals
    monkeypatch.setattr(junior_kangxuan_originals,"entry_for_junior_reviewed_row",lambda r: {"mode":"ungraded"} if r.id in (1,88) else None)
    row=SimpleNamespace(id=1,skill_id=skill_for(31),source_curriculum="junior_high",source_volume="數學1上",source_chapter="1 整數的運算",source_section="1-1 負數與數線",
          notes=json.dumps({"question_anchor":{"source_order":31,"anchor_id":anchor(31),"publisher":"kangxuan"}}))
    assert reviewed_order(row)==31
    row.id=88
    assert reviewed_order(row)==31
    row.id=90
    assert reviewed_order(row) is None
    row.id=1
    row.source_section="1-2"
    assert reviewed_order(row) is None
def test_native_review_bundle_preflight_does_not_forge_review(tmp_path):
    from scripts.prepare_junior_kangxuan_11_v3_candidate import prepare
    from core.junior_kangxuan_11_candidate import OPERATIONS,build,validate,adapt
    proof=prepare(tmp_path/"pending")
    assert not proof["passed"]
    assert set(proof["blockers"])=={"human_review_not_approved","approved_revision_mismatch"}
    assert len(proof["bundle"]["skill_bindings"])==4
    assert len(OPERATIONS)==30
    for op in OPERATIONS:
        matrix=build(seed=17,domain_operation=op)
        assert validate(matrix)
        assert adapt(matrix,domain_operation=op)["correct_answer"]==matrix["answer"]
        assert not validate(dict(matrix,answer={"part_1":"-9999"}))

def test_independent_math_oracle_and_set_exactness():
    import re
    from fractions import Fraction
    from core.checkers.solution_set_checker import check_solution_set_answer
    for seed in range(20):
        p=generate(31,seed)
        n,low,delta=map(int,re.findall(r"\d+",p["question_text"]))
        assert p["correct_answer"]==dict(part_1=str(low-n),part_2=str(n-delta))
        for order in (20,21,22,23,36):
            p=generate(order,seed)
            expected=p["correct_answer"]["part_1"]
            members=expected.split(",")
            continued=",".join(members+[members[0]])
            opts=p["answer_contract"]["parts"][0]
            assert check_solution_set_answer(",".join(reversed(members)),expected,answer_contract=opts)
            assert not check_solution_set_answer(continued,expected,answer_contract=opts)
            if len(members)>1:
                assert not check_solution_set_answer(",".join(members[:-1]),expected,answer_contract=opts)
            if order in (20,21):
                assert Fraction(members[0])==-Fraction(members[1])

def test_authenticated_student_stage_and_chapter(monkeypatch):
    from app import app
    from models import SkillInfo, TextbookExample, User, db
    from core import junior_kangxuan_11_candidate as c, junior_kangxuan_11_runtime as r
    from core.gencode import registered_operation_dispatch as dispatch
    from core.practice_type_mastery import get_skill_type_progress
    from core.b1_practice_stages import pick_stage
    from core.session import get_current

    assert "pytest_isolated" in str(app.config["SQLALCHEMY_DATABASE_URI"])
    with app.app_context():
        user=User(username="kx11-stage-fixture",email="kx11-stage-fixture@example.org",role="student",password_hash="unused-in-session-test")
        db.session.add(user)
        for skill_id in c.SKILLS:
            if not db.session.get(SkillInfo,skill_id):
                db.session.add(SkillInfo(skill_id=skill_id,skill_en_name="source",skill_ch_name="source",description="fixture",gemini_prompt="fixture"))
        db.session.commit()
        db.session.add(TextbookExample(id=10033,skill_id=c.skill_for(33),problem_text="Synthetic drawing prompt",
                       source_description="synthetic route fixture",source_curriculum="junior_high", source_volume=r.VOLUME,
                       source_chapter=r.CHAPTER,source_section=r.SECTION,notes="{}"))
        db.session.commit()
        uid=str(user.id)
    with app.test_request_context():
        assert r.catalog()=={}
    monkeypatch.setattr(c,"reviewed_order",lambda source:source.order)
    mapped=c.resolve_catalog([SimpleNamespace(id=10000+i,order=i) for i in range(4,38)])
    monkeypatch.setattr(r,"_fresh_catalog",lambda:mapped)
    monkeypatch.setattr(dispatch,"resolve_operation_callables",lambda domain,op:{"handler":c.build,"validator":c.validate,"payload_adapter":c.adapt})
    skill=c.skill_for(31)
    with app.test_request_context():
        stages=get_skill_type_progress(int(uid),skill)["stages"]
        assert [len(s["types"]) for s in stages]==[4,1,1]
        assert pick_stage(stages)["id"]=="basic"
        slots=r.worksheet()
        assert len(slots)==7 and [s["graded"] for s in slots]==[True,True,False,True,True,True,True]
    monkeypatch.setitem(app.config,"WTF_CSRF_ENABLED",False)
    with app.test_client() as client:
        with client.session_transaction() as session:
            session["_user_id"]=uid
            session["_fresh"]=True
        response=client.get("/get_next_question",query_string={"skill":skill,"mode":"type_rotation"})
        assert response.status_code==200,response.get_data(as_text=True)[:500]
        payload=response.get_json()
        assert payload["question_text"]
        assert payload["question_uid"]
        assert "correct_answer" not in payload
        assert not get_current().get("practice_stage_review")
        def submit(answer, active_skill=skill):
            return client.post("/check_answer",json={"skill_id":active_skill,"question_uid":get_current()["question_uid"],"answer":answer})
        bad=submit({"part_1":"999"})
        assert bad.status_code==200 and not bad.get_json()["correct"], bad.get_json()
        good=submit(get_current()["correct_answer"])
        assert good.status_code==200 and good.get_json()["correct"], good.get_json()
        from models import StudentProblemTypeMastery
        assert good.get_json().get("mastered_types")==1, (get_current().get("mastery_problem_type_id"),get_current().get("problem_type_id"),[(row.problem_type_id,row.status) for row in StudentProblemTypeMastery.query.filter_by(user_id=int(uid)).all()])
        assert client.get("/get_next_question",query_string={"skill":skill,"review_stage":"advanced"}).status_code==400
        for expected_stage in ("basic","basic","basic","advanced","assessment"):
            fresh=client.get("/get_next_question",query_string={"skill":skill,"mode":"type_rotation"}).get_json()
            assert fresh.get("practice_stage")==expected_stage
            assert submit(get_current()["correct_answer"]).get_json()["correct"]
        assert sum(row.status=="MASTERED" for row in StudentProblemTypeMastery.query.filter_by(user_id=int(uid)))==6
        review=client.get("/get_next_question",query_string={"skill":skill,"review_stage":"advanced"})
        assert review.status_code==200 and get_current().get("practice_stage_review") is True
        assert submit(get_current()["correct_answer"]).get_json()["correct"]
        from core import junior_kangxuan_originals as originals
        monkeypatch.setattr(originals,"entry_for_junior_reviewed_row",
                            lambda row:{"reference_solution":["Synthetic verified example"]} if row and row.id==10033 else None)
        query={"volume":r.VOLUME,"chapter":r.CHAPTER}
        def chapter(pos):
            response=client.get("/chapter-self-practice",query_string=dict(query,item=pos))
            assert response.status_code==200
            assert get_current()["chapter_assessment"]
            return get_current()
        initial=chapter(1)
        adjacent=chapter(2)
        regenerated=client.post("/chapter-self-practice",query_string=dict(query,item=1),data={"action":"regenerate"})
        assert regenerated.status_code==303
        assert chapter(1)["question_text"]!=initial["question_text"]
        assert chapter(2)["question_text"]==adjacent["question_text"]
        for pos in range(1,8):
            question=chapter(pos)
            if pos==3:
                action=client.post("/check_answer",json={"skill_id":question["skill_id"],
                                   "question_uid":question["question_uid"],"reference_only":True})
                assert action.get_json()["graded"] is False
                assert action.get_json()["reference_solution"]==["Synthetic verified example"]
                continue
            denied=client.post("/check_answer",json={"skill_id":question["skill_id"],
                              "question_uid":question["question_uid"],"reference_only":True})
            assert denied.status_code==403 and "reference_solution" not in denied.get_json()
            assert submit(question["correct_answer"],question["skill_id"]).get_json()["correct"]
            if pos==2:
                assert len(question["correct_answer"])==5
        assert sum(row.status=="MASTERED" for row in StudentProblemTypeMastery.query.filter_by(user_id=int(uid)))==6

def test_generated_handwriting_transcription_and_select_contract():
    from core.handwriting_ai_check import HandwritingCheckContext, normalize_multi_part_handwriting_answer
    from core.practice_student_payload import student_question_payload

    p=dict(generate(31,7),skill_id=skill_for(31))
    ctx=HandwritingCheckContext(skill_id=p["skill_id"],problem_type_id=p["problem_type_id"],
                                answer_type=p["answer_type"],correct_answer=p["correct_answer"],
                                answer_contract=p["answer_contract"])
    expected=p["correct_answer"]
    partial=normalize_multi_part_handwriting_answer("(1) "+expected["part_1"],ctx)
    assert not check_multi_part_answer(partial,expected,answer_contract=p["answer_contract"])["is_correct"]
    whole=normalize_multi_part_handwriting_answer("(1) "+expected["part_1"]+"\n(2) "+expected["part_2"],ctx)
    assert check_multi_part_answer(whole,expected,answer_contract=p["answer_contract"])["is_correct"]
    for order, options in [(24,["是","否"]),(11,["<","=",">"])]:
        public=student_question_payload(dict(generate(order,9),skill_id=skill_for(order)))
        assert "correct_answer" not in public
        assert public["answer_contract"]["parts"][0]["choices"]==options

def test_number_line_uses_real_shared_canvas_runtime():
    import shutil
    import subprocess
    from pathlib import Path
    node=shutil.which("node")
    if not node:
        pytest.skip("Node runtime unavailable; browser renderer test cannot run")
    specs=[generate(order,18)["visual_spec"] for order in (8,10,11,32)]
    root=Path(__file__).resolve().parents[1]
    code="""
const assert=require('assert');
const fs=require('fs');
const render=require('./static/js/visual_spec.js');
for (const spec of JSON.parse(fs.readFileSync(0,'utf8'))) {
    assert(render.isVisualSpecRenderable(spec));
    for (const width of [390,1024]) {
        const projected=render.projectLabeledPoints(spec,{x:0,y:0,width,height:235}).points;
        for (const p of spec.points) {
            assert(Number.isFinite(projected[p.label].x));
            assert(Number.isFinite(projected[p.label].y));
            assert(projected[p.label].x>0 && projected[p.label].x<width);
        }
    }
}
"""
    done=subprocess.run([node,"-e",code],input=json.dumps(specs),cwd=root,text=True,capture_output=True)
    assert done.returncode==0,done.stderr


def test_number_line_mixed_number_equivalence_regression():
    # The exact reported number-line problem: F=5/3 and G=-9/5.
    from core.domain.promoted.junior_kangxuan_11_numbers.domain import generate as promoted_generate
    q = promoted_generate(10, 0)
    expected = q["correct_answer"]
    assert expected == {"part_1": "5/3", "part_2": "-9/5"}
    def grade(f, g):
        return check_multi_part_answer({"part_1": f, "part_2": g}, expected, answer_contract=q["answer_contract"])
    for f, g in [(r"1\frac{2}{3}", r"-1\frac{4}{5}"), ("1 2/3", "−1 4/5"), ("5/3", "-9/5"), ("1((2)/(3))", "-1((4)/(5))"), ("1.(6)", "-1.8"), (r"1.\overline{6}", "−1.8"), ("1又2/3", "−1又4/5")]:
        assert grade(f, g)["is_correct"]
    assert not grade("12/3", "-14/5")["is_correct"]
    result = grade(r"1\frac{2}{3}", "-1/5")
    assert result["failed_parts"] == ["part_2"]
    assert not grade("1 3/2", "-1 4/5")["is_correct"]
    assert not grade("1.67", "-1.8")["is_correct"]


def test_number_line_mathlive_mixed_fraction_submit_regression():
    """Exercise actual JS serialization before the authoritative multipart checker."""
    import json, shutil, subprocess
    from fractions import Fraction
    from core.domain.promoted.junior_kangxuan_11_numbers.domain import generate
    node=shutil.which("node")
    assert node, "Node required for production MathLive conversion QA"
    def latex(value, compact=False):
        v=Fraction(value);n,d=divmod(abs(v.numerator),v.denominator)
        sign="-" if v<0 else ""
        if not d:return sign+str(n)
        if compact and d<10 and v.denominator<10:
            return sign+(str(n) if n else "")+r"\frac"+str(d)+str(v.denominator)
        return sign+(str(n) if n else "")+r"\frac{"+str(d)+"}{"+str(v.denominator)+"}"
    questions=[generate(10,seed) for seed in range(100)]
    q_report=next(q for q in questions if q["correct_answer"]=={"part_1":"5/3","part_2":"-7/5"})
    answers=[q["correct_answer"] for q in questions]
    samples=[latex(v,compact) for a in answers for v in a.values() for compact in (False,True)]
    negatives=[r"1\frac{3}{2}",r"-1\frac{4}{3}",r"1\frac{2}{0}",r"1\frac{1}{3}",r"-1\frac{3}{5}"]
    checks=[r"\frac{12}{3}",r"2*\frac{1}{3}",r"1,2\frac{1}{3}",r"-1\enspace\frac25",r"1\,\frac{2}{3}"]
    script=r"const k=require('./static/js/mathlive_input.js');const args=JSON.parse(process.argv[1]);console.log(JSON.stringify(args.map(k.mathliveLatexToPlain)));"
    normalized=json.loads(subprocess.check_output([node,"-e",script,json.dumps(samples+negatives+checks)],encoding="utf8"))
    for idx,q in enumerate(questions):
        for offset in (0,1):
            f,g=normalized[idx*4+offset],normalized[idx*4+2+offset]
            assert check_multi_part_answer({"part_1":f,"part_2":g},q["correct_answer"],answer_contract=q["answer_contract"])["is_correct"],(idx,f,g)
    for bad in normalized[len(samples):len(samples)+len(negatives)]:
        assert not check_multi_part_answer({"part_1":bad,"part_2":"-7/5"},q_report["correct_answer"],answer_contract=q_report["answer_contract"])["is_correct"]
    assert normalized[-5:] == ["12/3","2*1/3","1,2 1/3","-1 2/5","1 2/3"]

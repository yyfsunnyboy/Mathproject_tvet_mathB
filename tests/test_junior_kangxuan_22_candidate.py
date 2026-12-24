from types import SimpleNamespace
from math import gcd,lcm

from core import junior_kangxuan_22_candidate as c
from core.checkers.multi_part_answer_checker import check_multi_part_answer


def grade(p,values):
    return check_multi_part_answer(values,p["correct_answer"],answer_contract=p["answer_contract"])["is_correct"]


def discriminator(divisor,total,answers):
    return divisor!=total==int(answers["part_1"])<20 and list(answers.values())[1:]==["否","是"]

def test_native_gcd_lcm_table_and_selection(tmp_path):
    from scripts.prepare_junior_kangxuan_22_v3_candidate import prepare
    assert set(prepare(tmp_path/"pending")["blockers"])=={"human_review_not_approved","approved_revision_mismatch"}
    assert len(c.OPERATIONS)==34
    assert len({c.mastery_for(i) for i in c.OPERATIONS.values()})==33
    for operation,order in c.OPERATIONS.items():
        assert len({str(c.generate(order,seed)) for seed in range(20)})>1
        for seed in range(20):
            p=c.adapt(c.build(seed=seed,domain_operation=operation),domain_operation=operation)
            answers=p["correct_answer"]
            assert grade(p,answers),(order,seed,answers)
            assert not grade(p,dict(answers,part_1="999999"))
            assert not grade(p,dict(list(answers.items())[1:]))
            if order==31:
                factor,multiple=answers["part_1"],answers["part_2"]
                assert factor!=multiple and len(p["table_data"]["rows"])==10
                assert grade(p,{"part_1":",".join(reversed(factor.split(","))),"part_2":multiple})
                assert not grade(p,{"part_1":factor+","+factor.split(",")[0],"part_2":multiple})
                assert not grade(p,{"part_1":multiple,"part_2":factor})
            if order==35:
                x,y=(len(row[1].split("、")) for row in p["table_data"]["rows"])
                assert int(answers["part_1"])==lcm(x,y)
            if order==36:
                a,b=p["table_data"]["rows"]
                divisor=int(a[2]); total=int(b[2])
                assert discriminator(divisor,total,answers)
                people=(7*divisor,5*divisor)
                expected=[d for d in range(1,divisor+1) if all(v%d==0 for v in people) and sum(people)//d<20]
                assert expected==[divisor]


def test_2_2_real_chapter_multi_part_and_table(monkeypatch):
    from app import app
    from models import SkillInfo,User,StudentProblemTypeMastery,db
    from core import junior_kangxuan_11_runtime as runtime
    from core.gencode import registered_operation_dispatch as dispatch
    from core.session import get_current

    assert "pytest_isolated" in str(app.config["SQLALCHEMY_DATABASE_URI"])
    with app.app_context():
        user=User(username="kx22-stage-fixture",role="student",password_hash="session-only")
        db.session.add(user)
        for skill in c.SKILLS:
            if not db.session.get(SkillInfo,skill):
                db.session.add(SkillInfo(skill_id=skill,skill_en_name="fixture",skill_ch_name="fixture",description="fixture",gemini_prompt="fixture"))
        db.session.commit()
        uid=str(user.id)
    with app.test_request_context():
        assert not runtime.worksheet_scope(*c.SCOPE[1:])[1]
    monkeypatch.setattr(c,"reviewed_order",lambda row:row.order)
    catalog=c.resolve_catalog([SimpleNamespace(id=22000+i,order=i) for i in range(1,37)])
    monkeypatch.setattr(runtime,"_fresh_catalog_22",lambda:catalog)
    def native(domain,key):
        assert domain==c.DOMAIN_KEY and key in c.OPERATIONS
        return {"handler":c.build,"validator":c.validate,"payload_adapter":c.adapt}
    monkeypatch.setattr(dispatch,"resolve_operation_callables",native)
    monkeypatch.setitem(app.config,"WTF_CSRF_ENABLED",False)
    with app.test_client() as client:
        with client.session_transaction() as session:
            session["_user_id"]=uid
            session["_fresh"]=True
        scope={"volume":c.SCOPE[1],"chapter":c.SCOPE[2],"section":c.SCOPE[3]}
        for pos in range(1,8):
            response=client.get("/chapter-self-practice",query_string=dict(scope,item=pos))
            assert response.status_code==200
            q=get_current()
            assert q["chapter_assessment"] and q["problem_type_id"] in c.OPERATIONS
            answer=q["correct_answer"]
            def submit(payload):
                return client.post("/check_answer",json={"question_uid":q["question_uid"],"skill_id":q["skill_id"],"answer":payload}).get_json()
            if pos==2:
                assert len(q["answer_contract"]["parts"])==2
                assert len(q["answer_contract"]["parts"][0]["choices"])==10
                assert not submit({"part_1":answer["part_2"],"part_2":answer["part_1"]})["correct"]
            else:
                assert not submit(dict(answer,part_1="999999"))["correct"]
            assert submit(answer)["correct"]
        assert StudentProblemTypeMastery.query.filter_by(user_id=int(uid)).count()==0


def test_assessment_q7_public_contract_keeps_numeric_then_two_judgments():
    import json
    import subprocess
    from pathlib import Path
    from core.junior_kangxuan_22_candidate import generate, skill_for
    from core.practice_student_payload import student_question_payload
    payload=generate(36,17)
    payload["skill_id"]=skill_for(36)
    assert list(payload["correct_answer"].values())==["12","否","是"]
    student=student_question_payload(payload)
    assert "correct_answer" not in student
    parts=student["answer_contract"]["parts"]
    assert parts[0]["checker_key"]=="rational_checker"
    assert [part.get("input_type") for part in parts[1:]]==["select","select"]
    content=(Path(__file__).resolve().parents[1]/"static/js/mathlive_input.js").read_text(encoding="utf8")
    code="function isYesNoQuestion"+content.split("function isYesNoQuestion",1)[1].split("function isManagedInput",1)[0]
    check='''
const assert=require("node:assert/strict");
let currentQuestion=JSON.parse(process.argv[1]);
let getCurrentQuestionPayload=()=>null;
const getQuestionStemText=()=>currentQuestion.question_text;
'''+code+'''
assert.equal(isYesNoQuestion({dataset:{fieldKey:"part_1"}}),false);
assert.equal(isYesNoQuestion({dataset:{fieldKey:"part_2"}}),false);
currentQuestion={problem_type_id:"factor_theorem_check_linear",skill_id:"vh_數學B1_FactorTheorem"};
getCurrentQuestionPayload=()=>currentQuestion;
assert.equal(isYesNoQuestion({dataset:{fieldKey:"part_1"}}),true);
'''
    subprocess.run(["node","-e",check,json.dumps(student)],check=True)


def test_all_kangxuan_typed_fields_preempt_whole_stem_heuristic():
    import importlib
    import json
    import subprocess
    from pathlib import Path
    from core.practice_student_payload import student_question_payload
    fields=[]
    mixed=set()
    count=0
    for section in ("11","12","13","14","21","22","23","24","31","32","33"):
        domain=importlib.import_module(f"core.junior_kangxuan_{section}_candidate")
        for operation, order in domain.OPERATIONS.items():
            count+=1
            for seed in (3,17,42):
                generated=domain.generate(order,seed)
                generated["skill_id"]=domain.skill_for(order)
                issued=student_question_payload(generated)
                parts=issued.get("answer_contract",{}).get("parts") or []
                field_ids=[p["key"] for p in parts]
                submitted_fields=[p for p in parts if p.get("input_type")!="select"]
                if submitted_fields and len(submitted_fields)!=len(parts):
                    mixed.add(operation)
                if field_ids:
                    fields.append(dict(problem_type_id=operation,skill_id=issued["skill_id"],
                        answer_contract=issued["answer_contract"],field_ids=field_ids))
    assert count==353
    assert mixed == {"junior_kx_11_src18","junior_kx_11_src19","junior_kx_21_src11","junior_kx_21_src12",
        "junior_kx_21_src13","junior_kx_21_src14","junior_kx_21_src15","junior_kx_22_src36",
        "junior_kx_23_src38","junior_kx_24_src30","junior_kx_31_src43","junior_kx_32_src29"}
    content=(Path(__file__).resolve().parents[1]/"static/js/mathlive_input.js").read_text(encoding="utf8")
    code="function isYesNoQuestion"+content.split("function isYesNoQuestion",1)[1].split("function isManagedInput",1)[0]
    check='''
const assert=require("node:assert/strict");
const responses=JSON.parse(require("node:fs").readFileSync(0,"utf8"));
let currentQuestion;
const getCurrentQuestionPayload=()=>currentQuestion;
const getQuestionStemText=()=>"判斷此步驟是否正確";
'''+code+'''
const field = fieldKey => ({dataset:{fieldKey}});
for (const response of responses) {
 currentQuestion=response;
 for (const key of response.field_ids) {
  assert.equal(isYesNoQuestion(field(key)),false,response.problem_type_id+" "+key);
 }
}
currentQuestion={skill_id:"jh_fixture",problem_type_id:"junior_kx_32_src29",
  answer_contract:{parts:[{key:"explicit",input_type:"true_false"},{key:"unspecified"}]}};
assert.equal(isYesNoQuestion(field("explicit")),true);
assert.equal(isYesNoQuestion(field("unspecified")),true);
currentQuestion={skill_id:"gh_Example",problem_type_id:"legacy_mixed",
   answer_contract:{parts:[{key:"part_1",checker:"rational_checker"}]}};
assert.equal(isYesNoQuestion(field("part_1")),true);
currentQuestion={skill_id:"vh_B1",problem_type_id:"factor_theorem_check_linear"};
assert.equal(isYesNoQuestion(field("part_1")),true);
'''
    subprocess.run(["node","-e",check],input=json.dumps(fields),text=True,check=True)

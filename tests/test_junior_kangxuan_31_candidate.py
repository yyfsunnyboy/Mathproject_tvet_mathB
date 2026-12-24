from fractions import Fraction
from types import SimpleNamespace
import re

from core import junior_kangxuan_31_candidate as c
from core.checkers.multi_part_answer_checker import check_multi_part_answer


def test_native_authoring_and_answer_shapes(tmp_path):
    from scripts.prepare_junior_kangxuan_31_v3_candidate import prepare
    assert set(prepare(tmp_path/"pending")["blockers"])=={"human_review_not_approved","approved_revision_mismatch"}
    assert len(c.OPERATIONS)==40
    assert len({c.mastery_for(i) for i in c.OPERATIONS.values()})==39
    for operation,order in c.OPERATIONS.items():
        assert len({repr(c.generate(order,s).get("table_data"))+c.generate(order,s)["question_text"] for s in range(20)})>1
        for seed in range(20):
            p=c.adapt(c.build(seed=seed,domain_operation=operation),domain_operation=operation)
            expected=p["correct_answer"]
            grade=lambda x:check_multi_part_answer(x,expected,answer_contract=p["answer_contract"])["is_correct"]
            assert grade(expected),(order,seed,expected)
            wrong_part="Q" if order in {5,8} else "99999999"
            assert not grade(dict(expected,part_1=wrong_part))
            assert not grade(dict(list(expected.items())[1:]))
            if order==4:
                coefficient=expected["part_1"][:-1]
                assert not grade(dict(expected,part_1=f"{coefficient}×x"))
            if order in {14,40}:
                assert [(v["row"],v["col"]) for v in p["table_data"]["blank_cells"]]==[(0,1),(0,2),(0,3),(1,1),(1,2),(1,3)]
                assert len(expected)==6
            if order==41:
                assert len(expected)==8
                maths=[s.split(r"\)",1)[0] for s in p["question_text"].split(r"\(")[1:]]
                assert maths[-1].endswith("+1")
            if order==5:
                assert len(p["table_data"]["rows"])==7
                assert len(set(expected.values()))==5


def test_actual_chapter_five_positions_and_table_payload(monkeypatch):
    from app import app
    from models import SkillInfo,User,StudentProblemTypeMastery,db
    from core import junior_kangxuan_11_runtime as runtime
    from core.gencode import registered_operation_dispatch as dispatch
    from core.session import get_current
    assert "pytest_isolated" in str(app.config["SQLALCHEMY_DATABASE_URI"])
    with app.app_context():
        user=User(username="kx31-stage-fixture",role="student",password_hash="session-only")
        db.session.add(user)
        for skill in c.SKILLS:
            if not db.session.get(SkillInfo,skill):
                db.session.add(SkillInfo(skill_id=skill,skill_en_name="fixture",skill_ch_name="fixture",description="fixture",gemini_prompt="fixture"))
        db.session.commit()
        uid=str(user.id)
    with app.test_request_context():
        assert not runtime.worksheet_scope(*c.SCOPE[1:])[1]
    monkeypatch.setattr(c,"reviewed_order",lambda row:row.order)
    catalog=c.resolve_catalog([SimpleNamespace(id=31000+i,order=i) for i in range(3,44)])
    monkeypatch.setattr(runtime,"_fresh_catalog_31",lambda:catalog)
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
        for pos in range(1,6):
            response=client.get("/chapter-self-practice",query_string=dict(scope,item=pos))
            assert response.status_code==200
            q=get_current()
            assert q["chapter_assessment"] and q["problem_type_id"] in c.OPERATIONS
            answer=q["correct_answer"]
            def submit(payload):
                return client.post("/check_answer",json={"question_uid":q["question_uid"],"skill_id":q["skill_id"],"answer":payload}).get_json()
            assert not submit(dict(answer,part_1="999999"))["correct"]
            if pos==2:
                assert q["presentation_mode"]=="table_fill"
                assert submit(list(answer.values()))["correct"]
            else:
                assert submit(answer)["correct"]
        assert StudentProblemTypeMastery.query.filter_by(user_id=int(uid)).count()==0

def test_independent_algebra_at_several_substitution_points():
    import ast
    def evaluate(expression,env):
        text=expression.replace(r"\times","*").replace(r"\div","/").replace("[","(").replace("]",")")
        prefix=r"\frac"
        def group(index):
            assert text[index]=="{"
            level,end=1,index+1
            while level:
                level+=(text[end]=="{")-(text[end]=="}")
                end+=1
            return text[index+1:end-1],end
        while prefix in text:
            i=text.index(prefix)
            left,mid=group(i+len(prefix))
            right,end=group(mid)
            text=text[:i]+f"(({left})/({right}))"+text[end:]
        text=re.sub(r"(?<=[0-9)])(?=[xyzab(])","*",text)
        def visit(node):
            if isinstance(node,ast.Constant):return Fraction(str(node.value))
            if isinstance(node,ast.Name):return env[node.id]
            if isinstance(node,ast.UnaryOp) and isinstance(node.op,ast.USub):return -visit(node.operand)
            a,b=visit(node.left),visit(node.right)
            if isinstance(node.op,ast.Add):return a+b
            if isinstance(node.op,ast.Sub):return a-b
            if isinstance(node.op,ast.Mult):return a*b
            if isinstance(node.op,ast.Div):return a/b
            raise ValueError(ast.dump(node))
        return visit(ast.parse(text.strip(),mode="eval").body)
    for order in (4,6,7,*range(17,29),39,41,43):
        for seed in range(20):
            p=c.generate(order,seed)
            maths=[s.split(r"\)",1)[0] for s in p["question_text"].split(r"\(")[1:]]
            expected=p["correct_answer"]
            for k in (-3,0,2):
                env={x:Fraction(k*(i+1)+i) for i,x in enumerate("xyzab")}
                if order==43:
                    a,b,d=(evaluate(x,env) for x in maths)
                    assert a!=b and a!=d
                    assert a==evaluate(expected["part_3"],env)
                else:
                    assert len(maths)==len(expected),(order,seed)
                    assert [evaluate(x,env) for x in maths]==[evaluate(v,env) for v in expected.values()],(order,seed,p)

def test_source_equivalent_forms_and_unchanged_original_not_simplified():
    from core.checkers.expression_equivalence_checker import check_expression_equivalence_answer
    contract={"required_form":"kx31_simplified_linear_fraction"}
    assert check_expression_equivalence_answer(r"\frac{x-6}{15}","x/15-2/5",answer_contract=contract)
    assert check_expression_equivalence_answer(r"\frac{x}{15}-\frac{2}{5}","x/15-2/5",answer_contract=contract)
    assert not check_expression_equivalence_answer(r"\frac{x-3}{6}-\frac{x-1}{10}","x/15-2/5",answer_contract=contract)


def test_fraction_cells_keep_mathlive_latex_backing_control():
    from core.junior_kangxuan_31_candidate import generate
    for order in (14, 40):
        payload = generate(order, 3)
        blanks = payload["table_data"]["blank_cells"]
        assert len(blanks) == 6
        assert all(cell.get("input_type") == "fraction" for cell in blanks)


def test_source_combined_fraction_must_be_reduced():
    from core.checkers.expression_equivalence_checker import check_expression_equivalence_answer
    contract={"required_form":"kx31_simplified_linear_fraction"}
    assert not check_expression_equivalence_answer("(1000x+800)/5","200x+160",answer_contract=contract)
    assert not check_expression_equivalence_answer(r"\frac{2x-12}{30}","x/15-2/5",answer_contract=contract)
    assert check_expression_equivalence_answer(r"\frac{x-6}{15}","x/15-2/5",answer_contract=contract)


def test_final_student_projection_preserves_challenge_rows_but_never_answers():
    from core import junior_kangxuan_23_candidate as fractions
    from core import junior_kangxuan_31_candidate as linear
    from core.practice_student_payload import student_question_payload
    for gen, order in [(fractions,38),(linear,43)]:
        payload=gen.generate(order,17)
        payload["skill_id"]=gen.skill_for(order)
        payload["stem_structure"]["items"][0]["expected_answer"]="secret"
        projected=student_question_payload(payload)
        assert projected["stem_structure"]["layout"]=="lines"
        assert [row["group_label"] for row in projected["stem_structure"]["items"]]==["原式：","甲：","乙：","作答："]
        assert "expected_answer" not in projected["stem_structure"]["items"][0]
        assert not {"answer","correct_answer","reference_solution"}.intersection(projected)
    original=student_question_payload({"junior_reviewed_reference_only":True,"fixed_textbook_practice":"ungraded","graded":False})
    assert original["junior_reviewed_reference_only"] and original["graded"] is False

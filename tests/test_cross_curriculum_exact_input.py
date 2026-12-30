"""Cross-check actual MathLive serialized values with existing grading families."""
import json
import shutil
import subprocess
from fractions import Fraction

from core.checkers.coordinate_pair_checker import check_coordinate_pair_answer
from core.checkers.expression_equivalence_checker import check_expression_equivalence_answer,check_equation_equivalence_answer
from core.checkers.inequality_solution_checker import check_inequality_solution_answer
from core.checkers.linear_equation_equivalent_checker import check_linear_equation_equivalent_answer
from core.checkers.multi_part_answer_checker import check_multi_part_answer
from core.checkers.repeating_decimal_checker import check_decimal_expansion_answer
from core.checkers.simplest_fraction_checker import check_simplest_fraction_answer
from core.checkers.solution_set_checker import check_solution_set_answer
from core.gencode.answer_payload import grade_numeric_contract_answer

def _serialized(samples):
    node=shutil.which("node");assert node
    script="const f=require('./static/js/mathlive_input.js').mathliveLatexToPlain;console.log(JSON.stringify(JSON.parse(process.argv[1]).map(f)))"
    return json.loads(subprocess.check_output([node,"-e",script,json.dumps(samples)],encoding="utf8"))

def test_cross_curriculum_exact_input_families():
    samples=[r"1\frac{1}{4}",r"-1\frac25",r"-\frac{7}{5}",r"1.25",r"1.\overline{23}",r"0.4\overline{09}",
             r"\left\{1\frac23,-1\frac25\right\}",r"\left(1\frac23,-1\frac25\right)",r"x=1\frac23,y=-1\frac25",
             r"a=1\frac23,b=-1\frac25",r"1\frac23,-1\frac25",r"x=1\frac23",r"x\leq1\frac23",
             r"-1\frac25<x<1\frac23",r"\left[-1\frac25,1\frac23\right]",r"1\frac{3}{2}"]
    v=_serialized(samples)
    ac={"answer_type":"rational","checker":"rational_checker","equivalence_type":"rational_equivalent"}
    for i,expected in [(0,"5/4"),(1,"-7/5"),(2,"-7/5"),(3,"5/4"),(4,"122/99"),(5,"9/22")]:
        assert grade_numeric_contract_answer(v[i],expected,ac,checker="rational_checker")["correct"],(samples[i],v[i],expected)
    assert check_decimal_expansion_answer(v[4],"1.(23)")["correct"]
    assert check_decimal_expansion_answer(v[5],"0.4(09)")["correct"]
    assert not check_decimal_expansion_answer("122/99","1.(23)")["correct"]
    assert check_solution_set_answer(v[6],"5/3,-7/5",answer_contract={"solution_members":"exact_rational"})
    for i in (7,8):
        assert check_coordinate_pair_answer(v[i],"(5/3,-7/5)")
        assert not check_coordinate_pair_answer(v[i],"(-7/5,5/3)")
    for i in (9,10):
        assert check_expression_equivalence_answer(v[i],"a=5/3,b=-7/5")
        assert not check_expression_equivalence_answer(v[i],"a=4,b=-12/5")
    assert check_equation_equivalence_answer(v[11],"x=5/3")
    assert check_linear_equation_equivalent_answer(v[11],"x=5/3")
    assert not check_equation_equivalence_answer(v[11],"x=4")
    assert not check_linear_equation_equivalent_answer(v[11],"x=4")
    for i,expected in [(12,"x<=5/3"),(13,"-7/5<x<5/3"),(14,"[-7/5,5/3]")]:
        assert check_inequality_solution_answer(v[i],expected),(v[i],expected)
    assert not grade_numeric_contract_answer(v[15],"5/2",ac,checker="rational_checker")["correct"]
    assert not check_equation_equivalence_answer("x=1 3/2","x=5/2")
    assert not check_expression_equivalence_answer("1 2,-1","a=12,b=-1")
    assert not check_expression_equivalence_answer("a=1 3/2,b=-1","a=5/2,b=-1")

def test_reduced_mixed_workbook_only_and_required_forms():
    from core.domain.promoted.junior_kangxuan_23_fraction_arithmetic.workbook_adapter import generate
    ops=("junior_kx_wb_1up_23_b03a","junior_kx_wb_1up_23_b03b","junior_kx_wb_1up_23_b05a","junior_kx_wb_1up_23_b05b")
    cases=[]
    for op in ops:
        for seed in range(30):
            q=generate(op,seed)
            key,answer=next(iter(q["correct_answer"].items()))
            f=Fraction(answer)
            if abs(f)>1 and f.denominator>1:
                w,n=divmod(abs(f.numerator),f.denominator)
                sign="-" if f<0 else ""
                latex=sign+str(w)+r"\frac{"+str(n)+"}{"+str(f.denominator)+"}"
                cases.append((q,key,answer,latex,sign,w,n,f.denominator))
    assert len(cases)>=30
    plain=_serialized([x[3] for x in cases])
    for i,(q,key,answer,latex,sign,w,n,d) in enumerate(cases):
        def grade(v,payload=q):
            return check_multi_part_answer({key:v},q["correct_answer"],answer_contract=q["answer_contract"],payload=payload)["overall_correct"]
        assert grade(plain[i]) and grade(latex) and grade(answer),(q["problem_type_id"],answer,plain[i])
        assert not grade(f"{sign}{w} {n*2}/{d*2}") # reducible is still not simplest
        assert not grade(f"{sign}{w} {n+d}/{d}") # malformed improper fractional part
        assert not grade(plain[i],{"skill_id":"gh_Test","problem_type_id":"decimal_to_fraction"})
        assert not check_simplest_fraction_answer(plain[i],answer)["correct"]

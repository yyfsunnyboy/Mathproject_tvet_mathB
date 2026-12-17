import re
from fractions import Fraction
from collections import Counter


def test_stage_partition_includes_each_source_without_counting_fixed():
    from core.general_high_math2_u9_staged import unit
    u=unit()
    assert len(u["worksheet"])==12
    assert [r["example"] for r in u["worksheet"] if r.get("reference_only")]==[12960]
    totals=Counter()
    route_ids=set()
    for sk,e in u["skills"].items():
        for stage in ("basic","advanced"):
            totals[stage]+=len(e[stage])
            route_ids.update(i for g in e[stage].values() for i in g["examples"])
    totals["assessment"]=sum(not s.get("reference_only") for s in u["worksheet"])
    route_ids.update(r["example"] for r in u["worksheet"] if not r.get("reference_only"))
    fixed={r["example"] for r in u["originals"]}
    assert totals==dict(basic=5,advanced=5,assessment=11)
    assert len(route_ids)==21 and len(fixed)==5 and not (route_ids&fixed)


def test_u9_plot_scaffolds_and_exact_pearson_values(monkeypatch):
    from skills import gh_CorrelationCoefficient as corr
    monkeypatch.setenv("MATHPROJECT_MATH2_ISOLATED_PREVIEW","1")
    monkeypatch.setenv("MATHPROJECT_MATH2_MIDDLE_STAGED","1")
    for rid in range(12950,12954):
        answers=[]
        for seed in range(20):
            q=corr.generate(component_id=f"src_{rid}",seed=seed)
            stem=q["question_text"]
            rows=re.findall(r"\\hline\s+[xy]\s*&([^\\]+)",stem)
            x,y=[[Fraction(t.strip()) for t in row.split("&")] for row in rows]
            n=len(x); xx=n*sum(v*v for v in x)-sum(x)**2; yy=n*sum(v*v for v in y)-sum(y)**2
            xy=n*sum(a*b for a,b in zip(x,y))-sum(x)*sum(y)
            actual=Fraction(q["correct_answer"])
            assert actual==0 if xy==0 else ((actual>0)==(xy>0) and actual**2*xx*yy==xy**2)
            assert "不自動評分" in stem
            assert q["diagram_spec"]==dict(version=1,type="gh_scatter_blank_grid",x_max=int(max(x))+1,y_max=int(max(y))+1)
            answers.append(actual)
        if rid in (12951,12953):
            assert set(answers)==({1} if rid==12951 else {-1})
        else:
            assert len(set(answers))>5
    monkeypatch.delenv("MATHPROJECT_MATH2_MIDDLE_STAGED")
    assert "diagram_spec" not in corr.generate(component_id="src_12951",seed=1)

def test_independent_u9_bridge_math_seed_sweep():
    from decimal import Decimal, ROUND_HALF_UP, localcontext
    from core.gencode.answer_grading import grade_answer_for_current_question
    from core.general_high_math2_u9_bridges import CASES, SKILL, generate

    def sums(a,b):
        n=len(a)
        return n*sum(i*i for i in a)-sum(a)**2, n*sum(j*j for j in b)-sum(b)**2, n*sum(i*j for i,j in zip(a,b))-sum(a)*sum(b)
    def pearson(a,b):
        u,v,w=sums(a,b)
        with localcontext() as ctx:
            ctx.prec=42
            return Decimal(w)/Decimal(u*v).sqrt()
    for component,(source,_operation) in CASES.items():
        answers=set()
        for seed in range(100):
            q=generate(component,seed)
            ans=q["correct_answer"]
            given=q["math_core"]["givens"]
            x,y=given["x"],given["y"]
            if source==12967:
                full,remaining=pearson(x,y),pearson(x[:-1],y[:-1])
                assert Decimal(ans["part_1"])==full.quantize(Decimal(".01"),rounding=ROUND_HALF_UP)
                assert Decimal(ans["part_2"])==remaining.quantize(Decimal(".01"),rounding=ROUND_HALF_UP)
                assert ans["part_3"]==("A" if remaining>full else "B")
            else:
                z=[given["a"]*i+given["b"] for i in x]
                old,old_y,old_product=sums(x,y); new,new_y,new_product=sums(z,y)
                assert old_product and new_y==old_y
                assert int(ans["part_1"])==Fraction(new,old)
                assert int(ans["part_2"])==Fraction(new_product,old_product)
                from math import isqrt
                assert Fraction(ans["part_3"])==Fraction(new_product,isqrt(new*new_y))
            assert grade_answer_for_current_question(ans,q,SKILL)["correct"] is True
            assert grade_answer_for_current_question(dict(ans,part_1="9999999"),q,SKILL)["correct"] is False
            answers.add(tuple(ans.values()))
        assert len(answers)>5

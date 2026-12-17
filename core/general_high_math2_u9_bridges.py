"""Guided prerequisites derived from U9 worked lessons, never workbook reuse."""
from decimal import Decimal, ROUND_HALF_UP, localcontext
from fractions import Fraction
from random import Random

SKILL="gh_CorrelationCoefficient"
CASES={
    "src_12967_remove_marked_case":(12967,"correlation_change_add_point"),
    "src_12950_convert_covariance_scale":(12950,"correlation_from_table"),
}


def _centered_stats(x,y):
    mx,my=Fraction(sum(x),len(x)),Fraction(sum(y),len(y))
    return (sum((v-mx)**2 for v in x),sum((v-my)**2 for v in y),
            sum((a-mx)*(b-my) for a,b in zip(x,y)))


def _r_decimal(x,y):
    a,b,c=_centered_stats(x,y)
    with localcontext() as ctx:
        ctx.prec=46
        def decimal(r):
            return Decimal(r.numerator)/Decimal(r.denominator)
        return decimal(c)/decimal(a*b).sqrt()


def _answer_parts(rows):
    parts=[]
    for i,(label,value,is_choice) in enumerate(rows,1):
        item=dict(key=f"part_{i}",label=label,expected_answer=str(value),answer_order=i-1,
                  answer_type="choice_label" if is_choice else "rational",
                  checker_key="choice_label_checker" if is_choice else "rational_checker",
                  equivalence_type="choice_label" if is_choice else "rational_equivalent")
        if is_choice:
            item.update(input_type="select",choices=[dict(label="A",text="變大"),dict(label="B",text="變小")])
        parts.append(item)
    return parts


def generate(component,seed=None):
    """Build only approved lesson-projected guided shapes; direct call is also used by tests."""
    anchor,op=CASES[component]
    r=Random(seed)
    if anchor==12967:
        # An explicitly marked added observation can be undone, reversing the lesson trajectory.
        # Never ask which arbitrary candidate to remove, which remains the workbook assessment.
        x0=[2,4,6,8]; y0=r.choice(([2,6,4,8],[4,2,6,8],[8,4,6,2],[6,8,4,2]))
        extra=r.choice(((11,2),(11,12),(0,1),(0,11)))
        dx,dy=r.randrange(4),r.randrange(4)
        x=[v+dx for v in [*x0,extra[0]]];y=[v+dy for v in [*y0,extra[1]]]
        full,without=_r_decimal(x,y),_r_decimal(x[:-1],y[:-1])
        before=full.quantize(Decimal(".01"),rounding=ROUND_HALF_UP);after=without.quantize(Decimal(".01"),rounding=ROUND_HALF_UP)
        if before==after:
            raise ValueError("u9 bridge comparison ambiguous after rounding")
        q=("有四筆原始觀測 A、B、C、D；E 是後來才新增的一筆。資料如下。\n"
           f"代號：A、B、C、D、E\nx：{'、'.join(map(str,x))}\ny：{'、'.join(map(str,y))}\n"
           "(1) 計算五筆資料的相關係數。\n(2) 刪去新增的 E，只用原來四筆重新計算。兩個數值均四捨五入至小數第二位。\n"
           "(3) 刪除 E 後，相關係數和原五筆相比變大還是變小？比較的是 r，不是 |r|。")
        rows=[("五筆的 r",before,False),("刪除 E 後的 r",after,False),("刪除 E 後的變化","A" if without>full else "B",True)]
        hints=["先用五筆求一次 x、y 平均，再用 A～D 重新求平均，不能沿用五筆的平均。","分別計算 Sxy/√(Sxx·Syy)。最後比較有正負號的 r，不是比較絕對值。"]
        evidence=dict(x=x,y=y)
    else:
        # Same table-to-r learning source, but introduce a guided change of units.
        # Sxx and Sxy are separate fields; don't copy the assessment scoring story.
        x=[2,4,6,8];y=r.choice(([2,6,4,8],[4,2,6,8],[2,4,8,6],[8,4,6,2]))
        a,b=r.randint(2,5),r.choice((-4,-2,1,3))
        xx,yy,xy=_centered_stats(x,y)
        assert xx==yy and xy!=0
        q=(f"四組校準資料的 x 為 {'、'.join(map(str,x))}，y 為 {'、'.join(map(str,y))}。把 x 換成 x′={a}x{b:+d}，y 不變。\n"
           "以各欄減去自己的平均後，令 Sxx 是 x 離均差平方和，Sxy 是兩欄離均差乘積和。\n"
           "(1) 新的 Sx′x′ 是原來 Sxx 的幾倍？ (2) 新的 Sx′y 是原來 Sxy 的幾倍？\n"
           "(3) 求 x′ 與 y 的相關係數（精確值）。")
        rows=[("平方和倍數",a*a,False),("乘積和倍數",a,False),("新的 r",xy/xx,False)]
        hints=["用 x′ 減去 x′ 的平均，固定偏移量會相消。","x 的離均差乘 a，因此 Sxx 乘 a²、Sxy 乘 a，而正數 a 在相關係數分子分母相消。"]
        evidence=dict(x=x,y=y,a=a,b=b)
    parts=_answer_parts(rows)
    answer={part["key"]:part["expected_answer"] for part in parts}
    return dict(question_text=q,question=q,answer=answer,correct_answer=answer,answer_type="multi_part",
                checker="multi_part_answer_checker",presentation_mode="multiple_inputs",
                answer_contract=dict(answer_type="multi_part",checker_key="multi_part_answer_checker",
                                     presentation_mode="multiple_inputs",answer_equivalence="multi_part_answer",parts=parts),
                explanation_steps=hints,math_core=dict(givens=evidence),textbook_example_id=anchor,
                component_id=component,problem_type_id=op,skill_id=SKILL,seed=seed)

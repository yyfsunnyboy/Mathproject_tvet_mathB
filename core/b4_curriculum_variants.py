"""Seeded practice variants of reviewed B4 originals; keep their mastery IDs."""
from __future__ import annotations

from fractions import Fraction as F
from math import ceil, comb, factorial
from random import Random

from core.b4_reviewed_textbook_written import _FIELD_TYPES


def field(label, value, kind="rational"):
    return label, str(value), kind


def fields(*values):
    return [field(f"（{i}）", v) for i, v in enumerate(values, 1)]


def set_text(values):
    return "{" + ",".join(map(str, sorted(values))) + "}"


def tex(value):
    q = F(value)
    return str(q.numerator) if q.denominator == 1 else rf"\frac{{{q.numerator}}}{{{q.denominator}}}"


def answer_parts(items):
    parts = []
    for i, (label, value, kind) in enumerate(items, 1):
        checker, equiv = _FIELD_TYPES[kind]
        parts.append({
            "key": f"part_{i}", "label": label, "expected_answer": value,
            "checker": checker, "checker_key": checker, "equivalence_type": equiv,
            "answer_type": "expression" if kind == "expanded" else kind,
            **({"required_form": "expanded_polynomial"} if kind == "expanded" else {}),
            **({"solution_members": "exact_rational", "reject_duplicate_members": True} if kind == "set" else {}),
        })
    if len(parts) == 1 and parts[0]["answer_type"] != "text":
        return items[0][1], {k: v for k, v in parts[0].items() if k not in {"key", "label", "expected_answer"}}
    return {p["key"]: p["expected_answer"] for p in parts}, {
        "answer_type": "multi_part", "checker": "multi_part_answer_checker",
        "checker_key": "multi_part_answer_checker", "equivalence_type": "multi_part_answer", "parts": parts,
    }


def assignment(kind, r):
    n, m = r.randint(4, 7), r.randint(3, 5)
    stem = f"有 {n} 件不同的獎品，全部分給 {m} 人（包含甲），每人可得多件。"
    if kind == "repeated_assignment_at_least_one":
        stem += "(1) 任意分有幾種？　(2) 甲至少得 1 件有幾種？"
        a = fields(m**n, m**n-(m-1)**n)
    elif kind == "repeated_assignment_exactly_one":
        stem += "甲恰得 1 件的分法有幾種？"
        a = fields(n*(m-1)**(n-1))
    elif kind == "repeated_assignment_capacity":
        stem = f"有 {m} 艘可區分的小船，每艘最多載 {n-1} 人。有 {n} 名可區分的遊客都要搭船，不計船內座位次序，共有幾種搭法？"
        a = fields(m**n-m)
    else:
        stem = f"福利社有 {m} 種飲料，{n} 位同學每人買 1 瓶，可以選同一種。共有幾種購買結果？"
        a = fields(m**n)
    return stem, a, (n,m), {}


def permutations(kind, r):
    if kind == "permutation_solve_n_written":
        n = r.randint(5,13)
        return rf"設 \(P_4^n={(n-2)*(n-3)}\times P_2^n\)，試求自然數 \(n\)（\(n\ge4\)）。", fields(n), (n,), {}
    n = r.randint(3,6)
    ds = (0,*sorted(r.sample(range(1,10),n-1)))
    return f"將 {'、'.join(map(str,ds))} 排成 {n} 位數，數字不得重複，共有幾個？", fields((n-1)*factorial(n-1)), (ds,), {}


def counting(kind, r):
    if kind == "divisor_count_restricted_multiple_written":
        a,b,c = r.randint(1,4),r.randint(1,3),r.randint(1,3)
        m,n = r.randint(1,b),r.randint(1,c)
        s = rf"在 \(2^{a}\times3^{b}\times5^{c}\) 的正因數中，有幾個是 \({3**m*5**n}\) 的倍數？"
        return s, fields((a+1)*(b-m+1)*(c-n+1)), (a,b,c,m,n), {}
    if kind == "combination_both_groups_at_least_one":
        a,b,k = r.randint(3,7),r.randint(3,7),r.randint(3,5)
        return f"由 {a} 位男生、{b} 位女生中選 {k} 人，至少各有 1 人，問有幾種選法？", fields(comb(a+b,k)-comb(a,k)-comb(b,k)), (a,b,k), {}
    pairs,count = r.randint(5,9),r.randint(3,5)
    return f"從 {pairs} 對夫妻中選出 {count} 人，所選的人中不能有夫妻檔，共有幾種選法？", fields(comb(pairs,count)*2**count), (pairs,count), {}


def binomial(kind, r):
    if kind == "binomial_parity_coefficient_sum_written":
        n,p = r.randint(5,15),r.randint(0,1)
        word = "奇數" if p else "偶數"
        stem = rf"考慮 \((1+x)^{{{n}}}\) 的展開式。(1) 所有項的係數總和是多少？　(2) \(x\) 的次方為{word}的項，其係數總和是多少？"
        return stem, fields(2**n,2**(n-1)), (n,p), {}
    n,a,b = r.randint(3,5),r.randint(1,4),r.choice([-4,-3,-2,-1,1,2,3,4])
    k = r.randint(1,n-1)
    terms = []
    for j in range(n+1):
        c = comb(n,j)*a**(n-j)*b**j
        term = [str(abs(c))] if abs(c) != 1 else []
        for ch, degree in [('x',n-j),('y',j)]:
            if degree:
                term.append(ch if degree == 1 else f"{ch}^{degree}")
        sign = ("-" if c<0 else "+") if terms else ""
        terms.append(sign+"*".join(term))
    stem = rf"利用二項式定理，(1) 展開 \(({a}x{b:+d}y)^{{{n}}}\)；(2) 求展開式中 \(x^{{{n-k}}}y^{{{k}}}\) 項的係數。"
    return stem, [field("展開式","".join(terms),"expanded"),field("係數",comb(n,k)*a**(n-k)*b**k)], (n,a,b,k), {}


def sets(kind, r):
    if kind == "event_set_listing_written":
        n = r.choice([6,8,10,12])
        cut = r.randint(2,n-1)
        u = set(range(1,n+1))
        c = {v for v in u if v>cut}
        stem = (f"均勻轉盤分成 {n} 格，分別標 1 到 {n}；轉一次，記錄停到的數字。"
                f"寫出：(1) 樣本空間；(2) 偶數事件；(3) 奇數事件；(4) 大於 {cut} 的事件；"
                f"(5) 第 (4) 小題事件的餘事件；(6) 大於 {n+1} 的事件。空集合可寫成 {{}}。")
        values = (u,{x for x in u if x%2==0},{x for x in u if x%2},c,u-c,set())
        givens = (n,cut)
    elif kind == "sets_list_operation_results_written":
        d = r.randint(0,10)
        u = set(range(d,d+r.randint(8,10)))
        a,b = map(set,(r.sample(sorted(u),r.randint(3,5)),r.sample(sorted(u),r.randint(3,5))))
        stem = (f"宇集 U＝{set_text(u)}，A＝{set_text(a)}，B＝{set_text(b)}。"
                "(1) A∩B；(2) (A∩B) 的補集；(3) A 的補集與 B 的補集的聯集；(4) B−A。空集合可寫成 {}。")
        values = (a&b,u-(a&b),(u-a)|(u-b),b-a)
        givens = (sorted(u),sorted(a),sorted(b))
    else:
        a,b,m,n = [r.randint(2,5) for _ in range(4)]
        s,t = r.sample(range(4,13),2)
        c,d = t-m*a,s-n*b
        stem = f"設 S＝{{1,{s},{m}a{c:+d}}}，T＝{{2,{t},{n}b{d:+d}}}。若 S∩T＝{set_text({s,t})}，求 (1) a；(2) b。"
        return stem, [field("a",a),field("b",b)], (s,t,m,n,c,d), {}
    return stem, [field(f"（{i}）",set_text(v),"set") for i,v in enumerate(values,1)], givens, {}



def probability(kind, r):
    if kind == "independent_union_intersection_exclusive_written":
        p,q = F(r.randint(1,7),8),F(r.randint(1,9),10)
        name = r.choice(["甲","乙"])
        s=rf"甲、乙各投球一次，命中率依序為 \({tex(p)}\)、\({tex(q)}\)，兩人是否命中互不影響。求 (1) 兩人都命中；(2) 只有{name}命中；(3) 至少一人命中的機率。"
        return s,fields(p*q,(p*(1-q) if name=="甲" else q*(1-p)),p+q-p*q),(p,q,name),{}
    if kind == "probability_inverse_union_written":
        counts=[r.randint(1,7) for _ in range(4)]
        only_a,only_b,both,neither=counts
        N=sum(counts)
        s=rf"設 A、B 為兩事件。已知 \(P(A')={tex(F(only_b+neither,N))}\)、\(P(A\cap B)={tex(F(both,N))}\)、\(P(A\cup B)={tex(F(N-neither,N))}\)。求 (1) \(P(A)\)；(2) \(P(B)\)；(3) \(P(A'\cap B')\)。"
        return s,fields(F(only_a+both,N),F(only_b+both,N),F(neither,N)),tuple(counts),{}
    a,b,c=r.randint(2,5),r.randint(2,5),r.randint(2,5)
    x,y,z=r.choice([(2,2,1),(1,2,2),(2,1,2)])
    s=(f"袋中有紅球 {a} 顆、白球 {b} 顆、黑球 {c} 顆，每顆球被抽到的機會相同，抽出後不放回。"
       f"求：(1) 一次取 2 顆，兩球同色的機率；(2) 一次取 {x+y+z} 顆，恰有 {x} 紅、{y} 白、{z} 黑的機率。（兩小題各從原袋開始。）")
    return s,fields(F(sum(comb(v,2) for v in (a,b,c)),comb(a+b+c,2)),F(comb(a,x)*comb(b,y)*comb(c,z),comb(a+b+c,x+y+z))),(a,b,c,x,y,z),{}


def expectation(kind,r):
    if kind == "expectation_coins_without_replacement_written":
        a,b,k=r.randint(2,5),r.randint(2,5),r.randint(2,4)
        s=f"袋中有面值 10 元的硬幣 {a} 枚、5 元的硬幣 {b} 枚。每枚被抽到的機會均等，任取 {k} 枚（不放回），求總金額的期望值。"
        return s,fields(F(k*(10*a+5*b),a+b)),(a,b,k),{}
    if kind == "expectation_insurance_net_written":
        payout,fee,percent=r.randint(3,12)*10000,r.randint(7,15)*500,r.randint(1,12)
        s=f"某保險公司出售一年期保單，每張保費 {fee} 元。若發生約定事故，需理賠 {payout} 元；每張保單發生該事故的機率為 {percent}%。忽略其他成本，求保險公司每張保單的獲利期望值。"
        return s,fields(fee-F(percent,100)*payout),(payout,fee,percent),{}
    cost,spread,permille=r.randint(3,8),r.randint(1,4),r.randint(3,15)
    s=(f"農場每顆雞蛋成本 {cost} 元，超市售價 {cost+spread} 元。成功售出時農場可收回成本，價差由農場與超市平分。"
       f"若未售出，超市不付農場任何款項，成本仍由農場負擔。已知每顆未售出機率為 {permille}/1000，求農場每顆的獲利期望值。")
    return s,fields((1-F(permille,1000))*F(spread,2)-F(permille,1000)*cost),(cost,spread,permille),{}


def statistics(kind,r):
    if kind == "sampling_stratified_allocation_written":
        a,b,c=r.sample(range(2,10),3)
        stock,step=r.randint(5,10)*100,r.randint(5,15)
        s=(f"某母群體分為三層，人數依序為 {a*stock}、{b*stock}、{c*stock}。"
           f"按各層人數比例抽樣，共抽 {(a+b+c)*step} 人。求第一層 x、第二層 y、第三層 z 各抽幾人。")
        return s,[field("x",a*step),field("y",b*step),field("z",c*step)],(a,b,c,stock,step),{}
    if kind == "sampling_simple_random_probability_written":
        n,k=r.randint(25,45),r.randint(3,8)
        s=f"老師將全班 {n} 名學生的座號分別寫在外觀相同的籤上，充分混合後不放回抽 {k} 人。(1) 這是哪一種抽樣？　(2) 每位學生被抽中的機率為多少？"
        return s,[field("抽樣方法","簡單隨機抽樣","text"),field("抽中機率",F(k,n))],(n,k),{}
    if kind == "mean_from_frequency_table_written":
        low,step=r.randint(4,11),r.choice([2,4,6])
        counts=[r.randint(2,9) for _ in range(4)]
        bounds=[low+i*step for i in range(5)]
        data={"type":"table","interaction_mode":"readonly","headers":["練習時間（小時）","人數"],
              "rows":[[f"{a} ≤ t < {b}",str(n)] for a,b,n in zip(bounds,bounds[1:],counts)]}
        s="下表是游泳隊員每週練習時間 t 的分組次數分配表。以各組的組中點代表該組資料，求平均練習時間（小時）。"
        answer=F(sum((a+b)*n for a,b,n in zip(bounds,bounds[1:],counts)),2*sum(counts))
        return s, fields(answer), (low,step,counts), {"table_data":data}
    if kind == "weighted_mean_reverse_target_written":
        a,b,c = [r.randint(56,78) for _ in range(3)]
        current = 3*a+3*b+2*c
        want = r.randint(ceil(F(current+80,10)), (current+180)//10)
        low = ceil(F(10*want-current,2))
        s=(f"學期成績依四次段考分數的 30%、30%、20%、20% 加權，不先四捨五入。前三次得 {a}、{b}、{c} 分，"
           f"若第四次只能得整數分，至少要幾分，學期成績才會達到 {want} 分（含）？")
        return s,fields(low),(a,b,c,want),{}
    center=r.randint(30,75)
    ds=r.sample(range(1,10),3)
    values=[center+x for d in ds for x in (-d,d)]
    r.shuffle(values)
    variance=F(2*sum(d*d for d in ds),len(values)-1)
    s=f"樣本資料：{'、'.join(map(str,values))}。求 (1) 樣本變異數（除以樣本數減一）；(2) 樣本標準差（可用根式表示）。"
    return s,[field("樣本變異數",variance),field("樣本標準差",f"sqrt({variance})","expression")],(values,),{}



def grid(kind,r):
    """Only draw validated axis-aligned street grids; leave the textbook map untouched."""
    from base64 import b64encode

    width,height=r.randint(3,7),r.randint(3,6)
    x,y=r.randint(1,width-1),r.randint(1,height-1)
    choice=r.randrange(3)
    total=comb(width+height,width)
    to_c=comb(x+y,x)
    through=to_c*comb(width+height-x-y,width-x)
    parts=(
        ("(1) 從 A 到 B；(2) 從 A 到 B 且經過 C；(3) 從 A 到 B 且不經過 C。", (total,through,total-through)),
        ("(1) 從 A 到 C；(2) 從 A 到 B 且經過 C。", (to_c,through)),
        ("(1) 從 A 到 B；(2) 從 A 到 B 且經過 C。", (total,through)),
    )
    prompt, values=parts[choice]
    step,pad=34,30
    end_x,end_y=pad+width*step,pad+height*step
    objects=[]
    for j in range(width+1):
        dx=pad+j*step
        objects.append(f'<line x1="{dx}" y1="{pad}" x2="{dx}" y2="{end_y}"/>')
    for j in range(height+1):
        dy=pad+j*step
        objects.append(f'<line x1="{pad}" y1="{dy}" x2="{end_x}" y2="{dy}"/>')
    marks=[]
    for name,dx,dy in [("A",pad,end_y),("B",end_x,pad),("C",pad+x*step,end_y-y*step)]:
        marks.append(f'<circle cx="{dx}" cy="{dy}" r="4"/><text x="{dx+6}" y="{dy-8}">{name}</text>')
    svg=(f'<svg xmlns="http://www.w3.org/2000/svg" width="{end_x+pad}" height="{end_y+pad}" '
         f'viewBox="0 0 {end_x+pad} {end_y+pad}"><rect width="100%" height="100%" fill="white"/>'
         '<g stroke="#536678" stroke-width="1.5">' + "".join(objects) + '</g>'
         '<g fill="#124887" font-size="15" font-family="sans-serif">' + "".join(marks) + '</g></svg>')
    src="data:image/svg+xml;base64,"+b64encode(svg.encode("ascii")).decode("ascii")
    stem=(f"如圖，棋盤式街道的交叉口 A、B、C。從 A 向東 {width} 格、向北 {height} 格可到 B；"
          f"從 A 向東 {x} 格、向北 {y} 格可到 C。每格等長，只能沿街道走最短路徑。求下列走法各有幾種？"+prompt)
    return stem,fields(*values),(width,height,x,y,choice),{"image_base64":src}


def grouped_frequency_table(kind, r):
    """Whole-sheet variant of the three B4 3-2 grouping examples."""
    pattern=r.randrange(3)
    start,step,groups,count,unit,title=(
        (30,10,7,40,"分","英文成績"),(50,10,5,45,"分","數學成績"),
        (25,5,4,20,"歲","員工年齡"),
    )[pattern]
    end=start+groups*step
    inclusive=pattern==2
    # Include interior boundaries deliberately to exercise the grouping rule.
    boundaries=[start+i*step for i in range(groups+int(inclusive))]
    data=sorted(boundaries+[r.randint(start,end if inclusive else end-1) for _ in range(count-len(boundaries))])
    labels=[]
    values=[]
    for i in range(groups):
        lo,hi=start+i*step,start+(i+1)*step
        closed=inclusive and i==groups-1
        if unit=="分":
            labels.append(f"{lo}～{hi-1}")
        else:
            labels.append(f"{lo} ≤ x {'≤' if closed else '<'} {hi}")
        values.append(sum(lo<=v<(hi+int(closed)) for v in data))
    assert sum(values)==count
    rule=("每組含下限、不含上限，只有最後一組包含上限。" if inclusive else "分數為整數，各組照表中的起訖分數計數。")
    stem=f"{count} 筆{title}資料（{unit}）：\n"+'、'.join(map(str,data))+f"。\n{rule}請填各組人數及總計。"
    labels.append("總計")
    values.append(count)
    items=[field(label,value) for label,value in zip(labels,values,strict=True)]
    table={"type":"table_fill","headers":[f"{title}（{unit}）","次數（人）"],
           "rows":[[label,""] for label in labels],
           "blank_cells":[{"row":i,"col":1,"field_key":f"part_{i+1}","label":label,
                           "expected_answer":value,"input_type":"number"} for i,(label,value) in enumerate(zip(labels,values,strict=True))]}
    return stem,items,(data,start,step,groups,inclusive),{"table_data":table}


def prize_fairness(kind,r):
    total=r.choice((100,200))
    a,b=r.randint(3,9),r.randint(10,18)
    top,second=r.randint(6,12)*100,r.randint(2,5)*100
    gain=F(top*a+second*b,total)
    # Because prize amounts are multiples of 100 and total either 100 or 200,
    # an integer-valued gain can be equal to the stake. Half-unit cases vary
    # between losing and winning without an artificial noninteger ticket price.
    price=max(1,int(gain)+r.randint(-12,12))
    decision="有利" if gain>price else "不利" if gain<price else "公平"
    s=(f"校慶遊戲有 {total} 張等機率的抽獎券，其中 {a} 張各得 {top} 元、"
       f"{b} 張各得 {second} 元，其餘不獲獎。每抽一次需付 {price} 元。"
       "(1) 抽一次的獎金期望值為幾元？（不扣費用。）"
       " (2) 扣費用後，以期望值判斷這個遊戲「有利」、「不利」還是「公平」？")
    return s,[field("獎金期望值",gain),field("是否有利",decision,"text")],(total,a,b,top,second,price),{}


_GENERATORS = {
    "frequency_group_counts_written":grouped_frequency_table,
    "expectation_prize_cost_decision_written":prize_fairness,
    "non_distinct_grid_waypoint_written":grid,
    **dict.fromkeys(("repeated_assignment_at_least_one","repeated_assignment_capacity",
                    "repeated_assignment_unrestricted_written","repeated_assignment_exactly_one"),assignment),
    **dict.fromkeys(("permutation_solve_n_written","permutation_leading_zero_written"),permutations),
    **dict.fromkeys(("divisor_count_restricted_multiple_written","combination_both_groups_at_least_one",
                     "combination_no_couple"),counting),
    **dict.fromkeys(("binomial_parity_coefficient_sum_written","binomial_two_variable_full_expansion_written"),binomial),
    **dict.fromkeys(("event_set_listing_written","sets_list_operation_results_written","sets_inverse_intersection_parameters_written"),sets),
    **dict.fromkeys(("independent_union_intersection_exclusive_written","probability_inverse_union_written",
                     "classical_unordered_multidraw_written"),probability),
    **dict.fromkeys(("expectation_coins_without_replacement_written","expectation_insurance_net_written",
                     "expectation_supplier_net_written"),expectation),
    **dict.fromkeys(("sampling_stratified_allocation_written","sampling_simple_random_probability_written",
                     "mean_from_frequency_table_written","weighted_mean_reverse_target_written",
                     "sample_variance_and_sd_written"),statistics),
}


def is_variant(skill, kind):
    if kind not in _GENERATORS:
        return False
    from core.b4_practice_policy import _original_specs
    by_stage = _original_specs().get(skill,{})
    return kind in by_stage.get("basic",{}) or kind in by_stage.get("advanced",{})


def generate(skill,kind,seed=None):
    if is_assessment_variant(skill,kind,include_existing=True):
        return generate_assessment(skill,kind,Random(seed))
    if not is_variant(skill,kind):
        raise ValueError("B4 variant is not reviewed for this Skill/type.")
    stem, items, params, extras = _GENERATORS[kind](kind,Random(seed))
    answer, contract = answer_parts(items)
    return {
        "skill_id":skill, "problem_type_id":kind,
        "generator_key":f"b4.curriculum.{kind}", "question_text":stem,
        "correct_answer":answer, "answer":answer, "choices":[],
        "answer_type":contract["answer_type"], "answer_contract":contract,
        "presentation_mode":("table_fill" if extras.get("table_data", {}).get("type") == "table_fill" else
                             "multi_part" if isinstance(answer,dict) else "short_answer"),
        "checker_key":contract["checker_key"], "parameters":params, **extras,
    }



# Seeded assessment types used by both the regular Skill cards and chapter practice.
_ASSESSMENT = frozenset({
    "sampling_systematic_kth_id_choice", "repeated_unrestricted_assignment_choice",
    "permutation_solve_n_choice","permutation_leading_zero_choice",
    "expectation_prize_event_choice","expectation_reverse_fair_score_choice",
    "one_to_one_pairing_choice","event_filtering_choice","conditional_probability_restricted_space_choice",
    "probability_inverse_union_choice","mean_reverse_missing_value_choice","mean_correct_bad_datum_choice",
    "binomial_coefficient_sum_inverse_choice","classical_unordered_complement_choice",
    "mult_principle_singles_doubles_choice","repeated_forbidden_pattern_choice",
    "expectation_discount_distribution_choice","sampling_systematic_cyclic_probability_choice",
    "statistical_bar_pie_difference_choice",
})


_EXISTING_ASSESSMENT = {
    "vh_數學B4_AdditionPrinciple": "add_principle_single_pick_assessment_choice",
    "vh_數學B4_PermutationOfNonDistinctObjects": "non_distinct_digit_arrangement_assessment_choice",
}


def is_assessment_variant(skill,kind,*,include_existing=False):
    if include_existing and _EXISTING_ASSESSMENT.get(skill) == kind and kind:
        return True
    if kind not in _ASSESSMENT:
        return False
    from core.b4_practice_policy import _original_specs
    return kind in _original_specs().get(skill,{}).get("assessment",{})


def _assessment_stem(kind,r):
    if kind=="mult_principle_singles_doubles_choice":
        n=r.randint(6,12)
        return f"桌球隊有 {n} 位球員。同一時段派 1 人打單打、另外 2 人打雙打（雙打兩人不分順序）。共有幾種出賽名單？", n*comb(n-1,2), (n,)
    if kind=="repeated_forbidden_pattern_choice":
        n=r.randint(4,7)
        pattern="".join(r.sample("ABCD",3))
        # Distinct symbols mean occurrences cannot overlap at distance 1 or 2.
        available=n-2
        bad=available*4**(n-3)-sum(available-i for i in range(3,available))*4**max(n-6,0)
        return f"連續 {n} 道選擇題，每題可填 A、B、C、D。若任意連續三格都不能恰好依序寫成 {pattern}，共有幾種填法？", 4**n-bad, (n,pattern)
    if kind=="expectation_discount_distribution_choice":
        counts=tuple(r.randint(2,9) for _ in range(4))
        folds=(5,6,8,9)
        detail="、".join(f"{f} 折有 {n} 張" for f,n in zip(folds,counts))
        stem=f"優惠籤筒中，{detail}。每張抽到的機率相同。抽 1 張可獲得的折數期望值是多少？"
        return stem,F(sum(f*n for f,n in zip(folds,counts)),sum(counts)),(folds,counts)
    if kind=="sampling_systematic_cyclic_probability_choice":
        n,k,step=r.choice([(26,6,5),(37,7,6),(34,6,6),(45,8,6),(40,7,6)])
        target=r.randint(1,step)
        win=sum(target in {(first-1+j*step)%n+1 for j in range(k)} for first in range(1,step+1))
        stem=f"有 {n} 人，編號 1 到 {n}。先從前 {step} 號等機率抽 1 人，再每隔 {step} 號抽下一人，超過 {n} 就從 1 起循環，總共抽 {k} 人。第 {target} 號被抽中的機率是多少？"
        return stem,F(win,step),(n,k,step,target)
    if kind=="statistical_bar_pie_difference_choice":
        totals=tuple(10*r.randint(11,36) for _ in range(3))
        fractions=(r.choice([40,45,50]),30)
        fractions+= (100-sum(fractions)-5,5)
        return "長條圖是三年的銷售總額，圓形圖是第 3 年的銷售分配。第 3 年占比最高的兩類，銷售金額相差幾萬元？",F(totals[-1]*(fractions[0]-fractions[1]),100),(totals,fractions)
    if kind=="add_principle_single_pick_assessment_choice":
        a,b=r.randint(4,12),r.randint(4,12)
        return f"某校社團有 {a} 位男生、{b} 位女生。選一位同學擔任社長，共有幾種選法？",a+b,(a,b)
    if kind=="non_distinct_digit_arrangement_assessment_choice":
        counts = r.choice(((1,2,3),(2,2,2),(1,3,3),(2,2,3),(2,3,3),(1,2,4)))
        digits=r.sample(range(1,10),3)
        values=[str(d) for d,n in zip(digits,counts) for _ in range(n)]
        total=len(values)
        from math import prod
        s=f"將 {'、'.join(values)} 排成一列，可以排出幾個不同的 {total} 位數？"
        return s,factorial(total)//prod(factorial(n) for n in counts),(digits,counts)
    if kind=="sampling_systematic_kth_id_choice":
        step,count=r.randint(5,11),r.randint(4,7)
        first,k=r.randint(1,step),r.randint(2,count)
        return f"有 {step*count} 人，編號為 1 到 {step*count}。以間隔 {step} 做系統抽樣，若第一個抽到的號碼是 {first}，第 {k} 個抽到幾號？",first+(k-1)*step,(step,count,first,k)
    if kind=="repeated_unrestricted_assignment_choice":
        n,m=r.randint(3,6),r.randint(2,6)
        return f"有 {n} 位同學到店裡，每人從 {m} 種套餐中任選一種，可以選相同套餐。共有幾種點餐結果？",m**n,(n,m)
    if kind=="permutation_solve_n_choice":
        n=r.randint(2,8)
        return rf"若 \(P_3^{{2n}}={4*(2*n-1)}\times P_2^n\) 且 \(n\ge2\) 為自然數，求 \(n\)。",n,(n,)
    if kind=="permutation_leading_zero_choice":
        s,a,p,_=permutations("permutation_leading_zero_written",r)
        return s,int(a[0][1]),p
    if kind=="expectation_prize_event_choice":
        a,b,c=r.randint(3,6),r.randint(3,6),r.randint(2,5)
        money=r.randint(2,8)*100
        s=f"箱內有紅球 {a} 顆、白球 {b} 顆、黑球 {c} 顆。每顆球被取到的機會相同，任取 3 顆（不放回）。若三顆同色可得 {money} 元，否則得 0 元。獎金期望值為多少元？"
        return s,F(money*sum(comb(x,3) for x in (a,b,c)),comb(a+b+c,3)),(a,b,c,money)
    if kind=="expectation_reverse_fair_score_choice":
        options,penalty=r.randint(3,6),r.randint(1,5)
        return f"一道單選題有 {options} 個選項，僅一項正確。答錯倒扣 {penalty} 分；若均勻猜答的得分期望值為 0，答對應得幾分？",(options-1)*penalty,(options,penalty)
    if kind=="one_to_one_pairing_choice":
        n=r.randint(3,8)
        return f"將 {n} 位男生與 {n} 位女生配成 {n} 組混聲二重唱，每組一男一女，不計組別順序。共有幾種配法？",factorial(n),(n,)
    if kind=="event_filtering_choice":
        target=r.randint(3,11)
        return f"同時擲一紅一白兩顆公正骰子，以（紅，白）記錄結果。點數和為 {target} 的事件共有幾個樣本點？",6-abs(7-target),(target,)
    if kind=="conditional_probability_restricted_space_choice":
        n=r.randint(2,5)
        return f"擲 {n} 枚公正硬幣，各硬幣結果互不影響。已知至少有 1 枚正面，求全部正面的機率。",F(1,2**n-1),(n,)
    if kind=="probability_inverse_union_choice":
        a,b,c,d=[r.randint(2,9) for _ in range(4)]
        N=a+b+c+d
        s=rf"已知 \(P(A)={tex(F(a+c,N))}\)、\(P(B)={tex(F(b+c,N))}\)、\(P(A\cup B)={tex(F(a+b+c,N))}\)，求 \(P(A\cap B)\)。"
        return s,F(c,N),(a,b,c,d)
    if kind=="mean_reverse_missing_value_choice":
        vals=[r.randint(58,84) for _ in range(4)]
        desired=r.randint(ceil(F(sum(vals)+50,5)),(sum(vals)+95)//5)
        return f"五筆資料為 {'、'.join(map(str,vals))}、a，算術平均數為 {desired}，求 a。",5*desired-sum(vals),(vals,desired)
    if kind=="mean_correct_bad_datum_choice":
        n,mean=r.randint(4,7),r.randint(11,22)
        correct=r.randint(8,21)
        error=correct+r.choice([-3,-2,-1,1,2,3])*n
        return f"有 {n} 筆資料，算得平均數為 {mean}；其中 {correct} 被誤植成 {error}。改回後的平均數為多少？",mean+F(correct-error,n),(n,mean,correct,error)
    if kind=="binomial_coefficient_sum_inverse_choice":
        n=r.randint(4,11)
        lo,hi=2**n-1-r.randint(1,2**(n-2)),2**n-1+r.randint(1,2**(n-2))
        return rf"若正整數 \(n\) 滿足 \({lo}<C_1^n+C_2^n+\cdots+C_n^n<{hi}\)，則 \(n\) 為多少？",n,(lo,hi)
    a,b,k=r.randint(2,5),r.randint(5,10),r.randint(2,4)
    return f"袋內有黑球 {a} 顆、白球 {b} 顆。每顆球被取到的機會相同，一次任取 {k} 顆（不放回），至少有一顆黑球的機率是多少？",1-F(comb(b,k),comb(a+b,k)),(a,b,k)


def _sales_figures(totals, fractions):
    from math import cos, pi, sin
    from urllib.parse import quote

    out=['<svg xmlns="http://www.w3.org/2000/svg" width="520" height="250" viewBox="0 0 520 250">',
         '<rect width="520" height="250" fill="white"/>',
         '<g font-size="15" fill="#111827"><text x="48" y="25">銷售總額（萬元）</text>',
         '<text x="286" y="25">第 3 年銷售分配</text>',
         '<path d="M35 48v147h205" fill="none" stroke="#374151"/>']
    scale=130/max(totals)
    for index,t in enumerate(totals):
        x=54+index*62
        y=195-t*scale
        out.append(f'<rect x="{x}" y="{y:.1f}" width="33" height="{t*scale:.1f}" fill="#2463a0"/>'
                   f'<text x="{x+16}" y="{y-4:.1f}" text-anchor="middle">{t}</text>'
                   f'<text x="{x-3}" y="215">第 {index+1} 年</text>')
    cx,cy,rad=354,125,73
    prior=0
    for i,(value,color) in enumerate(zip(fractions,("#2a5d9f","#b45b18","#2c7a65","#704e96"))):
        def point(amount):
            angle=amount*2*pi/100-pi/2
            return f"{cx+rad*cos(angle):.2f},{cy+rad*sin(angle):.2f}"
        out.append(f'<path d="M{cx},{cy} L{point(prior)} A{rad},{rad} 0 0,1 {point(prior+value)} Z" '
                   f'fill="{color}" stroke="white" stroke-width="2"/>'
                   f'<rect x="439" y="{65+31*i}" width="14" height="14" fill="{color}"/>'
                   f'<text x="459" y="{77+31*i}">{chr(65+i)} {value}%</text>')
        prior+=value
    return "data:image/svg+xml,"+quote("".join(out)+"</g></svg>")


def generate_assessment(skill,kind,r):
    stem,ans,params=_assessment_stem(kind,r)
    ans=F(ans)
    probability=kind in {
        "conditional_probability_restricted_space_choice","probability_inverse_union_choice",
        "classical_unordered_complement_choice","sampling_systematic_cyclic_probability_choice",
    }
    if probability:
        distractors=[v for v in (ans/2,ans*2/3,(1+ans)/2,1-ans) if 0<=v<=1 and v!=ans]
    else:
        delta=max(1,abs(ans.numerator)//(5*ans.denominator))
        distractors=[ans+d*delta for d in (-2,-1,1,2,3,4) if ans+d*delta >= 0]
    values=[ans]+list(dict.fromkeys(v for v in distractors if v!=ans))[:3]
    if len(values)!=4:
        raise ValueError("four distinct assessment options required")
    r.shuffle(values)
    choices=[{"label":label,"text":rf"\({tex(v)}\)","value":str(v)} for label,v in zip("ABCD",values)]
    label=choices[values.index(ans)]["label"]
    contract={"answer_type":"single_choice","checker_key":"choice_label_checker","checker":"choice_label_checker",
              "equivalence_type":"choice_label","presentation_mode":"single_choice"}
    return {"skill_id":skill,"problem_type_id":kind,"generator_key":f"b4.curriculum.{kind}",
            "question_text":stem,"choices":choices,"answer":label,"correct_answer":label,
            "answer_type":"single_choice","presentation_mode":"single_choice","answer_contract":contract,
            "parameters":params,
            **({"image_base64":_sales_figures(*params)} if kind=="statistical_bar_pie_difference_choice" else {})}

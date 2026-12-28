"""Authored 2-1 variants covering factors, divisibility and prime decomposition."""
from functools import lru_cache
from itertools import permutations
from math import isqrt, prod
from random import Random, SystemRandom
import json

DOMAIN_KEY="junior_high.kangxuan_21_factors_and_multiples"
SCOPE=("junior_high","數學1上","2 分數的運算","2-1 因數與倍數")
SKILLS=tuple("jh_數學1上_"+name for name in
             ("FactorsAndMultiples","CommonDivisibilityRules","PrimeNumbersAndPrimeFactorization"))
GROUPS=({4,5,6,7,29,30,35},{8,9,10,11,12,13,14,15,16,17,18,19,31,32,33,36,37,41},
        set(range(20,29))|{34,38,39,40})
EXAMPLES=dict(zip((4,6,8,11,13,15,18,20,22,25,27),range(1,12)))
REFERENCE={10,17}
ADVANCED={6,7,9,18,22,23,27,28,33}
ASSESSMENT=set(range(35,42))
OPERATIONS={f"junior_kx_21_src{i:02}":i for i in range(4,42) if i not in REFERENCE}


def skill_for(order):
    return next((skill for skill,orders in zip(SKILLS,GROUPS) if order in orders),None)


def mastery_for(order):
    canonical={21:20}.get(order,order)
    return f"junior_kx_21_src{canonical:02}"


def anchor(order):
    if skill_for(order) is None:
        raise ValueError("unrecognized_source_position")
    if order in ASSESSMENT:
        kind,num="exercise",order-34
    elif order in EXAMPLES:
        kind,num="example",EXAMPLES[order]
    else:
        kind,num="in_class_practice",order-sum(i<=order for i in EXAMPLES)
    return f"junior_high_math_jh_1_up_2-1_{kind}_{num:03}_{order:03}"


def stage(order):
    return "reference" if order in REFERENCE else "assessment" if order in ASSESSMENT else "advanced" if order in ADVANCED else "basic"


def divisors(n):
    return [d for d in range(1,n+1) if n%d==0]


def prime_powers(n):
    exps={}
    for p in range(2,isqrt(n)+1):
        while n%p==0:
            exps[p]=exps.get(p,0)+1
            n//=p
    if n>1:exps[n]=exps.get(n,0)+1
    return exps


def written_prime_factors(n):
    return "*".join(f"{p}^{e}" if e>1 else str(p) for p,e in sorted(prime_powers(n).items()))


def digit_solutions(mask, divisor):
    return [i for i in range(10) if int(mask.replace("□",str(i)))%divisor==0]


def _pairs(n):
    return [(d,n//d) for d in divisors(n) if d*d<=n]


@lru_cache(maxsize=64)
def calendar_dates(n):
    ds=divisors(n)
    values=set()
    for a in ds:
        if a>31 or a**4>n:break
        rest=n//a
        for b in ds:
            if b<=a:continue
            if b>31 or b**3>rest:break
            if rest%b:continue
            remain=rest//b
            for c in ds:
                if c<=b:continue
                if c>31 or c*c>=remain:break
                if remain%c:continue
                d=remain//c
                if d<=c or d>31:continue
                for x,y in ((a+b,c+d),(a+c,b+d),(a+d,b+c)):
                    month,day=sorted((x,y))
                    max_day=(31,29,31,30,31,30,31,31,30,31,30,31)
                    if 1<=month<=12 and 1<=day<=max_day[month-1]:
                        values.add((month,day))
                    if x!=y and 1<=day<=12 and month<=max_day[day-1]:
                        values.add((day,month))
    return tuple(sorted(values))


def _tex(value):
    return r"\("+str(value)+r"\)"


def generate(order,seed):
    if order in REFERENCE or skill_for(order) is None:
        raise ValueError("reviewed_reference_only")
    r=Random(seed if order not in {14,21} else seed ^ (order<<12))
    p,q=r.sample((3,5,7,11),2)
    n=r.randint(11,89)
    a,b,c=r.sample(range(1,9),3)
    kinds=[];labels=[];opts=[];ref=[]
    yn=["是","否"];classification=["質數","合數"]
    if order in {4,5}:
        k=r.choice((2*p*p,2*p**3,2*p*q)) if order==4 else p*p*q*q
        stem=f"列出 {k} 的所有正整數因數乘積組合（例如格式 1×{k}，交換不另算）；再由小到大列出所有正因數。各欄用逗號分隔。"
        values=[",".join(f"({d},{e})" for d,e in _pairs(k)),divisors(k)]
        kinds=["pairs","ordered"];labels=["因數配對","由小到大的因數"]
    elif order==6:
        k=2*p*q
        ds=divisors(k)
        i,j=2,5
        words=[str(d) for d in ds]
        words[i],words[j],words[-1]="u","v","M"
        stem="某正整數 M 的全部正因數由小到大為 "+ "、".join(words)+"。求 u、v。"
        values=[ds[i],ds[j]];labels=["u","v"]
        ref=["因數從兩端配對時，乘積都是 M。"]
    elif order==7:
        k=p**4
        stem=f"正整數 N 的全部正因數依序為 1、{p}、u、{p**3}、N。求 u、N。"
        values=[p*p,k];labels=["u","N"];ref=["正因數以中央因數為對稱配對，這裡 N 是完全平方數。"]
    elif order in {8,9}:
        mask=f"{a}{b}{c}{r.randrange(10)}□"
        stem=f"五位數 {mask} 同時是 2 與 5 的倍數時，□ 可填哪個數字？"
        values=[0]
        if order==9:
            stem+="若它是 5 的倍數，但不是 2 的倍數，又可填什麼？";values.append(5)
        labels=["同時是 2 和 5 的倍數","只符合 5 的倍數"][:len(values)]
    elif order==11:
        number=n*100+(a*4 if b%2==0 else a*4+2)
        mask=f"{a}{b}{c}{a}□"
        stem=f"(1) 判斷 {number} 能否被 4 整除。(2) 若 {mask} 必須被 4 整除，列出 □ 的所有候選數字。"
        values=["是" if number%4==0 else "否",digit_solutions(mask,4)];kinds=["choice","set"];opts=[yn,[]]
    elif order==12:
        x,y=n*100+4*a,n*100+4*b+2
        if c%2:x,y=y,x
        mask=f"{a}{b}{c}{r.randrange(10)}□2"
        stem=f"分別判斷 {x}、{y} 能否被 4 整除。若 {mask} 要被 4 整除，列出 □ 的所有候選數字。"
        values=["是" if x%4==0 else "否","是" if y%4==0 else "否",digit_solutions(mask,4)]
        kinds=["choice","choice","set"];opts=[yn,yn,[]]
    elif order in {13,14,15}:
        d=3 if order==15 else 9
        number=(n*100+a)*d+ (1 if b%2 else 0)
        zeros=[a,b,0,0,0,c]
        pos=2 if order!=14 else 3
        if order==14:
            # The boundary case has both 0 and 9, unlike the unique digit
            # in the preceding example. Students must list both.
            tail=(-a-2*b-c)%9
            zeros=[a,b,c,0,b,tail]
        if order==13 and (a+b+c)%9==0:
            zeros[-1]=(c+1)%10
        mask="".join(map(str,zeros[:pos]))+"□"+"".join(map(str,zeros[pos+1:]))
        stem=f"(1) 判斷 {number} 是不是 {d} 的倍數。(2) 要讓 {mask} 成為 {d} 的倍數，列出 □ 的所有候選數字。"
        values=["是" if number%d==0 else "否",digit_solutions(mask,d)];kinds=["choice","set"];opts=[yn,[]]
    elif order==16:
        triplet=r.choice(((1,2,3),(2,4,6),(1,3,8),(4,5,6),(2,7,9)))
        numbers=sorted(int("".join(map(str,p))) for p in permutations(triplet))
        r.shuffle(numbers);mask=f"{a}□{b}{c}"
        stem=f"從 {'、'.join(map(str,numbers))} 列出所有 3 的倍數；再列出令 {mask} 為 3 的倍數的 □ 數字。"
        values=[[x for x in numbers if x%3==0],digit_solutions(mask,3)];kinds=["set","set"]
        labels=["符合的三位數","符合的 □ 數字"]
    elif order==18:
        # One vacant digit; deliberately include examples with alternating
        # digit sums equal, and with a difference of 11.
        w=r.choice((0,1))
        if w:
            chars=[7,0,8,a,6,8]
        else:
            chars=[a,b,c,0,b,c]
        mask="".join(map(str,chars[:1]))+"□"+"".join(map(str,chars[2:]))
        expected=digit_solutions(mask,11)
        if not expected:
            mask=f"{a}□{b}{c}{c}{b}";expected=digit_solutions(mask,11)
        stem=f"要讓六位數 {mask} 可以被 11 整除，□ 裡可填哪些數字？"
        values=[expected];kinds=["set"]
    elif order==19:
        k=n*11+b*110; m=n*110+a*11+1
        if c%2:k,m=m,k
        stem=f"分別判斷 {k} 及 {m} 是不是 11 的倍數。"
        values=["是" if k%11==0 else "否","是" if m%11==0 else "否"];kinds=["choice"]*2;opts=[yn]*2
    elif order in {20,21}:
        prime=r.choice((23,29,31,37,41,43,47))
        composite=p*q
        nums=[composite,prime] if order==20 else [prime,composite]
        stem=f"分別判斷 {nums[0]} 與 {nums[1]} 是質數還是合數。"
        values=["質數" if len(divisors(x))==2 else "合數" for x in nums];kinds=["choice"]*2;opts=[classification]*2
    elif order in {22,23,24}:
        nums=[r.choice((12,18,24,30,36,48,60)),r.choice((11,13,17,19))] if order==22 else [r.choice((16,36,64,100,144,225,324,900))] if order==23 else [r.choice((11,13,17,19))]
        stem=f"用 {' 與 '.join(map(str,nums))} 個邊長 1 的小正方形分別拼成沒有剩餘的矩形。旋轉成同樣長寬視為同一種，正方形也算。各有幾種？"
        if order==24:
            stem=f"若小正方形總數 n 是質數（例如 n={nums[0]}），可以拼出幾種不同的矩形？旋轉不另算。"
        values=[len(_pairs(x)) for x in nums]
        ref=["把小正方形總數拆成長×寬，列出不重複的因數配對。"]
    elif order in {25,26,38}:
        nums=[2**a*3**b*q] if order==25 else [p*q*13,2*3**2*q**2] if order==26 else [p**2*q,2*11**2,2*3*q*13]
        stem=f"依序寫出 {'、'.join(map(str,nums))} 的標準分解式及所有質因數。相同質因數以次方表示；質因數列舉用逗號。"
        values=[]
        for i,x in enumerate(nums,1):
            values.extend((written_prime_factors(x),sorted(prime_powers(x))))
            labels.extend((f"({i}) 標準分解式",f"({i}) 所有質因數"))
            kinds.extend(("prime","set"))
    elif order==27:
        pool=[k for k in (1015,1045,1190,1330,1540,1716,1870,2145,2295,2431,2730,3003,3927) if len(calendar_dates(k))==1]
        k=r.choice(pool)
        month,day=calendar_dates(k)[0]
        stem=(f"同學把 {k} 拆成四個互不相同的正整數（允許 1）相乘。"
              "把這四個數配成兩組，每組兩數相加，所得兩數分別是生日的月和日。"
              "以閏年日期為準，求唯一可能的月、日。")
        values=[month,day];labels=["月份","日期"]
        ref=[f"列出所有有效因數四元組，檢查三種分組與有效月份日數後，只剩 {month} 月 {day} 日。"]
    elif order in {28,40}:
        i,j=(2+a%2,2+b%3)
        if order==28:
            base,d=3,r.choice((5,7))
            k=2**i*base**j*d
            form="2^a×b^c×d"
            pin=f"{i}{base}{j}{d}"
        else:
            base=3
            safe=[(ii,jj,dd,2**ii*base**2*13**jj*19**dd)
                  for ii in range(1,5) for jj in (1,2) for dd in (1,2)
                  if 100000<=2**ii*base**2*13**jj*19**dd<=999999]
            i,j,d,k=r.choice(safe)
            form="2^a×b^2×13^c×19^d"
            pin=f"{i}{base}{j}{d}"
        stem=f"練習碼的四個數字依序是 a、b、c、d。已知 {k} 的標準質因數分解寫為 {_tex(form)}，請依序輸入四個數字，不加逗號。"
        values=[pin];kinds=["pin"];labels=["四個數字"]
        ref=[f"展開質因數分解並對照底數與指數：{written_prime_factors(k)}。"]
    elif order==29:
        stem=f"1 是 {n} 的正因數嗎？";values=["是"];kinds=["choice"];opts=[yn]
    elif order==30:
        stem=f"0 是 {n} 的倍數嗎？";values=["是"];kinds=["choice"];opts=[yn]
        ref=[f"0={n}×0。"]
    elif order==31:
        end=4*r.randrange(11,25)
        stem=f"任意填好兩個方框後，六位數 {a}{b}□□{end} 是否必為 4 的倍數？"
        values=["是"];kinds=["choice"];opts=[yn]
    elif order==32:
        stem=f"整數若為 9 的倍數（例如 {9*n}），必定是 3 的倍數嗎？"
        values=["是"];kinds=["choice"];opts=[yn]
    elif order==33:
        # Some variants have no permissible digit (the missing solution
        # would be 10); others have one. Test alternating sums in both cases.
        m=f"{a}{b}{c}□{r.randrange(10)}"
        stem=f"五位數 {m} 的方框可以填某個 0 到 9 的數字，使它成為 11 的倍數嗎？"
        values=["是" if digit_solutions(m,11) else "否"];kinds=["choice"];opts=[yn]
    elif order==34:
        x=r.choice((1,2,3,4))
        stem=f"「最小的合數是 {x}」是否正確？";values=["是" if x==4 else "否"];kinds=["choice"];opts=[yn]
    elif order==35:
        x,y=p,q*a
        stem=f"兩個正整數的乘積為 {x*y}，和為 {x+y}。列出這兩個整數，順序不限，以逗號分隔。"
        values=[[x,y]];kinds=["set"]
    elif order in {36,37}:
        mask=f"{a}{b}{c}{n%10}□" if order==36 else f"{a}□{b}{c}{n%10}"
        divs=(2,5,4) if order==36 else (9,3,11)
        # Keep each provided field meaningful; an 11-test might otherwise
        # have none for this digit placement.
        if not digit_solutions(mask,divs[-1]):
            mask=f"{a}□{b}{b}{9-a}" if order==37 else mask
        stem=f"五位數 {mask}。分別列出令它可以被 {'、'.join(map(str,divs))} 整除的 □ 數字，各欄用逗號分隔。"
        values=[digit_solutions(mask,d) for d in divs];kinds=["set"]*3
        labels=[f"可被 {d} 整除" for d in divs]
    elif order==39:
        factors=(2**a*3,3,3*q)
        stem=f"把 {'×'.join(map(str,factors))} 的乘積寫成標準質因數分解式，不要只寫乘積的整數值。"
        values=[written_prime_factors(prod(factors))];kinds=["prime"]
    elif order==41:
        # Deliberately chose a number divisible by neither 9 nor 4; the
        # sum is divisible by 3, which does not imply divisibility by 9.
        m=111112+36*n
        while sum(map(int,str(m)))%3 or m%9==0 or m%4==0:
            m+=1
        digit_sum=sum(map(int,str(m)))
        stem=(f"針對六位數 {m} 是否是 9 的倍數，有三個判斷。"
              f"甲：用 9 除，餘數 {m%9}，所以不是。"
              f"乙：各位數字和 {digit_sum} 是 3 的倍數，所以也是 9 的倍數。"
              f"丙：末兩位 {m%100:02} 不是 4 的倍數，所以這個數不是 9 的倍數。"
              "請分別判斷每人的理由與結論是否成立；理由可在手寫區補充。")
        values=["是","否","否"];kinds=["choice"]*3;opts=[yn]*3;labels=["甲","乙","丙"]
        ref=["直接除的餘數正確。數字和可判斷 9，但必須判斷能否被 9 整除；末兩位測試是 4 的整除規則。"]
    else:
        raise ValueError("unknown_source_position")
    parts=[];answers={}
    formats={"numeric":("rational_checker","numeric_exact",None),
             "choice":("text_short_checker","normalized_string",None),
             "set":("solution_set_checker","unordered_solution_set",None),
             "pairs":("text_short_checker","normalized_string","positive_factor_pairs"),
             "ordered":("text_short_checker","normalized_string","ascending_integer_list"),
             "prime":("text_short_checker","normalized_string","canonical_prime_factorization"),
             "pin":("text_short_checker","normalized_string","fixed_four_digits")}
    for i,value in enumerate(values):
        key=f"part_{i+1}";kind=kinds[i] if kinds else "numeric"
        checker,eq,required=formats[kind]
        part=dict(key=key,label=labels[i] if labels else str(i+1),checker=checker,checker_key=checker,equivalence_type=eq)
        if required:part["required_form"]=required
        if kind in {"pairs","ordered","prime","pin"}:part["input_type"]="math_expression"
        if kind=="choice":part.update(input_type="select",choices=opts[i])
        if kind=="set":part.update(solution_members="exact_rational",reject_duplicate_members=True)
        parts.append(part)
        answers[key]=",".join(map(str,value)) if kind in {"set","ordered"} else str(value)
    return dict(question=stem,question_text=stem,correct_answer=answers,answer=answers,
                answer_type="multi_part",presentation_mode="multiple_inputs",component_id=anchor(order),
                problem_type_id=f"junior_kx_21_src{order:02}",source_kind=stage(order),variation_available=True,
                handwriting_allowed=True,reference_solution=ref,
                answer_contract=dict(answer_type="multi_part",checker="multi_part_answer_checker",parts=parts))


def build(*,seed,domain_operation,constraints=None):
    seed=SystemRandom().getrandbits(32) if seed is None else seed
    q=generate(OPERATIONS[domain_operation],seed)
    return {"domain_operation":domain_operation,"answer":q["correct_answer"],"givens":{"seed":seed}}


def validate(matrix):
    try:
        return build(seed=matrix["givens"]["seed"],domain_operation=matrix["domain_operation"])==matrix
    except (KeyError,TypeError,ValueError):
        return False


def adapt(matrix,*,domain_operation,**_):
    if matrix.get("domain_operation")!=domain_operation or not validate(matrix):
        raise ValueError("wrong_operation")
    return generate(OPERATIONS[domain_operation],matrix["givens"]["seed"])


def reviewed_order(row):
    from core.junior_kangxuan_originals import entry_for_junior_reviewed_row
    if (row.source_curriculum,row.source_volume,row.source_chapter,row.source_section)!=SCOPE:
        return None
    try:
        source=json.loads(row.notes or "{}")["question_anchor"]
        order=source["source_order"]
        if source["publisher"]=="kangxuan" and source["anchor_id"]==anchor(order) and row.skill_id==skill_for(order) and entry_for_junior_reviewed_row(row):
            return order
    except (KeyError,TypeError,ValueError):
        return None
    return None


def resolve_catalog(rows):
    matched={}
    for row in rows:
        order=reviewed_order(row)
        if order is None or order in matched:
            return {}
        matched[order]=row.id
    if set(matched)!=set(range(4,42)):
        return {}
    return {anchor(i):dict(textbook_example_id=matched[i],source_anchor_id=anchor(i),skill_id=skill_for(i),
           operation=f"junior_kx_21_src{i:02}" if i not in REFERENCE else None,mastery_type=mastery_for(i),
           stage=stage(i),worksheet_order=i-34 if i in ASSESSMENT else None,graded=i not in REFERENCE)
           for i in sorted(matched)}


from . import workbook_adapter as _workbook_adapter
WORKBOOK_OPERATIONS = dict(_workbook_adapter.BINDINGS)
_legacy_build, _legacy_validate, _legacy_adapt = build, validate, adapt
def build(*,seed,domain_operation,constraints=None):
    if domain_operation in WORKBOOK_OPERATIONS:return _workbook_adapter.build(seed=seed,domain_operation=domain_operation,constraints=constraints)
    return _legacy_build(seed=seed,domain_operation=domain_operation,constraints=constraints)
def validate(matrix):
    if matrix.get("domain_operation") in WORKBOOK_OPERATIONS:return _workbook_adapter.validate(matrix)
    return _legacy_validate(matrix)
def adapt(matrix,*,domain_operation,**kwargs):
    if domain_operation in WORKBOOK_OPERATIONS:return _workbook_adapter.adapt(matrix,domain_operation=domain_operation,**kwargs)
    return _legacy_adapt(matrix,domain_operation=domain_operation,**kwargs)

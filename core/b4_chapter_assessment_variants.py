"""Seeded B4 assessment variants for missing or fixed textbook routes."""
from collections import Counter
from itertools import product
from math import comb, factorial, perm
from random import Random
from statistics import median
from urllib.parse import quote
from sympy import Rational as Q, Integer as I, latex, sqrt

# The source sequence uses one slot per question, not one per mastery ID.
KINDS = {
    1:{1:"add_principle_single_pick_assessment_choice",2:"product_of_independent_categories",
       4:"distinct_digits_fixed_hundreds",5:"permutation_count_numeric",6:"fixed_last_forbidden_first",
       7:"order_with_country_blocks",9:"forbidden_first_arrangement",11:"non_distinct_digit_arrangement_assessment_choice",
       12:"identical_adjacent_block",13:"permutation_notation",16:"combination_count",
       17:"same_parity_pair",18:"fixed_group_selection",19:"meal_mixed_selection",20:"minimum_group_selection",
       21:"at_least_one_group",22:"segmented_seating",23:"binomial_mixed_coefficient",25:"laurent_binomial_coefficient"},
    2:{1:"union_cardinality",2:"subset_count_difference",3:"identify_wrong_set_statement",
       5:"coin_dice_space_size",6:"neither_event_count",7:"dice_sum_lower_bound_probability",
       8:"probability_all_pairs_adjacent",9:"dice_sum_multiple_probability",10:"probability_exact_two_group_selection",
       12:"probability_inverse_union_choice",13:"probability_avoid_outcomes",15:"probability_three_group_selection",
       16:"uniform_prize_expected_value",17:"two_coins_expected_value",18:"dice_match_net_expected_value"},
    3:{1:"recognize_sampling_method",2:"recognize_sampling_method",3:"recognize_sampling_method",
       5:"cumulative_above_fail_count",6:"cumulative_interval_count",7:"cumulative_interval_count",
       9:"weighted_mean_of_two_groups",11:"weighted_mean_from_table",12:"conceptual_dispersion_judgment",
       13:"compute_linear_transform_median_and_range",14:"population_standard_deviation",15:"transformed_mean",
       16:"dispersion_compare_changed_datum_multi_choice",17:"linear_transform_original_sd_choice",18:"linear_transform_new_sd_choice",
       19:"empirical_rule_population_count_choice",20:"normal_below_cutoff"},
}


def assessment_kind(chapter,number):
    t=KINDS.get(chapter,{}).get(number)
    if not t or t.endswith("_choice") or t in {"cumulative_above_fail_count","cumulative_interval_count", "conceptual_dispersion_judgment","compute_linear_transform_median_and_range"}:
        return t
    return "chapter_assess_"+t+"_choice"


def m(x):
    return rf"\({latex(x)}\)"


def count_ch1(n,r):
    a,b,c=(r.randint(4,8) for _ in range(3))
    if n==2:
        return f"客製飲品有 {a} 種茶底、{b} 種甜度、{c} 種冰量，可自由選擇是否加料。共有幾種搭配？",a*b*c*2,"各項選擇彼此獨立，將各項選擇數相乘。"
    if n==4:
        k=r.randint(1,9)
        lower=r.randint(0,4)
        start=100*k+10*lower
        return f"由 {start} 到 {100*k+99} 的整數中，三個數字都不同的有幾個？",sum(
            len({k,t,u})==3 for t,u in product(range(lower,10),range(10))),"百位固定，依十位數字列出可能的個位數再加總。"
    if n==5:
        digits=r.sample("123456789",a); k=r.randint(2,4)
        return f"從 {'、'.join(digits)} 選 {k} 個不同數字排成 {k} 位數。共有幾個？",perm(a,k),"數字不能重複，且順序不同是不同的數。"
    if n==6:
        return f"{a} 位不同學生排隊，乙必須站最後，甲不能站最前。共有幾種排法？",(a-2)*factorial(a-2),"固定乙後，甲只能在中間的位置，其餘人再排列。"
    if n==7:
        return f"巡演包含必須先走完的甲國 {a} 座城市，再走乙國 {b} 座城市。每城去一次。共有幾種順序？",factorial(a)*factorial(b),"兩國的城市各自排列，再將兩國的排法數相乘。"
    if n==9:
        return f"{a} 幅不同的畫排成一排，其中甲畫不能掛在最左邊。共有幾種排法？",(a-1)*factorial(a-1),"先替最左邊選一幅非甲畫，再排剩下的畫。"
    if n==12:
        a,b,c=(r.randint(2,4) for _ in range(3))
        return f"將 {a} 張紅卡、{b} 張藍卡與 {c} 張黃卡排成一列。同色不可區分，且所有紅卡必須相鄰。共有幾種排法？",factorial(1+b+c)//(factorial(b)*factorial(c)),"將所有紅卡當作一塊；排列時須除以藍、黃各自的階乘。"
    if n==13:
        k=r.randint(2,a-1)
        return f"用 {a} 種顏色為 {k} 個編號不同的圓環塗色，每圈一色且顏色不可重複。何式可求塗法數？",(rf"\(P_{{{k}}}^{{{a}}}\)",[rf"\(C_{{{k}}}^{{{a}}}\)",rf"\({k}^{{{a}}}\)",rf"\({a}^{{{k}}}\)"]),"圓環可區分，選色不重複，是由 a 種取 k 種排列。"
    if n==16:
        k=r.randint(2,3)
        return f"有 {a} 種不同顏料，取 {k} 種等量混合。不同選法得到的顏色都不同，會有幾種顏色？",comb(a,k),"只看選了哪幾種，無須考慮順序。"
    if n==17:
        odds,evens=r.randint(2,5),r.randint(2,5)
        numbers=sorted(r.sample(range(1,20,2),odds)+r.sample(range(2,22,2),evens))
        return f"從 {'、'.join(map(str,numbers))} 選兩個不同的數，和為偶數的選法有幾種？",comb(odds,2)+comb(evens,2),"兩數同奇或同偶，分別組合後相加。"
    if n==18:
        u,v=r.randint(2,3),r.randint(2,4)
        return f"從甲組 {a} 人與乙組 {b} 人選代表。若甲組取 {u} 人、乙組取 {v} 人，共有幾種選法？",comb(a,u)*comb(b,v),"兩組分別組合，再用乘法原理。"
    if n==19:
        k=r.randint(2,3)
        return f"套餐有 {a} 種主菜、{b} 種配菜、{c} 種飲品。選 1 道主菜、{k} 道不同配菜與 1 種飲品，有幾種搭配？",a*comb(b,k)*c,"配菜不計順序，其餘兩類各選一，再相乘。"
    if n==20:
        k=r.randint(2,3); total=r.randint(4,5)
        return f"題庫有 {a} 道計算題與 {b} 道選擇題。選 {total} 題，計算題至少 {k} 題。共有幾種選法？",sum(comb(a,j)*comb(b,total-j) for j in range(k,min(a,total)+1)),"依實際選到的計算題數分情況，相加且不重複。"
    if n==21:
        k=r.randint(2,4)
        return f"從甲班 {a} 人、乙班 {b} 人選 {k} 人，至少有 1 位乙班學生。共有幾種選法？",comb(a+b,k)-comb(a,k),"所有選法減去全選甲班的選法。"
    if n==22:
        a,b,c=(r.randint(2,5) for _ in range(3)); k=r.randint(1,c)
        return f"一排座位依序分成 {a} 個甲區、{b} 個乙區與 {k} 個丙區座位。甲組 {a} 人、乙組 {b} 人都坐各自的區，丙組 {c} 人中僅選 {k} 人入座。座位可區分，有幾種排法？",factorial(a)*factorial(b)*perm(c,k),"甲乙組全排列，丙組選 k 人排列。"
    if n==23:
        u=r.randint(1,3); v=r.choice([-3,-2,2,3]); j=r.randint(1,a-1)
        return rf"\(({u}x{v:+d}y)^{{{a}}}\) 展開後，\(x^{{{a-j}}}y^{{{j}}}\) 項的係數為何？",comb(a,j)*u**(a-j)*v**j,"選擇取 y 的因式，再乘上係數的冪次。"
    if n==25:
        a=r.randint(3,8); u=r.randint(2,4); v=r.choice([-3,-2,-1,1,2,3]); j=r.randint(1,a-1); e=2*a-3*j
        power="常數項" if not e else rf"\(x^{{{e}}}\) 項"
        sign="+" if v>0 else "-"
        return rf"\(({u}x^2{sign}\frac{{{abs(v)}}}{{x}})^{{{a}}}\) 的展開式中，{power}的係數為何？",comb(a,j)*u**(a-j)*v**j,"若取倒數項 j 次，x 指數為 2(n−j)−j；先解出 j 再求係數。"
    raise ValueError(n)


def setstr(items):
    return "{"+"、".join(map(str,sorted(items)))+"}"


def count_ch2(n,r):
    a,b,c=(r.randint(3,8) for _ in range(3))
    if n==1:
        A=set(r.sample(range(15),a)); B=set(r.sample(range(15),b))
        return f"設 A＝{setstr(A)}、B＝{setstr(B)}，聯集 A∪B 有幾個元素？",len(A|B),"合併兩集合；重複元素只算一次。"
    if n==2:
        if b>=a:a,b=max(a,b)+1,min(a,b)
        return f"集合 A 有 {a} 個元素，B 有 {b} 個元素。A 的子集合數比 B 多多少？",2**a-2**b,"有 n 個元素的集合有 2ⁿ 個子集合。"
    if n==3:
        U=set(range(a+6)); A=set(r.sample(sorted(U),4)); B=set(r.sample(sorted(U),5))
        return (f"宇集 U＝{setstr(U)}、A＝{setstr(A)}、B＝{setstr(B)}。下列何者錯誤？",
                ("A−B＝"+setstr(B-A),["(A∪B)′＝"+setstr(U-(A|B)),"A′∩B′＝"+setstr((U-A)&(U-B)),"A∩B＝"+setstr(A&B)]),
                "A−B 是在 A 裡而不在 B 裡的元素。")
    if n==5:
        coins=r.randint(1,4); dice=r.randint(1,3)
        return f"同時投擲 {coins} 枚可區分的硬幣和 {dice} 顆可區分的骰子，樣本空間有多少個結果？",2**coins*6**dice,"硬幣每枚 2 種，骰子每顆 6 種，使用乘法原理。"
    if n==6:
        t=a+b+c+r.randint(1,10)
        return f"全班 {t} 人，英文及格 {a+c} 人，數學及格 {b+c} 人，皆及格 {c} 人。兩科皆不及格幾人？",t-a-b-c,"容斥算至少一科及格後，從全班扣除。"
    if n in {7,9}:
        k=r.randint(5,11) if n==7 else r.randint(3,7)
        cond=f"不小於 {k}" if n==7 else f"是 {k} 的倍數"
        ans=Q(sum((i+j>=k if n==7 else (i+j)%k==0) for i,j in product(range(1,7),repeat=2)),36)
        return f"擲兩顆公平骰子，點數和{cond}的機率為何？",ans,"列出符合條件的有序點數對，除以 36 種等可能結果。"
    if n==8:
        g=r.randint(2,5)
        return f"{g} 個班各派 2 名同學，這 {2*g} 人隨機排成一列。求每班的兩位同學都相鄰的機率。",Q(factorial(g)*2**g,factorial(2*g)),"同班兩人包成一組，組內可交換，再除以總排法。"
    if n==10:
        return f"從 {a} 張流行和 {b} 張古典唱片中隨機取兩張不同唱片，各一張的機率多少？",Q(a*b,comb(a+b,2)),"分別從兩類中選一，再除以任取兩張的選法數。"
    if n==12:
        na,nb,nc,total=a+c,b+c,c,a+b+c+r.randint(3,10)
        return rf"已知 \(P(A)={latex(Q(na,total))}\)、\(P(B)={latex(Q(nb,total))}\)、\(P(A\cup B)={latex(Q(na+nb-nc,total))}\)，求 \(P(A\cap B)\)。",Q(nc,total),"將 A、B 的機率相加再減聯集的機率。"
    if n==13:
        k=r.randint(1,4); rolls=r.randint(2,4); avoid=sorted(r.sample(range(1,7),k))
        return f"公平骰子擲 {rolls} 次，每一次都未出現 {'、'.join(map(str,avoid))} 中任何一個點數的機率是多少？",Q(6-k,6)**rolls,"每次避開 k 種點數，且各次獨立。"
    if n==15:
        return f"箱中有 {a} 顆紅球、{b} 顆藍球、{c} 顆綠球，一次隨機取 3 顆。恰有 2 紅 1 藍的機率？",Q(comb(a,2)*b,comb(a+b+c,3)),"分色組合，再除以全部選法。"
    if n==16:
        p,q,t=r.sample([100,200,300,500,800,1000,2000],3)
        return f"抽獎箱有 {a} 張 {p} 元、{b} 張 {q} 元、{c} 張 {t} 元的獎券。隨機抽一張，獎金期望值是多少元？",Q(a*p+b*q+c*t,a+b+c),"各種獎金乘上其出現機率後相加。"
    if n==17:
        u,v=r.sample([1,5,10,20,50],2)
        return f"袋中有 {a} 枚 {u} 元、{b} 枚 {v} 元的硬幣。不放回隨機取 2 枚，求總金額期望值。",Q(2*(a*u+b*v),a+b),"兩次各自的期望值相同，總金額的期望值是兩次相加。"
    if n==18:
        gain=a*20; loss=b*5
        return f"擲兩顆公平骰子，點數相同則得 {gain} 元，否則扣 {loss} 元。求淨所得的期望值。",Q(gain-5*loss,6),"兩骰相同機率為 1/6，其餘為 5/6；扣款以負值計。"
    raise ValueError(n)


def cumulative_chart(counts,reverse,units,start,step):
    sums=[sum(counts[:i]) for i in range(len(counts)+1)]
    if reverse:sums=[sums[-1]-v for v in sums]
    scale=lambda v: 180-120*v/max(sums)
    points=[(48+65*i,scale(v)) for i,v in enumerate(sums)]
    svg=['<svg xmlns="http://www.w3.org/2000/svg" width="445" height="228" viewBox="0 0 445 228">',
         '<rect width="445" height="228" fill="white"/><g font-size="13" fill="#111827">',
         '<text x="9" y="23">累積人數（人）</text>',f'<text x="373" y="215">{units}</text>']
    tick=10 if max(sums)>35 else 5
    for i in range(0,max(sums)+1,tick):
        y=scale(i)
        svg.append(f'<path d="M42 {y:.1f}H377" stroke="#d1d5db"/><text x="12" y="{y+4:.1f}">{i}</text>')
    for i,(px,_) in enumerate(points):
        svg.append(f'<text x="{px-9}" y="199">{start+step*i}</text>')
    svg.append('<path d="M48 50V180H384" fill="none" stroke="#475569"/>')
    line=" ".join(f"{x:.1f},{y:.1f}" for x,y in points)
    svg.append(f'<polyline points="{line}" fill="none" stroke="#1d4ed8" stroke-width="2.8"/>')
    for (px,py),v in zip(points,sums):
        svg.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="3" fill="#1d4ed8"/><text x="{px+5}" y="{py-6:.1f}">{v}</text>')
    return "data:image/svg+xml,"+quote("".join(svg)+"</g></svg>")


def count_ch3(n,r,method=None):
    a,b,c=(r.randint(3,8) for _ in range(3))
    routes=["簡單隨機抽樣","系統抽樣","分層隨機抽樣","部落抽樣"]
    extra={}
    if n in {1,2,3}:
        i=r.randrange(4) if method is None else method
        if i==2:s=f"全校有 {a} 個科。每個科各自按學生人數比例，隨機抽學生做閱讀測驗。"
        elif i==0:s=f"公司有 {a*60} 人。所有員工編號一起放入抽獎箱，隨機抽出 {b} 個不同號碼。"
        elif i==1:s=f"先隨機抽出一個起點，再按名冊順序每隔 {a} 人抽 1 人。"
        else:s=f"某校有 {a*5} 班。隨機挑出 {b} 個班級，再訪問抽中班級的每位學生。"
        return s+"這是哪種抽樣？",(routes[i],[v for j,v in enumerate(routes) if i!=j]),[
            "從全體直接抽人。","抽取起點後，依固定間距取樣。","從每層各自抽取。","先抽群，再調查群內全體。"][i],extra
    if n in {5,6,7}:
        counts=[a,b,c,r.randint(4,9),r.randint(5,10)]
        if n in {5,6}:
            extra["image_base64"]=cumulative_chart(counts,True,"分數（分）",40,10)
            name="上圖是某班成績的以上累積次數折線圖。"
            if n==5:return name+"低於 60 分者幾人？",a+b,"用全班人數減去 60 分以上累積人數。",extra
            return name+"70 分以上、未滿 80 分者幾人？",counts[3],"70 分以上減 80 分以上人數。",extra
        extra["image_base64"]=cumulative_chart(counts,False,"年齡（歲）",20,10)
        return "上圖是員工年齡的未滿累積次數折線圖。30 歲以上、未滿 40 歲者幾人？",b,"未滿 40 歲減未滿 30 歲人數。",extra
    if n==9:
        x,y=r.sample(list(range(55,85,5)),2)
        return f"甲組 {a*5} 人平均 {x} 分，乙組 {b*5} 人平均 {y} 分。合併後平均成績為何？",Q(a*x+b*y,a+b),"加總兩組總分再除以總人數。",extra
    if n==11:
        weights=[r.randint(1,5) for _ in range(4)]; scores=[r.randint(55,95) for _ in range(4)]
        context="\n".join(f"科目 {i}：{s} 分、{w} 小時" for i,(s,w) in enumerate(zip(scores,weights),1))
        return "以授課時數為權數，求加權平均。\n"+context,Q(sum(x*w for x,w in zip(scores,weights)),sum(weights)),"每科成績乘以權數，再除以總權數。",extra
    if n==12:
        return f"比較 {a} 家店同款商品，最貴與最便宜相差 {b*50} 元。這是什麼統計量？",("全距",["四分位距","標準差","算術平均數"]),"全距是最大值減最小值。",extra
    if n==13:
        return f"將每筆資料都減去 {a*10}。新資料中位數、全距各有何變化？",(f"中位數減 {a*10}，全距不變",["中位數和全距都不變",f"中位數和全距都減 {a*10}",f"中位數不變，全距減 {a*10}"]),"平移會移動中位數，最大與最小值之差不變。",extra
    if n==14:
        center=r.randint(65,85); nums=[center+a,center-a,center+b,center-b,center];r.shuffle(nums)
        return f"五筆資料：{'、'.join(map(str,nums))}。求母體標準差。",sqrt(Q(2*(a*a+b*b),5)),"離均差平方和除以 5，再開平方。",extra
    if n==15:
        nums=[r.randint(40,85) for _ in range(5)]
        return rf"將 {'、'.join(map(str,nums))} 每筆乘以 \({latex(Q(a,10))}\) 再加 {b}。求新平均。",Q(a,10)*Q(sum(nums),5)+b,"平均數接受同一個線性變換。",extra
    if n==16:
        xs=[1,2,2,4,5,6,7,8,8,8]; y=r.choice([9,7,5]); before=[x+a for x in xs];after=before[:-1]+[y+a]
        stats=lambda x:(max(x)-min(x),sum(v*v for v in x)-Q(sum(x)**2,len(x)),median(x),
                        frozenset(k for k,v in Counter(x).items() if v==max(Counter(x).values())))
        modes=["全距","樣本標準差","中位數","眾數"];right=[v for v,x,y in zip(modes,stats(before),stats(after)) if x!=y]
        return f"資料：{'、'.join(map(str,before))}。將最後一筆改成 {after[-1]}，哪些統計量改變？（可複選）",(right,modes),"分別比較四種統計量；樣本筆數固定，變異數變則標準差也變。",extra
    if n==17:
        d=Q(a,10); sd=r.randint(10,30)
        return rf"每筆資料乘 \({latex(d)}\) 再加 {b*10}。若新標準差為 \({latex(d*sd)}\)，求原標準差。",I(sd),"標準差只乘上倍率的絕對值。",extra
    if n==18:
        sd=r.randint(1,8)
        return f"原標準差為 {sd}。將每筆資料乘 {a} 再加 {b}，新標準差為何？",I(a*sd),"標準差只乘上倍率的絕對值。",extra
    if n in {19,20}:
        total=r.randint(4,12)*100;mean=r.randint(49,75);sd=r.randint(3,8)
        basis=f"{total} 人成績呈常態分配，平均 {mean} 分，標準差 {sd} 分。依 68–95–99.7 法則，"
        if n==19:return basis+f"介於 {mean-sd} 到 {mean+sd} 分者約幾人？",Q(total*68,100),"均值前後各一個標準差占中央約 68%。",extra
        return basis+f"低於 {mean+sd} 分者約幾人？",Q(total*84,100),"平均以下約 50%，平均到高一標準差約 34%。",extra
    raise ValueError(n)


def generate(skill,chapter,number,seed,*,shared_seed=None):
    kind=assessment_kind(chapter,number)
    if not kind:return None
    if (chapter,number) in {(1,1),(1,11)}:
        from core.b4_curriculum_variants import generate_assessment
        return generate_assessment(skill,kind,Random(seed))
    r=Random(shared_seed if shared_seed is not None and (chapter,number) in {(3,5),(3,6)} else seed)
    if chapter==3:
        method=Random(shared_seed).sample(range(4),3)[number-1] if shared_seed is not None and number<=3 else None
        stem,answer,steps,extra=count_ch3(number,r,method)
    else:stem,answer,steps=(count_ch1 if chapter==1 else count_ch2)(number,r);extra={}
    multi=False
    if isinstance(answer,tuple):
        answer,wrong=answer
        if isinstance(answer,list):options=wrong[:];multi=True
        else:options=[answer,*wrong]
    else:
        if chapter==2 and 0<answer<1:
            wrong=[answer/2,(answer+1)/2,1-answer,answer/3,Q(1,2),Q(3,4)]
        else:
            bump=I(max(1,round(abs(int(answer))/6)))
            wrong=[answer+bump*j for j in (-2,-1,1,2,3,4) if answer<0 or answer+bump*j>=0]
        options=[answer]+list(dict.fromkeys(x for x in wrong if x!=answer))[:3]
    assert len(options)==len(set(options))==4,(chapter,number)
    Random(seed).shuffle(options)
    choices=[{"label":k,"text":v if isinstance(v,str) else m(v),"value":str(v)} for k,v in zip("ABCD",options)]
    label=",".join(c["label"] for c,v in zip(choices,options) if (v in answer if multi else v==answer))
    checker="b4_reviewed_choice_set" if multi else "choice_label_checker"
    typ="multi_choice" if multi else "single_choice"
    return dict(skill_id=skill,problem_type_id=kind,generator_key=f"b4.chapter_assessment.{kind}",
                component_id=f"b4_chapter_assessment_{kind}",question_text=stem,choices=choices,
                answer=label,correct_answer=label,answer_type=typ,presentation_mode=typ,
                answer_contract=dict(answer_type=typ,checker_key=checker,equivalence_type="unordered_solution_set" if multi else "choice_label"),
                reference_solution=steps,**extra)

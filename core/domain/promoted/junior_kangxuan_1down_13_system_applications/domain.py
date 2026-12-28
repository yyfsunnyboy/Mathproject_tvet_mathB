"""Authored Kangxuan 1-down 1-3 system-of-equations application variants.

PENDING candidate: nothing here is approved or published.  Source positions are
referenced by their reviewed anchor, never by a scratch id, and no textbook
stem, figure or answer is stored.  Each parent is a seeded word-problem family:
the solution is chosen first, the stem is written from it, and the answer is
the exact solution (or an exactly decided context validity).

Orders 7, 8 and 13 depend on context: an age, a calendar date or a game score
that the algebra solves but reality rejects.  They are generated as real
contextual variants, so some seeds are valid (a number or date is the answer)
and some are invalid ("無解" / the scores were mis-recorded); the decision is
always made by a context check on the exact solution, never by an algebraic
inconsistency.
"""
from fractions import Fraction as F
from random import Random, SystemRandom
import json

DOMAIN_KEY = "junior_high.kangxuan_1down_13_system_applications"
SCOPE = ("junior_high", "數學1下", "1 二元一次聯立方程式", "1-3 應用問題")
SKILLS = ("jh_數學1下_ApplicationProblems",)
ORDERS = tuple(range(1, 14))
EXAMPLES = (1, 3, 5, 7)
ASSESSMENT = set(range(9, 14))
_STAGE = {**{i: "basic" for i in (1, 2)}, **{i: "advanced" for i in range(3, 9)}, **{i: "assessment" for i in ASSESSMENT}}
OPERATIONS = {f"junior_kx_1down_13_src{i:02}": i for i in ORDERS}
ALL_OPERATIONS = OPERATIONS
NO_SOLUTION = "無解"
DAYS_IN_MONTH = {1: 31, 2: 28, 3: 31, 4: 30, 5: 31, 6: 30, 7: 31, 8: 31, 9: 30, 10: 31, 11: 30, 12: 31}


def skill_for(order):
    return SKILLS[0] if order in ORDERS else None


def anchor(order):
    if order not in ORDERS:
        raise ValueError("unrecognized_source_position")
    if order in ASSESSMENT:
        kind, num = "exercise", order - 8
    elif order in EXAMPLES:
        kind, num = "example", EXAMPLES.index(order) + 1
    else:
        kind, num = "in_class_practice", order - sum(i <= order for i in EXAMPLES)
    return f"junior_high_math_jh_1_down_1-3_{kind}_{num:03}_{order:03}"


def stage(order):
    return _STAGE[order]


def mastery_for(order):
    # Every reviewed source parent is its own problem type; none is merged.
    return f"junior_kx_1down_13_src{order:02}"


# ------------------------------------------------------------- context checks
def age_context_valid(elder_now, younger_now, years_ago):
    """Both ages must be whole, positive, and positive again ``years_ago`` earlier."""
    return (F(elder_now).denominator == 1 and F(younger_now).denominator == 1
            and F(younger_now) > years_ago and F(elder_now) > years_ago)


def calendar_date_valid(month, day):
    month, day = F(month), F(day)
    return (month.denominator == 1 and day.denominator == 1 and 1 <= month <= 12
            and 1 <= day <= DAYS_IN_MONTH[int(month)])


def score_pair_valid(winner, loser):
    """Game scores are whole numbers that cannot be negative."""
    winner, loser = F(winner), F(loser)
    return winner.denominator == 1 and loser.denominator == 1 and winner >= 0 and loser >= 0


def _yn(valid):
    return "是" if valid else "否"


def _set(S, prompt, values, kinds, labels, choices=None, ref=None, example=None):
    S.update(prompt=prompt, values=[str(v) for v in values], kinds=list(kinds), labels=list(labels),
             choices=choices, example=example)
    if ref:
        S["ref"] = ref


# ----------------------------------------------------------------------- 1 - 6
_O1 = (("某迴轉壽司店", "小盤壽司", "大盤壽司", "盤", "小翊"), ("某動物園", "兒童票", "成人票", "張", "小安"),
       ("某飲料店", "中杯飲料", "大杯飲料", "杯", "小芸"), ("某文具店", "平裝筆記本", "精裝筆記本", "本", "小凱"))


def _o1(S, r):
    shop, A, B, u, who = r.choice(_O1)
    pa = r.choice(range(10, 61, 5))
    pb = pa + r.choice(range(10, 41, 5))
    x0, y0 = r.randint(2, 9), r.randint(2, 9)
    prompt = (f"{shop}的{A}每{u}一律 {pa} 元、{B}每{u}一律 {pb} 元。{who}只記得自己一共買了 {x0 + y0} {u}，"
              f"且花費 {pa * x0 + pb * y0} 元。試問{who}買了幾{u}{A}、幾{u}{B}？")
    _set(S, prompt, (x0, y0), ["num", "num"], [f"{A}的數量", f"{B}的數量"],
         ref=["設兩種數量分別為 x、y，由總數量與總花費列出聯立方程式，再用加減消去法或代入消去法求解。"])


_O2 = ((500, 100, "新鈔", "張"), (1000, 500, "鈔票", "張"), (100, 50, "硬幣", "枚"), (50, 10, "硬幣", "枚"),
       (1000, 100, "鈔票", "張"))


def _o2(S, r):
    hi, lo, kind, u = r.choice(_O2)
    who = r.choice(("爸爸", "媽媽", "老師", "阿姨"))
    x0, y0 = r.randint(5, 40), r.randint(5, 60)
    prompt = (f"{who}拿 {hi * x0 + lo * y0} 元去銀行，想換成 {hi} 元和 {lo} 元的{kind}共 {x0 + y0} {u}，"
              f"試問 {hi} 元和 {lo} 元的{kind}各換了幾{u}？")
    _set(S, prompt, (x0, y0), ["num", "num"], [f"{hi} 元的數量", f"{lo} 元的數量"],
         ref=["設兩種面額的數量為 x、y，由總張數與總金額列出聯立方程式。"])


_O3 = (("快餐店", "炸雞", "桶", "披薩", "個"), ("早餐店", "漢堡", "個", "奶茶", "杯"), ("麵包店", "吐司", "條", "蛋糕", "個"),
       ("書店", "筆記本", "本", "鋼筆", "枝"))


def _o3(S, r):
    shop, A, u1, B, u2 = r.choice(_O3)
    who = r.choice(("阿賢", "小傑", "阿芬", "小萱"))
    for _ in range(500):
        x0, y0 = r.randrange(20, 401, 10), r.randrange(20, 401, 10)
        if x0 == y0:
            continue
        p, q = r.sample(range(2, 6), 2)
        extra = (q - p) * (x0 - y0)
        if extra < 0:
            p, q, extra = q, p, -extra
        break
    else:
        raise ValueError("swapped_quantity_unavailable")
    prompt = (f"{who}之前在{shop}買 1 {u1}{A}與 1 {u2}{B}共要 {x0 + y0} 元。某天{who}在同家店點了 {p} {u1}{A}與 {q} {u2}{B}，"
              f"但店員將數量聽反了，送來 {q} {u1}{A}與 {p} {u2}{B}，使{who}多花了 {extra} 元。"
              f"試問 1 {u1}{A}與 1 {u2}{B}各是多少元？")
    _set(S, prompt, (x0, y0), ["num", "num"], [f"1 {u1}{A}的價錢（元）", f"1 {u2}{B}的價錢（元）"],
         ref=["設單價為 x、y，第一個條件列出 x+y，第二個條件用兩次購買的金額差列式。"])


_O4 = (("小雄", "大虎"), ("阿凱", "小美"), ("小宇", "阿哲"), ("小芸", "小琪"))


def _o4(S, r):
    first, second = r.choice(_O4)
    b = r.randint(10, 80)
    a = r.randint(b + 1, 99)
    prompt = (f"{first}和{second}做同一道兩個整數的加法運算題目，{second}誤把加號看成減號（用較大的數減去較小的數），"
              f"結果答案為 {a - b}；{first}則算出正確答案為 {a + b}。已知兩個整數皆為兩位數，試問兩個整數分別為多少？")
    _set(S, prompt, (a, b), ["num", "num"], ["較大的整數", "較小的整數"],
         ref=["設兩個整數為 x、y，正確的和與誤算的差各列一式，相加相減即可求出。"])


_O5 = (("好吃水果行", "蜜蘋果", "禮盒", "顆"), ("甜心糖果店", "巧克力", "紙盒", "顆"), ("文心書局", "鉛筆", "筆盒", "枝"),
       ("幸福蛋糕店", "小餅乾", "小袋", "片"))


def _o5(S, r):
    shop, item, box, u = r.choice(_O5)
    for _ in range(3000):
        a = r.randint(3, 9)
        b = a + r.randint(2, 4)
        left, short = r.randint(1, a - 1), r.randint(1, b - 1)
        if (left + short) % (b - a):
            continue
        boxes = (left + short) // (b - a)
        if boxes >= 3:
            break
    else:
        raise ValueError("grouping_unavailable")
    prompt = (f"{shop}買進一批{item}，老闆想用{box}分裝銷售。若每{box}裝 {a} {u}，則會剩下 {left} {u}沒有{box}裝；"
              f"若每{box}都裝滿 {b} {u}，則會不足 {short} {u}。試問這批{item}共有多少{u}？{box}共有多少個？")
    _set(S, prompt, (a * boxes + left, boxes), ["num", "num"], [f"{item}的總數（{u}）", f"{box}的數量"],
         ref=["設總數為 x、容器數為 y，兩種裝法各列一式：總數減剩下的等於每個容器的數量乘以個數，總數加不足的也是。"])


_O6 = (("康健國中拔河隊", "披薩"), ("陽光社區志工隊", "蛋糕"), ("星光合唱團", "披薩"), ("新苗國小路跑隊", "西瓜"))


def _o6(S, r):
    team, food = r.choice(_O6)
    a, b = r.sample(range(2, 9), 2)
    i, j = r.randint(2, 7), r.randint(2, 7)
    x0, y0 = a * i, b * j
    prompt = (f"{team}共有隊員 {x0 + y0} 人，下午練習後，教練買了 {i + j} 個{food}當作大家的點心，"
              f"男生每 {a} 人分食一個，女生每 {b} 人分食一個，且恰好分完。試問{team}的男生、女生隊員各有多少人？")
    _set(S, prompt, (x0, y0), ["num", "num"], ["男生人數", "女生人數"],
         ref=["設男生 x 人、女生 y 人：人數相加，以及 x÷每個的人數 加上 y÷每個的人數 等於份數。"])


# ------------------------------------------------------------------ 7: age
_AGE = (("姐姐", "小翊"), ("哥哥", "小宇"), ("阿姨", "小晴"), ("堂姐", "小琪"))
_FORMAT_AGE = "填入整數歲數；若題目的條件在現實中不可能成立，請填「無解」"
_FORMAT_DATE = "填入幾月幾日，格式為「○月○日」；若題目的條件在現實中不可能成立，請填「無解」"


def _o7(S, r):
    elder, younger = r.choice(_AGE)
    valid = bool(r.randrange(2))
    for _ in range(5000):
        k, years_later, years_ago = r.choice((2, 3, 4)), r.randint(2, 12), r.randint(1, 4)
        p, q = r.randint(2, 5), r.randint(2, 5)
        if k * p == q:
            continue
        y0 = r.randint(years_ago + 2, 14) if valid else -r.randint(1, 6)
        x0 = k * (y0 + years_later) - years_later
        extra = p * (x0 - years_ago) - q * (y0 - years_ago)
        if x0 <= 0 or y0 + years_later <= 0 or extra <= 0 or (valid and x0 > 50):
            continue
        break
    else:
        raise ValueError("age_variant_unavailable")
    # The decision is the context check on the exact solution, not the intended branch.
    assert age_context_valid(x0, y0, years_ago) == valid
    prompt = (f"{elder}跟{younger}說：「{years_later} 年後，我的年齡是你年齡的 {k} 倍；而 {years_ago} 年前，"
              f"我年齡的 {p} 倍比你年齡的 {q} 倍多 {extra} 歲」。試問{younger}現在幾歲？")
    _set(S, prompt, [y0 if valid else NO_SOLUTION], ["text"], [f"{younger}現在的年齡"],
         ref=["列出聯立方程式並解出兩人現在的年齡，再檢查：年齡必須是正整數，且過去的年齡也必須為正。解不符合題意就是無解。"],
         example=_FORMAT_AGE)


# ---------------------------------------------------------------- 8: date
def _o8(S, r):
    who = r.choice(("小翊", "小宇", "小晴", "小琪"))
    person = r.choice(("姐姐", "哥哥", "媽媽", "爸爸"))
    valid = bool(r.randrange(2))
    kind = "valid" if valid else r.choice(("month", "day", "fraction"))
    for _ in range(5000):
        a, b = r.randint(2, 5), r.randint(2, 5)
        if kind == "valid":
            month = r.randint(1, 12)
            day = r.randint(1, DAYS_IN_MONTH[month])
            if month == 2 and day > 28:
                continue
            n, c = month + day, a * month - b * day
        elif kind == "month":
            month, day = r.randint(13, 20), r.randint(1, 15)
            n, c = month + day, a * month - b * day
        elif kind == "day":
            month = r.choice((2, 4, 6, 9, 11))
            day = 30 if month == 2 and r.randrange(2) else 31
            n, c = month + day, a * month - b * day
        else:
            n, c = r.randint(15, 40), r.randint(1, 30)
            if (c + b * n) % (a + b) == 0:
                continue
            month = F(c + b * n, a + b)
            day = n - month
        if c == 0:
            continue
        break
    else:
        raise ValueError("date_variant_unavailable")
    assert calendar_date_valid(month, day) == valid
    relation = f"月分的 {a} 倍減去日期的 {b} 倍是 {c}" if c > 0 else f"日期的 {b} 倍減去月分的 {a} 倍是 {-c}"
    prompt = (f"{who}想利用{person}的生日設計一道題目：「{person}生日的月分和日期相加是 {n}，{relation}，"
              f"則{person}生日為何？」藉由{who}設計的題目，算出{person}的生日是幾月幾日？")
    _set(S, prompt, [f"{month}月{day}日" if valid else NO_SOLUTION], ["text"], [f"{person}的生日"],
         ref=["列出聯立方程式解出月分與日期，再檢查月分是 1 到 12 的整數、日期在該月份的天數內；不合理就是無解。"],
         example=_FORMAT_DATE)


# ------------------------------------------------------------------- 9 - 13
_O9 = (("麵包", "法國麵包", "巧克力蛋糕", "個", "塑膠袋"), ("早餐", "蛋餅", "豆漿", "份", "紙袋"),
       ("點心", "車輪餅", "紅茶", "份", "提袋"))


def _o9(S, r):
    shop, A, B, u, extra = r.choice(_O9)
    n1, n2 = r.sample(("小倫", "小歐", "小芸", "阿凱", "小美"), 2)
    for _ in range(2000):
        x0, y0 = r.randint(15, 90), r.randint(15, 90)
        a1, b1, a2, b2 = (r.randint(2, 12) for _ in range(4))
        if a1 * b2 - a2 * b1 == 0:
            continue
        fee = r.choice((1, 2, 3, 5))
        break
    else:
        raise ValueError("purchase_unavailable")
    prompt = (f"{n1}與{n2}相約去買{shop}，{n1}買了 {a1} {u}{A}和 {b1} {u}{B}，共付 {a1 * x0 + b1 * y0} 元；"
              f"{n2}買了 {a2} {u}{A}和 {b2} {u}{B}，再加購 1 個 {fee} 元的{extra}，共付 {a2 * x0 + b2 * y0 + fee} 元。"
              f"試問 1 {u}{A}與 1 {u}{B}各是多少元？")
    _set(S, prompt, (x0, y0), ["num", "num"], [f"1 {u}{A}的價錢（元）", f"1 {u}{B}的價錢（元）"],
         ref=["設單價為 x、y；第二位的總金額要先扣掉加購的固定費用，再列式。"])


_O10 = ("數學競賽", "作文比賽", "科學展覽", "英語演講比賽")


def _o10(S, r):
    who = r.choice(("阿晃", "小傑", "阿芳", "小琳"))
    for _ in range(5000):
        d, k, e = r.randint(3, 8), r.choice((2, 3)), r.randint(1, 3)
        y0 = r.randint(8, 25)
        s = (k - 1) * y0 - k * e - d
        if s >= 1:
            break
    else:
        raise ValueError("attendance_unavailable")
    prompt = (f"{who}班上各有男女同學若干人。已知班上的男生比女生多 {d} 人，某日有 {e} 位女同學請公假參加{r.choice(_O10)}，"
              f"此時班上的男生是女生的 {k} 倍少 {s} 人，試問{who}全班共有多少位同學？")
    _set(S, prompt, [2 * y0 + d], ["num"], ["全班人數"],
         ref=["設男生 x 人、女生 y 人；請假後女生剩 y 減去請假人數，再依「幾倍少幾人」列式。全班人數是 x+y。"])


def _o11(S, r):
    school = r.choice(("康健國中", "光明國中", "文心國中"))
    who = r.choice(("小盈", "小凱", "小芸"))
    A, B = r.choice((("乾冰汽水", "冬瓜茶"), ("珍珠奶茶", "紅茶"), ("檸檬愛玉", "仙草茶")))
    for _ in range(5000):
        a, b = r.sample(range(10, 61, 5), 2)
        x0, y0 = r.randint(10, 60), r.randint(10, 60)
        if x0 == y0:
            continue
        extra = (b - a) * (x0 - y0)
        if extra > 0:
            break
    else:
        raise ValueError("swapped_price_unavailable")
    prompt = (f"{school}今年舉辦園遊會時，{who}班上販賣{A}與{B}兩種飲料，原來預定{A}每杯 {a} 元、{B}每杯 {b} 元，"
              f"園遊會結束後共賣出 {x0 + y0} 杯飲料，統計收入時發現有人將兩種飲料的價錢貼反了，導致收入多了 {extra} 元，"
              f"試問{A}與{B}分別賣出多少杯？")
    _set(S, prompt, (x0, y0), ["num", "num"], [f"{A}賣出的杯數", f"{B}賣出的杯數"],
         ref=["設兩種飲料的杯數為 x、y；貼反價錢時收入的差等於兩種價差乘以杯數的差。"])


_O12 = (("運動會", "運動飲料", "瓶"), ("校外教學", "礦泉水", "瓶"), ("園遊會", "汽水", "罐"))


def _o12(S, r):
    event, drink, u = r.choice(_O12)
    for _ in range(5000):
        boxes, left_boxes = r.randint(4, 8), r.randint(1, 2)
        if boxes - 2 * left_boxes <= 0:
            continue
        per, left = r.randint(8, 24), r.randint(1, 9)
        short = per * (boxes - 2 * left_boxes) - 2 * left
        students = (boxes - left_boxes) * per - left
        if short >= 1 and students > 0:
            break
    else:
        raise ValueError("boxes_unavailable")
    prompt = (f"{event}時，班上一起買了 {boxes} 箱{drink}，每箱的數量相同。如果每個學生先發 1 {u}，"
              f"還剩下 {left_boxes} 箱又 {left} {u}，但如果每人再多發 1 {u}，則會不夠 {short} {u}，"
              f"試問學生共有多少人？每箱{drink}有幾{u}？")
    _set(S, prompt, (students, per), ["num", "num"], ["學生人數", f"每箱{drink}的數量"],
         ref=["設學生 x 人、每箱 y 瓶；兩種發法各用總數量與人數的關係列式。"])


_TRIOS = (("小妍", "小翊", "小安"), ("小美", "小宇", "小凱"), ("阿芸", "阿勳", "阿哲"))
_TEAMS = (("象隊", "獅隊"), ("熊隊", "鷹隊"), ("牛隊", "猴隊"))


def _o13(S, r):
    recorder, observer, checker = r.choice(_TRIOS)
    t1, t2 = r.choice(_TEAMS)
    impossible = bool(r.randrange(2))
    for _ in range(5000):
        if not impossible:
            loser0, margin = r.randint(0, 9), r.randint(1, 9)
            total = 2 * loser0 + margin
        elif r.random() < 0.7:
            total = r.randint(6, 26)
            margin = r.randint(1, total - 1)
            if (total + margin) % 2 == 0:
                continue
        else:
            total = r.randint(3, 15)
            margin = total + r.randint(1, 5)
            if (total + margin) % 2:
                continue
        break
    else:
        raise ValueError("score_variant_unavailable")
    winner, loser = F(total + margin, 2), F(total - margin, 2)
    assert (not score_pair_valid(winner, loser)) == impossible
    prompt = (f"{recorder}、{observer}和{checker}到球場看棒球比賽，觀賞完球賽後，在回家的路上討論起比賽的結果。\n"
              f"{recorder}說：「兩隊的得分加起來共 {total} 分。」\n"
              f"{observer}說：「{t1}贏了這場比賽。」\n"
              f"{checker}說：「{t1}比{t2}多 {margin} 分。」\n"
              f"已知{checker}的說法正確。棒球比賽的得分必須是不小於 0 的整數，"
              f"請問{recorder}所說的總分是否一定記錯了？")
    _set(S, prompt, [_yn(impossible)], ["choice"], [f"{recorder}是否把得分記錯"], choices=[["是", "否"]],
         ref=["設兩隊得分為 x、y，由總分與分差列出聯立方程式；棒球得分必須是不小於 0 的整數，解不符就表示記錯。"])


_BUILDERS = {1: _o1, 2: _o2, 3: _o3, 4: _o4, 5: _o5, 6: _o6, 7: _o7, 8: _o8, 9: _o9, 10: _o10, 11: _o11, 12: _o12,
             13: _o13}

# --------------------------------------------------------- part/answer contract
_KIND = {
    "num": ("rational_checker", "numeric_exact"),
    "choice": ("text_short_checker", "normalized_string"),
    "text": ("text_short_checker", "normalized_string"),
}


def _contract_part(index, kind, label, choices=None, example=None):
    checker, equivalence = _KIND[kind]
    part = dict(key=f"part_{index}", label=label, checker=checker, checker_key=checker, equivalence_type=equivalence)
    if choices:
        part.update(input_type="select", choices=list(choices))
    if example:
        part["answer_format_example"] = example
    return part


def generate(order, seed):
    if order not in ORDERS:
        raise ValueError("unrecognized_source_position")
    S = dict(kinds=[], values=[], choices=None, labels=None, ref=[], prompt="", example=None)
    _BUILDERS[order](S, Random(f"kx1down13:{order}:{seed}"))
    if not S["values"]:
        raise ValueError("unrecognized_source_position")
    return _finish(order, S)


def _finish(order, S):
    parts = [_contract_part(i, kind, label, S["choices"][i - 1] if S["choices"] else None, S["example"])
             for i, (kind, label) in enumerate(zip(S["kinds"], S["labels"]), 1)]
    if order in (7,8):
        parts[0].update(checker="contextual_value_checker",checker_key="contextual_value_checker",
                        equivalence_type="contextual_exact",context_kind="age" if order==7 else "date")
    answers = {p["key"]: v for p, v in zip(parts, S["values"])}
    stem = S["prompt"]
    return dict(question_text=stem, question=stem, correct_answer=answers, answer=answers, answer_type="multi_part",
                presentation_mode="multiple_inputs", component_id=anchor(order), problem_type_id=mastery_for(order),
                source_kind=stage(order), variation_available=True, handwriting_allowed=True,
                reference_solution=S["ref"],
                answer_contract=dict(answer_type="multi_part", checker="multi_part_answer_checker", parts=parts,
                                     presentation_mode="multiple_inputs"))


def build(*, seed, domain_operation, constraints=None):
    seed = SystemRandom().getrandbits(32) if seed is None else seed
    p = generate(OPERATIONS[domain_operation], seed)
    return {"domain_operation": domain_operation, "answer": p["correct_answer"], "givens": {"seed": seed, "source_anchor_id": p["component_id"]}}


def validate(matrix):
    try:
        return build(seed=matrix["givens"]["seed"], domain_operation=matrix["domain_operation"]) == matrix
    except (KeyError, TypeError, ValueError):
        return False


def adapt(matrix, *, domain_operation, **_):
    if matrix.get("domain_operation") != domain_operation or not validate(matrix):
        raise ValueError("wrong_operation")
    return generate(OPERATIONS[domain_operation], matrix["givens"]["seed"])


def reviewed_order(row):
    from core.junior_kangxuan_originals import entry_for_junior_reviewed_row
    if (row.source_curriculum, row.source_volume, row.source_chapter, row.source_section) != SCOPE:
        return None
    try:
        source = json.loads(row.notes or "{}")["question_anchor"]
        order = source["source_order"]
        if (source["publisher"] == "kangxuan" and source["anchor_id"] == anchor(order)
                and row.skill_id == skill_for(order) and entry_for_junior_reviewed_row(row)):
            return order
    except (KeyError, TypeError, ValueError):
        return None
    return None


def resolve_catalog(rows):
    matched = {}
    for row in rows:
        order = reviewed_order(row)
        if order is None or order in matched:
            return {}
        matched[order] = row.id
    if set(matched) != set(ORDERS):
        return {}
    return {anchor(i): dict(textbook_example_id=matched[i], source_anchor_id=anchor(i), skill_id=skill_for(i),
                            operation=f"junior_kx_1down_13_src{i:02}", mastery_type=mastery_for(i), stage=stage(i),
                            worksheet_order=i - 8 if i in ASSESSMENT else None, graded=True)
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

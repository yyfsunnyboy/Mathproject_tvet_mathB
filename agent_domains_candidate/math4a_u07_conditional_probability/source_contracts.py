"""Reviewed Math4A unit 7 conditional-probability questions, variants, answers and hints."""
from __future__ import annotations

from base64 import b64encode
from fractions import Fraction
from hashlib import sha256
import re

ORDER = [
    "ex1", "pr1", "ex2", "pr2", "ex3", "pr3", "ex4", "pr4", "ex5", "pr5",
    "ex6", "pr6", "ex7", "pr7", "ex8", "pr8", "ex9", "pr9", "ex10", "pr10",
    "ex11", "pr11", "ex12", "pr12", "ex13", "pr13", "pr14",
    "tf1", "tf2", "tf3", "tf4",
    "q1", "q2", "q3", "q4", "q5", "q6", "q7", "q8", "q9",
    "q10", "q11", "q12", "q13", "q14",
]
WORKSHEET = ORDER[27:]

FIGURE_ORIGINALS = {"pr4", "ex8", "q12"}
FIGURE_FIXED = {"pr4", "q12"}
CONCEPT_FIXED = {"pr14"}
FIXED_ORIGINAL = FIGURE_FIXED | CONCEPT_FIXED
FIGURE_REASON = (
    "題面原圖呈現的格數或球數與題幹數量一致。保留經核對的教材原題與原圖，可依審核答案評分，"
    "不把原圖套用到數量不同的變題。原圖放在可手寫的題幹層，不使用解答圖。"
)
CONCEPT_REASON = (
    "隨堂練習14 是客觀與主觀機率的概念判斷，選項文字的真假依敘述語意決定。"
    "為避免變題改變判斷語意，保留可評分的教材原題。"
)
FIXED_ORIGINAL_REASON = {key: FIGURE_REASON for key in FIGURE_FIXED}
FIXED_ORIGINAL_REASON.update({key: CONCEPT_REASON for key in CONCEPT_FIXED})

OPERATIONS = {
    "ex1": "m4a_u07_conditional_probability_from_dice_events",
    "pr1": "m4a_u07_conditional_probability_from_card_suit",
    "ex2": "m4a_u07_two_conditional_probabilities_from_counts",
    "pr2": "m4a_u07_two_conditional_probabilities_from_order_counts",
    "ex3": "m4a_u07_conditional_probability_with_complement_percentages",
    "pr3": "m4a_u07_conditional_probability_with_complement_fractions",
    "ex4": "m4a_u07_sequential_draws_without_replacement",
    "pr4": "m4a_u07_figure_sequential_prize_draws",
    "ex5": "m4a_u07_contingency_table_count_and_conditional_probability",
    "pr5": "m4a_u07_contingency_table_negative_conditional_probability",
    "ex6": "m4a_u07_independence_test_for_dice_events",
    "pr6": "m4a_u07_independence_test_for_coin_events",
    "ex7": "m4a_u07_independent_events_both_and_union",
    "pr7": "m4a_u07_independent_event_probability_from_union",
    "ex8": "m4a_u07_figure_independent_misses_and_union",
    "pr8": "m4a_u07_independent_events_both_and_exactly_one",
    "ex9": "m4a_u07_match_win_given_previous_losses",
    "pr9": "m4a_u07_match_win_from_start",
    "ex10": "m4a_u07_interrupted_match_prize_share",
    "pr10": "m4a_u07_interrupted_even_match_prize_share",
    "ex11": "m4a_u07_at_least_one_success_formula_and_threshold",
    "pr11": "m4a_u07_consecutive_success_threshold",
    "ex12": "m4a_u07_total_probability_and_bayes_machines",
    "pr12": "m4a_u07_bayes_group_multiple_choice",
    "ex13": "m4a_u07_screening_positive_probability_and_bayes",
    "pr13": "m4a_u07_screening_negative_bayes",
    "pr14": "m4a_u07_objective_and_subjective_probability_multiple_choice",
    "tf1": "m4a_u07_assessment_conditional_probability_symmetry_statement",
    "tf2": "m4a_u07_assessment_intersection_product_statement",
    "tf3": "m4a_u07_assessment_independence_and_exclusion_statement",
    "tf4": "m4a_u07_assessment_partition_probability_statement",
    "q1": "m4a_u07_assessment_conditional_probability_two_dice",
    "q2": "m4a_u07_assessment_two_conditional_probabilities_from_fractions",
    "q3": "m4a_u07_assessment_conditional_probabilities_with_complements",
    "q4": "m4a_u07_assessment_bag_transfer_probability",
    "q5": "m4a_u07_assessment_independent_events_multiple_choice",
    "q6": "m4a_u07_assessment_independent_events_three_probabilities",
    "q7": "m4a_u07_assessment_match_win_given_previous_wins",
    "q8": "m4a_u07_assessment_expected_prize_per_correct_answer",
    "q9": "m4a_u07_assessment_bayes_supplier_probability",
    "q10": "m4a_u07_assessment_mutually_exclusive_and_independent_cases",
    "q11": "m4a_u07_assessment_independent_probability_from_neither",
    "q12": "m4a_u07_assessment_figure_drawing_with_and_without_replacement",
    "q13": "m4a_u07_assessment_bayes_disease_type",
    "q14": "m4a_u07_assessment_inverse_bayes_percentage",
}

STAGES = {
    "ex1": "basic", "pr1": "basic", "ex2": "basic", "pr2": "basic",
    "ex5": "basic", "pr5": "basic",
    "ex3": "advanced", "pr3": "advanced", "ex4": "advanced", "pr4": "advanced",
    "ex6": "basic", "pr6": "basic", "ex7": "basic", "pr7": "basic",
    "ex8": "basic", "pr8": "basic",
    "ex9": "advanced", "pr9": "advanced", "ex10": "advanced", "pr10": "advanced",
    "ex11": "advanced", "pr11": "advanced",
    "ex12": "basic", "pr12": "basic", "ex13": "advanced", "pr13": "advanced",
    "pr14": "basic",
}
for _key in WORKSHEET:
    STAGES[_key] = "assessment"

CONCEPTS = {
    "ex9": "match_given_previous_score",
    "pr9": "match_from_start",
    "ex10": "interrupted_prize_division",
    "pr10": "interrupted_prize_division",
    "q7": "match_given_previous_score",
    "ex11": "at_least_one_threshold",
    "pr11": "consecutive_all_success_threshold",
    "q4": "bag_transfer",
    "q8": "expected_prize_each_correct_answer",
    "q10": "mutually_exclusive_versus_independent",
    "q12": "with_and_without_replacement",
    "q14": "inverse_percentage",
    "pr14": "objective_subjective_probability",
    "ex4": "without_replacement_and_second_draw",
}

BOUNDARY_NOTES = {
    "types": "每道來源保留自己的題型。例題4 的第二小題是第二首的總機率，與第一小題的不放回連乘分開。競賽題分成已知前面比數、開賽前獲勝與依機率分配獎金。例題11 問至少一次，隨堂練習11 問連續全中。",
    "figures": "隨堂練習4、例題8、進階題12 使用給定的教材原圖，放在可手寫的題幹層。解答中的樹狀圖與文氏圖不作為題圖。隨堂練習4 的原圖有 12 格，進階題12 的原圖有紅球 2 顆、白球 4 顆，這兩題保留原題。",
    "tables": "例題5 與隨堂練習12 保留題面原生表格。隨堂練習5 重放例題5 的同一張表。",
    "practice13": "隨堂練習13 的題面列出盛行率 5%、患病者陽性率 99%、未患病者偽陽性率 0.2%，可獨立作答。",
    "multi_choice": "隨堂練習12、隨堂練習14 與基礎題5 是多選。正確選項的次序可以調換，重複選項不接受。",
    "q4": "基礎題4 依題目的轉袋步驟計算：先從甲袋取一球放入乙袋，再從乙袋取一球放回甲袋。原題答案為 1/3。",
    "q8": "基礎題8 每答對一題都得到獎金。原題期望值為 5880，不是只有三題全對才給獎。",
    "q10": "進階題10 的互斥與獨立分成兩個欄位。原題答案為 3/10 與 3/5。",
    "q12": "進階題12 原題放回的答案為 4/27，不放回的答案為 3/5。",
    "q14": "進階題14 求 x 的值，原題 x=5。欄位表示 x％ 中的 x，所以 0.05 不正確。",
    "ex11": "例題11 分成 (1) 一般項 1-(4/5)^n 與 (2) 最小正整數 n=21。",
    "assessment": "章末依教材順序列出 18 個題位：觀念澄清1–4，再接基礎題1–9 與進階題10–14。章末題不計總分，也不計入技能掌握。重出只更換目前這一題。",
    "review": CONCEPT_REASON,
}

TF_CHOICES = [{"label": "○", "value": "○", "text": "○"}, {"label": "×", "value": "×", "text": "×"}]
YES_NO = [{"label": name, "value": name, "text": name} for name in ("是", "否")]


def frac(value):
    value = Fraction(value)
    if value.denominator == 1:
        return str(value.numerator)
    sign = "-" if value < 0 else ""
    return rf"{sign}\frac{{{abs(value.numerator)}}}{{{value.denominator}}}"


def plain(value):
    value = Fraction(value)
    if value.denominator == 1:
        return str(value.numerator)
    return f"{value.numerator}/{value.denominator}"


def pick(seed, key, options):
    offset = sum(ord(char) for char in key)
    return options[(int(seed) - 1 + offset) % len(options)]


def _part(key, label, answer, checker, **extra):
    return {"key": key, "label": label, "answer": str(answer), "checker": checker, "scored": True, **extra}


def num(key, label, value, **extra):
    if isinstance(value, Fraction):
        if not 0 <= value <= 1 and not extra.pop("unbounded", False):
            raise ValueError(f"probability outside [0, 1]: {key}={value}")
        value = frac(value)
    extra.pop("unbounded", None)
    return _part(key, label, value, "number", **extra)


def quantity(key, label, value, **extra):
    return _part(key, label, plain(Fraction(value)) if not isinstance(value, str) else value, "quantity", **extra)


def yes_no(key, label, yes):
    return _part(key, label, "是" if yes else "否", "yes_no", choices=YES_NO)


def tf_part(answer):
    return _part("truth", "○ 或 ×", answer, "true_false", choices=TF_CHOICES)


def choice(key, label, answer, options):
    values = [str(item[1]) for item in options]
    if len(values) != len(set(values)):
        raise ValueError("choice options are not distinct")
    if sum(str(item[0]) == str(answer) for item in options) != 1:
        raise ValueError("choice has no unique correct option")
    choices = [{"label": str(index), "value": str(index), "text": str(text)} for index, text in options]
    return _part(key, label, str(answer), "choice", choices=choices)


def multi(key, label, answers, options):
    answers = [str(item) for item in answers]
    if not answers or len(answers) != len(set(answers)):
        raise ValueError("multi-choice answer set is empty or duplicated")
    choices = [{"label": str(index), "value": str(index), "text": str(text)} for index, text in enumerate(options, 1)]
    return _part(key, label, ",".join(answers), "multi_choice", choices=choices)


def expression(key, label, answer, failure):
    return _part(key, label, answer, "expression", failure_base=plain(failure))


def table_tex(headers, rows):
    columns = "|" + "|".join("c" for _ in headers) + "|"
    lines = [rf"\text{{{header}}}" for header in headers]
    body = [r"\hline " + " & ".join(lines) + r" \\ \hline"]
    for row in rows:
        body.append(" & ".join(rf"\text{{{cell}}}" if isinstance(cell, str) and not str(cell).isdigit() else str(cell) for cell in row) + r" \\ \hline")
    return r"\(\begin{array}{" + columns + "}" + " ".join(body) + r" \end{array}\)"


def preference_table(a, b, c, d):
    return table_tex(
        ["（單位：人）", "喜歡影片甲的人數", "不喜歡影片甲的人數"],
        [["喜歡影片乙的人數", a, b], ["不喜歡影片乙的人數", c, d]],
    )


def group_table(rates):
    return table_tex(
        ["", "甲組", "乙組", "丙組"],
        [["計算題答對率", *[f"{rate}％" for rate in rates]]],
    )


def _png_url(raw):
    return "data:image/png;base64," + b64encode(raw).decode("ascii")


def percent(value):
    value = Fraction(value)
    shown = value * 100
    if shown.denominator == 1:
        return f"{shown.numerator}％"
    return f"{decimal(shown)}％"


def decimal(value):
    value = Fraction(value)
    text = f"{float(value):.6f}".rstrip("0").rstrip(".")
    if Fraction(text) != value:
        return plain(value)
    return text
def _contest_win(p, need_a, need_b):
    """Probability that A reaches need_a wins before B reaches need_b wins."""
    p = Fraction(p)
    if need_a <= 0:
        return Fraction(1)
    if need_b <= 0:
        return Fraction(0)
    return p * _contest_win(p, need_a - 1, need_b) + (1 - p) * _contest_win(p, need_a, need_b - 1)


def _transfer(a_red, a_white, b_white, target_white):
    """A ball moves from bag A to bag B, then a ball moves from bag B back to bag A."""
    total_a = a_red + a_white
    total_b = b_white + 1
    probability = Fraction(0)
    for moved_white, count in ((True, a_white), (False, a_red)):
        if count == 0:
            continue
        white_in_a = a_white - (1 if moved_white else 0)
        white_in_b = b_white + (1 if moved_white else 0)
        for returned_white, back in ((True, white_in_b), (False, total_b - white_in_b)):
            if back == 0:
                continue
            final_white = white_in_a + (1 if returned_white else 0)
            if final_white == target_white:
                probability += Fraction(count, total_a) * Fraction(back, total_b)
    return probability


def _without_replacement_first_red_by_a(red, white):
    total = red + white
    probability = Fraction(red, total)
    # A draws on turns 1, 3, 5, ... . Earlier draws must all be white.
    remaining_white = white
    remaining = total
    prefix = Fraction(1)
    turn = 1
    while True:
        if turn % 2 == 1 and turn > 1:
            probability += prefix * Fraction(red, remaining)
        if remaining_white == 0:
            break
        prefix *= Fraction(remaining_white, remaining)
        remaining_white -= 1
        remaining -= 1
        turn += 1
    return probability


def _smallest_at_least(base, threshold):
    n = 1
    while 1 - Fraction(base) ** n < threshold:
        n += 1
        if n > 500:
            raise ValueError("threshold not reached")
    return n


def _smallest_at_most(base, threshold):
    n = 1
    while Fraction(base) ** n > threshold:
        n += 1
        if n > 500:
            raise ValueError("threshold not reached")
    return n


def _label_parts(text, key):
    if key == "ex11" and "(1) 寫出" not in text:
        text = text.replace("寫出", "(1) 寫出", 1).replace("利用(1)", "(2) 利用(1)", 1)
    if key == "ex13" and "(1)" not in text:
        text = text.replace("從此地區", "(1) 從此地區", 1).replace("已知某人的篩檢", "(2) 已知某人的篩檢", 1)
    return text


def ex5_options(a, b, c, d):
    correct = a + c
    candidates = [a, a + b, correct, a + b + c, correct + b, a + c + d]
    options = []
    for value in candidates:
        if value not in options and (value != correct or correct not in options):
            options.append(value)
    if correct not in options:
        options.append(correct)
    # Keep four distinct options including the column total.
    chosen = [correct]
    for value in options:
        if value not in chosen and len(chosen) < 4:
            chosen.append(value)
    filler = correct + 1
    while len(chosen) < 4:
        if filler not in chosen:
            chosen.append(filler)
        filler += 1
    chosen = sorted(chosen)
    return [(index, value) for index, value in enumerate(chosen, 1)], chosen.index(correct) + 1


def _original(key, source):
    text = _label_parts(source["problem_text"], key)
    F = Fraction
    if key == "ex1":
        parts = [num("probability", "機率", F(2, 3))]
        solution = "出現質數的點數為 2、3、5。其中小於 5 的是 2、3，所求機率為 2/3。"
    elif key == "pr1":
        parts = [num("probability", "機率", F(1, 13))]
        solution = "紅心共 13 張，其中點數為 6 的有 1 張，所求機率為 1/13。"
    elif key == "ex2":
        parts = [num("first", "(1)", F(3, 7)), num("second", "(2)", F(3, 5))]
        solution = "(1) 12/28=3/7。(2) 12/20=3/5。"
    elif key == "pr2":
        parts = [num("first", "(1)", F(2, 5)), num("second", "(2)", F(2, 3))]
        solution = "(1) 12/30=2/5。(2) 12/18=2/3。"
    elif key == "ex3":
        parts = [num("first", "(1)", F(5, 9)), num("second", "(2)", F(1, 6))]
        solution = "(1) 25%/45%=5/9。(2) (30%-25%)/30%=1/6。"
    elif key == "pr3":
        parts = [num("first", "(1)", F(3, 4)), num("second", "(2)", F(1, 6))]
        solution = "(1) (1/2)/(2/3)=3/4。(2) 沒有買徽章的機率為 1/5，兩種都沒買的機率為 1/30，所求為 1/6。"
    elif key == "ex4":
        parts = [num("first", "(1)", F(5, 14)), num("second", "(2)", F(3, 8))]
        solution = "(1) (5/8)×(4/7)=5/14。(2) 第二首播到抒情歌的機率為 (5/8)×(3/7)+(3/8)×(2/7)=3/8。"
    elif key == "pr4":
        parts = [num("first", "(1)", F(5, 33)), num("second", "(2)", F(35, 132))]
        solution = "(1) (5/12)×(4/11)=5/33。(2) (5/12)×(7/11)=35/132。"
    elif key == "ex5":
        options, answer = ex5_options(76, 6, 8, 10)
        parts = [choice("count", "(1) 喜歡影片甲的人數", answer, options), num("probability", "(2)", F(19, 21))]
        solution = "(1) 喜歡影片甲的人數為 76+8=84，選 ③。(2) 76/84=19/21。"
    elif key == "pr5":
        parts = [num("probability", "機率", F(5, 8))]
        solution = "不喜歡影片甲的有 6+10=16 人，其中不喜歡影片乙的有 10 人，所求機率為 10/16=5/8。"
    elif key == "ex6":
        parts = [yes_no("first", "(1) A 與 B 是否為獨立事件", True), yes_no("second", "(2) A 與 C 是否為獨立事件", False)]
        solution = "(1) P(A∩B)=1/6=P(A)P(B)，A 與 B 獨立。(2) P(A∩C)=1/3，P(A)P(C)=1/4，A 與 C 不獨立。"
    elif key == "pr6":
        parts = [yes_no("independent", "A 與 B 是否為獨立事件", True)]
        solution = "P(A)=1/2，P(B)=1/4，P(A∩B)=1/8=P(A)P(B)，所以 A 與 B 是獨立事件。"
    elif key == "ex7":
        parts = [num("both", "(1)", F(64, 100)), num("union", "(2)", F(96, 100))]
        parts[0]["answer"] = "0.64"
        parts[1]["answer"] = "0.96"
        solution = "(1) 0.8×0.8=0.64。(2) 0.8+0.8-0.64=0.96。"
    elif key == "pr7":
        parts = [num("b", "(1) P(B)", F(1, 3)), num("conditional", "(2) P(B|A)", F(1, 3))]
        solution = "(1) 由獨立與聯集公式得 P(B)=1/3。(2) 獨立時 P(B|A)=P(B)=1/3。"
    elif key == "ex8":
        parts = [num("miss", "(1)", F(3, 5)), num("union", "(2)", F(2, 5))]
        solution = "(1) (3/4)×(4/5)=3/5。(2) 1-3/5=2/5。"
    elif key == "pr8":
        parts = [num("both", "(1)", F(2, 25)), num("one", "(2)", F(11, 25))]
        solution = "(1) 0.4×0.2=0.08=2/25。(2) 0.4×0.8+0.6×0.2=0.44=11/25。"
    elif key == "ex9":
        parts = [num("probability", "甲贏得比賽的機率", F(27, 64))]
        solution = "甲前兩盤皆敗，必須連勝後面三盤，機率為 (3/4)^3=27/64。"
    elif key == "pr9":
        parts = [num("probability", "甲贏得比賽的機率", F(20, 27))]
        solution = "甲贏得比賽的情形為連勝兩局，或前兩局各勝一局後再勝第三局，機率為 20/27。"
    elif key == "ex10":
        parts = [quantity("prize", "甲應分得的獎金（元）", 6400)]
        solution = "若繼續比賽，甲贏得比賽的機率為 8/9，乙為 1/9。甲分得 7200×8/9=6400 元。"
    elif key == "pr10":
        parts = [quantity("prize", "甲應分得的獎金（元）", 1200)]
        solution = "前兩局皆甲勝。乙必須連勝接下來兩局才能贏得比賽，機率為 1/4，甲為 3/4。甲分得 1600×3/4=1200 元。"
    elif key == "ex11":
        parts = [
            expression("formula", "(1) p_n 的一般項", r"1-\left(\frac{4}{5}\right)^{n}", F(4, 5)),
            quantity("n", "(2) 最小正整數 n", 21),
        ]
        solution = "(1) p_n=1-(4/5)^n。(2) 由 1-(4/5)^n≥99/100，最小正整數 n=21。"
    elif key == "pr11":
        parts = [quantity("n", "最小正整數 n", 6)]
        solution = "連續 n 次都擲出 6 點的機率為 (1/6)^n。由 (1/6)^n≤1/10000，最小正整數 n=6。"
    elif key == "ex12":
        parts = [num("total", "(1)", F(9, 200)), num("bayes", "(2)", F(4, 9))]
        solution = "(1) (1/3)×6%+(1/2)×4%+(1/6)×3%=9/200。(2) 不良品來自甲機器的機率為 4/9。"
    elif key == "pr12":
        parts = [multi("choices", "選出所有正確的選項", ["2", "3", "4"], [
            "計算題答對的同學，一定屬於甲組",
            "計算題答錯的同學，不可能屬於甲組",
            "從丙組的同學中任選一人，此人計算題答對的機率為0.4",
            "從計算題答對的同學中任選一人，此人屬於乙組的機率大於0.5。",
        ])]
        solution = "甲組答對率為 100%，答錯者不可能屬於甲組。丙組答對率為 0.4。答對者屬於乙組的機率為 20/39，大於 0.5。正確選項為 (2)、(3)、(4)。"
    elif key == "ex13":
        parts = [num("positive", "(1)", F(257, 5000)), num("bayes", "(2)", F(19, 514))]
        solution = "(1) 0.05×0.99+0.95×0.002=0.0514=257/5000。(2) 已知篩檢呈陽性，未患病的機率為 (0.95×0.002)/0.0514=19/514。"
    elif key == "pr13":
        parts = [num("probability", "此人確實沒有染病的機率", F(9481, 9486))]
        solution = "陰性且未患病的機率為 0.95×0.998=0.9481，陰性的機率為 0.9486，所求為 9481/9486。"
    elif key == "pr14":
        parts = [multi("choices", "選出所有正確的選項", ["1", "3", "4"], [
            "某人射擊 50 發，命中 10 發，可用 1/5 做為其命中率",
            "某人射擊 50 發，命中 10 發，表示接下來 5 發他一定會命中一發",
            "某人判斷今天有 3 成的機率會下雨，有 8 成的機率不下雨，這樣機率的判斷是不合理的",
            "某人對其投資信心滿滿，認為百分之兩百會賺錢，這樣機率的判斷是不合理的。",
        ])]
        solution = "(1) 可用相對次數 1/5 估計命中率。(2) 機率不保證接下來 5 發一定命中一發。(3) 3 成與 8 成相加不是 1，判斷不合理。(4) 機率不能超過 1，判斷不合理。正確選項為 (1)、(3)、(4)。"
    elif key == "tf1":
        parts = [tf_part("×")]
        solution = "P(A|B) 與 P(B|A) 的分母分別是 P(B) 與 P(A)，兩者不一定相等，敘述錯誤。"
    elif key == "tf2":
        parts = [tf_part("×")]
        solution = "交集機率等於兩機率相乘，需要兩事件獨立。一般情形不成立，敘述錯誤。"
    elif key == "tf3":
        parts = [tf_part("×")]
        solution = "獨立事件可以同時發生。獨立與互斥不同，敘述錯誤。"
    elif key == "tf4":
        parts = [tf_part("○")]
        solution = "分割中的兩個事件互斥且聯集為樣本空間，機率和為 1，所以 P(A₂)=2/3，敘述正確。"
    elif key == "q1":
        parts = [num("probability", "機率", F(2, 5))]
        solution = "點數和為 6 的有序對有 5 個，其中一粒出現 2 點的有 (2,4)、(4,2)，機率為 2/5。"
    elif key == "q2":
        parts = [num("first", "(1)", F(3, 8)), num("second", "(2)", F(3, 4))]
        solution = "(1) (1/40)/(1/15)=3/8。(2) (1/40)/(1/30)=3/4。"
    elif key == "q3":
        parts = [num("first", "(1)", F(1, 2)), num("second", "(2)", F(1, 6)), num("third", "(3)", F(5, 6))]
        solution = "(1) (1/4)/(1/2)=1/2。(2) (1/3-1/4)/(1/2)=1/6。(3) 1-1/6=5/6。"
    elif key == "q4":
        parts = [num("probability", "機率", _transfer(1, 1, 2, 2))]
        solution = "甲袋恰有 2 顆白球，必須先從甲袋取出紅球放入乙袋，再從乙袋取回白球。機率為 (1/2)×(2/3)=1/3。"
    elif key == "q5":
        parts = [multi("choices", "選出所有正確的選項", ["2", "4"], [
            r"P(A∩B)=5/6", r"P(B|A)=1/3", r"P(A|B)=1/3", r"P(B|A')=1/3",
        ])]
        solution = "A 與 B 獨立，P(A∩B)=1/6，P(B|A)=P(B)=1/3，P(A|B)=P(A)=1/2，P(B|A')=1/3。正確選項為 (2)、(4)。"
    elif key == "q6":
        parts = [num("both", "(1)", F(1, 5)), num("one", "(2)", F(1, 2)), num("union", "(3)", F(7, 10))]
        solution = "(1) 0.4×0.5=1/5。(2) 0.4×0.5+0.6×0.5=1/2。(3) 1-0.6×0.5=7/10。"
    elif key == "q7":
        parts = [num("probability", "甲贏得比賽的機率", F(7, 8))]
        solution = "甲已勝兩局，乙必須連勝接下來三局才會贏得比賽。甲贏得比賽的機率為 1-(1/2)^3=7/8。"
    elif key == "q8":
        parts = [quantity("expected", "獲得獎金的期望值（元）", 5880)]
        solution = "每答對一題得 5000 元。期望值為 5000×[(3/5)+(3/5)^2+(3/5)^3]=5880 元。"
    elif key == "q9":
        parts = [num("probability", "來自乙廠商的機率", F(18, 43))]
        solution = "三家進貨數量相同，所求為 (3/5)/(1/2+3/5+1/3)=18/43。"
    elif key == "q10":
        parts = [
            num("exclusive", "(1) 已知 A∩B=∅，P(B)", F(3, 10)),
            num("independent", "(2) 已知 A 與 B 為獨立事件，P(B)", F(3, 5)),
        ]
        solution = "(1) 互斥時 P(B)=0.8-0.5=3/10。(2) 獨立時 0.5+P(B)-0.5P(B)=0.8，P(B)=3/5。"
    elif key == "q11":
        parts = [num("probability", "P(B)", F(7, 12))]
        solution = "兩事件獨立，(1-1/7)(1-P(B))=5/14，所以 P(B)=7/12。"
    elif key == "q12":
        parts = [num("replacement", "(1) 放回", F(4, 27)), num("without", "(2) 不放回", F(3, 5))]
        solution = "(1) 甲在第二次取球時獲勝：前三次依序為白、白、紅，(4/6)^2×(2/6)=4/27。(2) 不放回時甲獲勝的機率為 1/3+1/5+1/15=3/5。"
    elif key == "q13":
        parts = [num("probability", "患第一類型的機率", F(6, 11))]
        solution = "治療無效時患第一類型的機率為 (0.8×0.3)/(0.8×0.3+0.2×1)=6/11。"
    elif key == "q14":
        parts = [quantity("x", "x", 5, percent_value=True)]
        solution = "由瑕疵品來自甲生產線的條件機率為 25/43，解得 x=5。"
    else:
        raise ValueError(f"unknown source {key}")
    return text, parts, solution


def _variant(key, seed):
    F = Fraction
    if key == "ex1":
        _condition_set, _target_set, answer, condition, target = pick(seed, key, [
            ({2, 4, 6}, {1, 2, 3}, F(1, 3), "偶數", "小於 4"),
            ({1, 3, 5}, {4, 5, 6}, F(1, 3), "奇數", "大於 3"),
            ({1, 2, 3, 4}, {2, 3, 5}, F(1, 2), "小於 5", "質數"),
            ({3, 4, 5, 6}, {2, 4, 6}, F(1, 2), "大於 2", "偶數"),
            ({2, 3, 5}, {1, 3, 5}, F(2, 3), "質數", "奇數"),
        ])
        text = f"擲一粒公正骰子一次。在出現點數為{condition}的條件下，求擲出點數為{target}的機率。"
        return text, [num("probability", "機率", answer)], f"在條件事件中計算符合所求事件的比例，機率為 {plain(answer)}。"
    if key == "pr1":
        suit, rank, answer = pick(seed, key, [
            ("黑桃", "A", F(1, 13)),
            ("方塊", "K", F(1, 13)),
            ("梅花", "10", F(1, 13)),
            ("紅心", "Q", F(1, 13)),
            ("黑桃", "2", F(1, 13)),
        ])
        text = f"一副撲克牌共有 \\(52\\) 張，從中隨機抽取一張。在抽到花色為{suit}的條件下，求抽到點數為 \\({rank}\\) 的機率。"
        return text, [num("probability", "機率", answer)], f"{suit}共 13 張，其中點數為 {rank} 的有 1 張，機率為 1/13。"
    if key in {"ex2", "pr2"}:
        a, b, both, names = pick(seed, key, [
            (24, 18, 6, ("會打籃球", "會打排球")),
            (36, 24, 12, ("會彈鋼琴", "會拉小提琴")),
            (40, 25, 10, ("訂購漢堡", "訂購薯條")),
            (32, 20, 8, ("參加社團甲", "參加社團乙")),
            (45, 30, 15, ("喜歡閱讀", "喜歡運動")),
        ] if key == "ex2" else [
            (24, 16, 8, ("訂購麵包", "訂購牛奶")),
            (35, 21, 7, ("選修英文", "選修日文")),
            (28, 14, 7, ("搭公車", "搭捷運")),
            (42, 28, 14, ("購買書籍", "購買文具")),
            (20, 15, 5, ("參加營隊", "參加競賽")),
        ])
        text = (f"某班的學生中，有 \\({a}\\) 人{names[0]}，有 \\({b}\\) 人{names[1]}，有 \\({both}\\) 人兩者都會。今從班上任選一學生，試回答下列問題。\n"
                f"(1)已知此學生{names[0]}，求他也{names[1]}的機率。\n(2)已知此學生{names[1]}，求他也{names[0]}的機率。")
        first, second = F(both, a), F(both, b)
        return text, [num("first", "(1)", first), num("second", "(2)", second)], f"(1) {both}/{a}={plain(first)}。(2) {both}/{b}={plain(second)}。"
    if key == "ex3":
        pa, pb, both = pick(seed, key, [
            (F(50, 100), F(40, 100), F(20, 100)),
            (F(60, 100), F(35, 100), F(15, 100)),
            (F(40, 100), F(25, 100), F(10, 100)),
            (F(55, 100), F(45, 100), F(30, 100)),
            (F(36, 100), F(24, 100), F(12, 100)),
        ])
        text = (f"醫院統計某地區成人的健康檢查資料：體重過重者占{percent(pa)}，有脂肪肝者占{percent(pb)}，兩者都有的占{percent(both)}。今任選一位成年人，試回答下列問題。\n"
                "(1)已知此人體重過重，求他也有脂肪肝的機率。\n(2)已知此人有脂肪肝，求他體重沒有過重的機率。")
        first, second = both / pa, (pb - both) / pb
        return text, [num("first", "(1)", first), num("second", "(2)", second)], f"(1) {plain(first)}。(2) {plain(second)}。"
    if key == "pr3":
        pa, pb, both = pick(seed, key, [
            (F(3, 4), F(2, 3), F(1, 2)),
            (F(4, 5), F(3, 5), F(2, 5)),
            (F(1, 2), F(3, 4), F(1, 4)),
            (F(5, 6), F(2, 3), F(1, 2)),
            (F(3, 5), F(7, 10), F(1, 2)),
        ])
        neither_b_and_a = (1 - pb) - (pa - both)
        first = both / pa
        second = neither_b_and_a / (1 - pb)
        text = (f"在訂購校慶紀念商品中，有 \\({frac(pa)}\\) 的人買馬克杯，有 \\({frac(pb)}\\) 的人買徽章，有 \\({frac(both)}\\) 的人兩種都買。今任選一人，試回答下列問題。\n"
                "(1)已知此人買馬克杯，求他也買徽章的機率。\n(2)已知此人沒有買徽章，求他也沒有買馬克杯的機率。")
        return text, [num("first", "(1)", first), num("second", "(2)", second)], f"(1) {plain(first)}。(2) {plain(second)}。"
    if key == "ex4":
        total, jazz = pick(seed, key, [(10, 6), (9, 4), (12, 7), (7, 4), (11, 5)])
        lyric = total - jazz
        first = F(jazz, total) * F(jazz - 1, total - 1)
        second = F(lyric, total)
        text = (f"某人的手機內存有歌曲共 \\({total}\\) 首，其中 \\({jazz}\\) 首為爵士樂，另外 \\({lyric}\\) 首為抒情歌。今隨機播放歌曲，播過的歌不再播放，設每首歌被播放的機率都相等，求下列各事件的機率。\n"
                "(1)第一首與第二首都播到爵士樂。\n(2)第二首播到抒情歌。")
        return text, [num("first", "(1)", first), num("second", "(2)", second)], f"(1) {plain(first)}。(2) 第二首播到抒情歌的機率等於抒情歌所占比例 {plain(second)}。"
    if key in {"ex5", "pr5"}:
        a, b, c, d = pick(seed, key, [(60, 10, 12, 18), (54, 6, 16, 24), (48, 12, 10, 30), (70, 5, 15, 10), (42, 8, 18, 32)])
        table = preference_table(a, b, c, d)
        if key == "ex5":
            options, answer = ex5_options(a, b, c, d)
            probability = F(a, a + c)
            text = (f"某影音平台分析資料庫中的 \\({a+b+c+d}\\) 位用戶，他們對甲、乙兩部影片的喜好人數統計如下表。\n{table}\n"
                    "試回答下列問題。\n(1) 選出用戶中喜歡影片甲的人數。（單選）\n"
                    + "　".join(f"{'①②③④'[index-1]} {value}" for index, value in options)
                    + "\n(2) 今任選一位用戶，已知此用戶喜歡影片甲，求他也喜歡影片乙的機率。")
            parts = [choice("count", "(1) 喜歡影片甲的人數", answer, options), num("probability", "(2)", probability)]
            return text, parts, f"(1) 喜歡影片甲的人數為 {a}+{c}={a+c}。(2) {a}/{a+c}={plain(probability)}。"
        probability = F(d, b + d)
        text = (f"某影音平台調查 {a+b+c+d} 位用戶對甲、乙兩部影片的喜好，統計如下表。\n{table}\n"
                "今任選一位用戶，已知此用戶不喜歡影片甲，求他也不喜歡影片乙的機率。")
        return text, [num("probability", "機率", probability)], f"不喜歡影片甲的有 {b+d} 人，其中不喜歡影片乙的有 {d} 人，機率為 {plain(probability)}。"
    if key == "ex6":
        case = pick(seed, key, [0, 1, 2, 3])
        definitions = [
            ("出現偶數點", {2, 4, 6}, "出現 1 點或 2 點", {1, 2}, "出現 3 點、4 點或 6 點", {3, 4, 6}),
            ("出現大於 3 的點", {4, 5, 6}, "出現偶數點", {2, 4, 6}, "出現 1 點或 6 點", {1, 6}),
            ("出現質數點", {2, 3, 5}, "出現小於 4 的點", {1, 2, 3}, "出現偶數點", {2, 4, 6}),
            ("出現奇數點", {1, 3, 5}, "出現 2 點或 5 點", {2, 5}, "出現 1 點、2 點或 4 點", {1, 2, 4}),
        ][case]
        ta, a, tb, b, tc, c = definitions
        ab = F(len(a & b), 6) == F(len(a), 6) * F(len(b), 6)
        ac = F(len(a & c), 6) == F(len(a), 6) * F(len(c), 6)
        text = (f"擲一粒公正骰子一次，考慮下列三事件：\nA：{ta}，B：{tb}，C：{tc}。\n"
                "(1)試問A與B是否為獨立事件？\n(2)試問A與C是否為獨立事件？")
        parts = [yes_no("first", "(1) A 與 B 是否為獨立事件", ab), yes_no("second", "(2) A 與 C 是否為獨立事件", ac)]
        return text, parts, "比較交集機率與兩個機率的乘積，判斷是否獨立。"
    if key == "pr6":
        case = pick(seed, key, [
            ("至少出現兩次正面", "三次都同一面", True),
            ("第一次出現正面", "第二次出現正面", True),
            ("恰好出現一次正面", "三次都同一面", False),
            ("至少出現一次正面", "三次都是反面", False),
        ])
        ta, tb, independent = case
        text = f"丟一枚均勻硬幣三次，考慮下列兩事件：\nA：{ta}，B：{tb}。\n試問A與B是否為獨立事件？"
        return text, [yes_no("independent", "A 與 B 是否為獨立事件", independent)], "列出三次擲硬幣的 8 種結果，比較 P(A∩B) 與 P(A)P(B)。"
    if key == "ex7":
        p = pick(seed, key, [F(6, 10), F(7, 10), F(5, 10), F(9, 10), F(3, 10)])
        both, union = p * p, 2 * p - p * p
        text = (f"根據統計：使用新手機後，三年內會換手機的機率為{decimal(p)}。已知甲、乙兩人同時各使用一支新手機，且兩人換手機與否為獨立事件，求下列各事件的機率。\n"
                "(1)三年內兩人都換手機。\n(2)三年內至少有一人換手機。")
        return text, [num("both", "(1)", both), num("union", "(2)", union)], f"(1) {plain(both)}。(2) {plain(union)}。"
    if key == "pr7":
        pa, pb = pick(seed, key, [(F(1, 3), F(1, 2)), (F(2, 5), F(1, 4)), (F(1, 4), F(2, 3)), (F(3, 5), F(1, 2)), (F(2, 3), F(1, 4))])
        union = pa + pb - pa * pb
        text = (f"設兩事件A與B為獨立事件，且 \\(P\\left ( {{ A }} \\right )={frac(pa)},\\ P\\left ( {{ A\\cup B }} \\right )={frac(union)}\\)。\n"
                "(1)求 \\(P\\left ( { B } \\right )\\)。 (2)求 \\(P\\left ( { B\\left | { A } \\right . } \\right )\\)。")
        return text, [num("b", "(1) P(B)", pb), num("conditional", "(2) P(B|A)", pb)], f"(1) P(B)={plain(pb)}。(2) 獨立時 P(B|A)=P(B)={plain(pb)}。"
    if key == "ex8":
        pa, pb = pick(seed, key, [(F(1, 3), F(1, 4)), (F(2, 5), F(1, 2)), (F(1, 5), F(1, 3)), (F(3, 5), F(1, 4)), (F(1, 2), F(2, 3))])
        miss = (1 - pa) * (1 - pb)
        union = 1 - miss
        text = (f"設甲、乙射擊的命中率分別為 \\({frac(pa)}\\) 與 \\({frac(pb)}\\)。已知兩人各射一發，且兩人命中與否為獨立事件，求下列各事件的機率。\n"
                "(1)兩人都沒命中。\n(2)至少有一人命中。")
        return text, [num("miss", "(1)", miss), num("union", "(2)", union)], f"(1) {plain(miss)}。(2) {plain(union)}。"
    if key == "pr8":
        pa, pb = pick(seed, key, [(F(3, 10), F(5, 10)), (F(1, 2), F(1, 4)), (F(6, 10), F(3, 10)), (F(2, 5), F(3, 5)), (F(7, 10), F(1, 5))])
        both = pa * pb
        one = pa * (1 - pb) + (1 - pa) * pb
        text = (f"設甲、乙兩人在罰球線投籃投進的機率分別為{decimal(pa)}與{decimal(pb)}。已知兩人各投一球，且兩人投進與否為獨立事件，求下列各事件的機率。\n"
                "(1)兩人都投進。\n(2)恰有一人投進。")
        return text, [num("both", "(1)", both), num("one", "(2)", one)], f"(1) {plain(both)}。(2) {plain(one)}。"
    if key == "ex9":
        p, wins, losses_needed = pick(seed, key, [
            (F(2, 3), 3, 2), (F(3, 5), 3, 2), (F(1, 2), 3, 2), (F(3, 4), 2, 1), (F(4, 5), 3, 2),
        ])
        best = 2 * wins - 1
        answer = _contest_win(p, wins, losses_needed)
        text = (f"甲、乙兩選手參加 \\({best}\\) 戰{wins}勝制（即先勝 \\({wins}\\) 盤者贏得比賽）的網球單打比賽。設甲單盤獲勝的機率為 \\({frac(p)}\\)，且每盤的比賽結果互不影響。"
                f"已知甲選手前{best - wins - losses_needed + wins if False else (2 if losses_needed == 2 else 1)}盤皆敗，且乙已勝 \\({best - wins + 1 - losses_needed}\\) 盤，求甲贏得比賽的機率。")
        b_wins = (best - wins + 1) - losses_needed
        text = (f"甲、乙兩選手參加 \\({best}\\) 戰{wins}勝制（即先勝 \\({wins}\\) 盤者贏得比賽）的網球單打比賽。設甲單盤獲勝的機率為 \\({frac(p)}\\)，且每盤的比賽結果互不影響。"
                f"已知目前甲勝 \\(0\\) 盤、乙勝 \\({b_wins}\\) 盤，求甲贏得比賽的機率。")
        return text, [num("probability", "甲贏得比賽的機率", answer)], f"依目前比數，甲還需再勝 {wins} 盤，乙還需再勝 {losses_needed} 盤。甲贏得比賽的機率為 {plain(answer)}。"
    if key == "pr9":
        p, wins = pick(seed, key, [(F(3, 5), 2), (F(3, 4), 2), (F(1, 2), 3), (F(2, 5), 2), (F(3, 5), 3)])
        best = 2 * wins - 1
        answer = _contest_win(p, wins, wins)
        text = (f"甲、乙兩選手參加 \\({best}\\) 戰{wins}勝制（即先勝 \\({wins}\\) 局者贏得比賽）的羽球單打比賽。已知甲單局獲勝的機率為 \\({frac(p)}\\)，且每局的比賽結果互不影響，求甲贏得比賽的機率。")
        return text, [num("probability", "甲贏得比賽的機率", answer)], f"從開賽前計算甲先取得 {wins} 勝的所有路徑，機率為 {plain(answer)}。"
    if key in {"ex10", "pr10"}:
        if key == "ex10":
            p, prize, a_wins, b_wins, target = pick(seed, key, [
                (F(3, 5), 9000, 2, 1, 3), (F(1, 2), 8000, 1, 2, 3), (F(3, 4), 6400, 1, 1, 3),
                (F(2, 3), 5400, 1, 0, 2), (F(3, 5), 6000, 2, 0, 3),
            ])
        else:
            p, prize, a_wins, b_wins, target = pick(seed, key, [
                (F(1, 2), 2400, 1, 1, 3), (F(1, 2), 3200, 2, 1, 3), (F(1, 2), 1200, 1, 0, 2),
                (F(1, 2), 4800, 0, 1, 3), (F(1, 2), 2000, 1, 2, 3),
            ])
        pa = _contest_win(p, target - a_wins, target - b_wins)
        share = prize * pa
        if share.denominator != 1:
            raise ValueError("prize share is not integral")
        strength = "設甲、乙兩人實力相當，且每局的比賽結果互不影響。" if key == "pr10" else f"設甲單局獲勝的機率為 \\({frac(p)}\\)，且每局的比賽結果互不影響。"
        game = "下棋" if key == "pr10" else "桌球"
        text = (f"甲、乙兩人比賽{game}（不得和局），約定先勝 \\({target}\\) 局者可得獎金 \\({prize}\\) 元。{strength}"
                f"已知當比賽進行至甲勝 \\({a_wins}\\) 局、乙勝 \\({b_wins}\\) 局時，因故中止且不再比賽，至於獎金的分配，則依若繼續比賽兩人贏得比賽的機率之比例來分配，求甲應分得多少獎金。")
        return text, [quantity("prize", "甲應分得的獎金（元）", share)], f"若繼續比賽，甲贏得比賽的機率為 {plain(pa)}，甲分得 {prize}×{plain(pa)}={plain(share)} 元。"
    if key == "ex11":
        p, threshold = pick(seed, key, [
            (F(1, 5), F(9, 10)), (F(3, 10), F(99, 100)), (F(1, 4), F(95, 100)),
            (F(1, 10), F(9, 10)), (F(2, 5), F(99, 100)),
        ])
        failure = 1 - p
        n = _smallest_at_least(failure, threshold)
        formula = rf"1-\left({frac(failure)}\right)^{{n}}"
        text = (f"某卡片手遊每次抽卡時都會抽出 \\(1\\) 張卡片，且每次抽卡皆為獨立事件。已知抽到高級卡片的機率為{decimal(p)}，令 \\(p_{{ n }}\\) 為抽n次卡片至少抽中 \\(1\\) 張高級卡片的機率。試回答以下問題。\n"
                f"(1) 寫出 \\(p_{{ n }}\\) 的一般項。\n(2) 利用(1)，求滿足 \\(p_{{ n }} \\ge {frac(threshold)}\\) 的最小正整數n。")
        parts = [expression("formula", "(1) p_n 的一般項", formula, failure), quantity("n", "(2) 最小正整數 n", n)]
        return text, parts, f"(1) p_n=1-({plain(failure)})^n。(2) 最小正整數 n={n}。"
    if key == "pr11":
        face, threshold = pick(seed, key, [
            (6, F(1, 1000)), (6, F(1, 100000)), (4, F(1, 1000)), (2, F(1, 10000)), (3, F(1, 1000)),
        ])
        base = F(1, face)
        n = _smallest_at_most(base, threshold)
        text = (f"某遊戲每次擲骰時都會隨機獲得一件裝備，且每次擲骰子皆為獨立事件。已知擲出指定點數時可獲得高等裝備一件，其機率為 \\({frac(base)}\\)，"
                f"令 \\(p_{{ n }}\\) 為連續擲n次都獲得高等裝備的機率，求滿足 \\(p_{{ n }} \\le {frac(threshold)}\\) 的最小正整數n。")
        return text, [quantity("n", "最小正整數 n", n)], f"連續 n 次都獲得高等裝備的機率為 ({plain(base)})^n，最小正整數 n={n}。"
    if key == "ex12":
        shares, defects = pick(seed, key, [
            ((F(1, 2), F(1, 3), F(1, 6)), (F(4, 100), F(6, 100), F(3, 100))),
            ((F(1, 4), F(1, 4), F(1, 2)), (F(8, 100), F(4, 100), F(2, 100))),
            ((F(2, 5), F(2, 5), F(1, 5)), (F(5, 100), F(3, 100), F(10, 100))),
            ((F(1, 5), F(3, 5), F(1, 5)), (F(10, 100), F(5, 100), F(5, 100))),
            ((F(3, 10), F(1, 2), F(1, 5)), (F(2, 100), F(4, 100), F(5, 100))),
        ])
        total = sum(s * d for s, d in zip(shares, defects))
        bayes = shares[0] * defects[0] / total
        text = (f"某工廠有甲、乙、丙三台機器，其產量分別占總產量的 \\({frac(shares[0])},\\ {frac(shares[1])},\\ {frac(shares[2])}\\)，且依過去的經驗知甲、乙、丙機器生產的產品中分別有{percent(defects[0])}, {percent(defects[1])}, {percent(defects[2])}的不良品。\n"
                "(1)任選一產品，求該產品為不良品的機率。\n(2)已知某產品為不良品，求該產品為甲機器所生產的機率。")
        return text, [num("total", "(1)", total), num("bayes", "(2)", bayes)], f"(1) {plain(total)}。(2) {plain(bayes)}。"
    if key == "pr12":
        shares, rates = pick(seed, key, [
            ((30, 50, 20), (90, 70, 30)),
            ((20, 60, 20), (100, 60, 50)),
            ((40, 40, 20), (80, 50, 20)),
            ((25, 50, 25), (100, 80, 60)),
            ((30, 40, 30), (90, 60, 40)),
        ])
        correct_mass = [F(s, 100) * F(r, 100) for s, r in zip(shares, rates)]
        wrong_a = F(shares[0], 100) * (1 - F(rates[0], 100))
        statements = [
            ("計算題答對的同學，一定屬於甲組", all(value == 0 for value in correct_mass[1:])),
            ("計算題答錯的同學，不可能屬於甲組", wrong_a == 0),
            (f"從丙組的同學中任選一人，此人計算題答對的機率為{decimal(F(rates[2], 100))}", True),
            ("從計算題答對的同學中任選一人，此人屬於乙組的機率大於0.5。", correct_mass[1] / sum(correct_mass) > F(1, 2)),
        ]
        answers = [str(index) for index, (_text, truth) in enumerate(statements, 1) if truth]
        text = (f"某校數學模擬考評分後將全校同學依總分由高到低排序：前{shares[0]}％的同學屬於甲組，後{shares[2]}％的同學屬於丙組，其餘的同學屬於乙組。進一步分析同學的答題情形，得到計算題答對率如下表。\n"
                f"{group_table(rates)}\n選出所有正確的選項。\n" + "\n".join(f"({index}){item[0]}" for index, item in enumerate(statements, 1)))
        return text, [multi("choices", "選出所有正確的選項", answers, [item[0] for item in statements])], "逐項依分組比例與答對率判斷。正確選項為 " + "、".join(f"({item})" for item in answers) + "。"
    if key in {"ex13", "pr13"}:
        prevalence, sensitivity, false_positive = pick(seed, key, [
            (F(1, 100), F(95, 100), F(1, 100)),
            (F(2, 100), F(98, 100), F(5, 1000)),
            (F(10, 100), F(90, 100), F(2, 100)),
            (F(4, 100), F(99, 100), F(1, 1000)),
            (F(8, 100), F(97, 100), F(3, 1000)),
        ])
        healthy = 1 - prevalence
        if key == "ex13":
            positive = prevalence * sensitivity + healthy * false_positive
            bayes = healthy * false_positive / positive
            text = (f"有一種檢驗某傳染病的篩檢試劑，根據統計：患此病的人經篩檢後有{percent(sensitivity)}的機率呈現陽性；未患此病的人也有{percent(false_positive)}的機率被誤檢而呈現陽性。假設某地區有{percent(prevalence)}的人罹患此病。\n"
                    "(1) 從此地區任選一人接受篩檢，求此人的篩檢結果呈現陽性的機率。\n(2) 已知某人的篩檢結果呈現陽性，求此人實際上未患病的機率。")
            return text, [num("positive", "(1)", positive), num("bayes", "(2)", bayes)], f"(1) {plain(positive)}。(2) {plain(bayes)}。"
        negative = prevalence * (1 - sensitivity) + healthy * (1 - false_positive)
        bayes = healthy * (1 - false_positive) / negative
        text = (f"某地區有 {percent(prevalence)} 的人罹患某傳染病。患病者篩檢呈陽性的機率為 {percent(sensitivity)}，未患病者被誤檢呈陽性的機率為 {percent(false_positive)}。已知某人檢驗結果呈陰性，求此人確實沒有染病的機率。")
        return text, [num("probability", "此人確實沒有染病的機率", bayes)], f"陰性且未患病的機率除以陰性的機率，得到 {plain(bayes)}。"
    if key.startswith("tf"):
        return _tf_variant(key, seed)
    return _exercise_variant(key, seed)


def _tf_variant(key, seed):
    truth = pick(seed, key + "truth", [True, False])
    if key == "tf1":
        if truth:
            statement = r"若事件A與B滿足 \(P\left ( { A } \right )=P\left ( { B } \right )>0\)，則 \(P\left ( { A\left | { B } \right . } \right )=P\left ( { B\left | { A } \right . } \right )\)。"
            solution = "兩者的分子都是 P(A∩B)，分母相等，所以兩個條件機率相等，敘述正確。"
        else:
            statement = r"若事件A與B滿足 \(P\left ( { A } \right )>0\) 且 \(P\left ( { B } \right )>0\)，且 \(P\left ( { A } \right )\ne P\left ( { B } \right )\)，則 \(P\left ( { A\left | { B } \right . } \right )=P\left ( { B\left | { A } \right . } \right )\) 必定成立。"
            solution = "分母 P(B) 與 P(A) 不同時，兩個條件機率不一定相等，敘述錯誤。"
    elif key == "tf2":
        if truth:
            statement = r"若兩事件A與B為獨立事件，則同時發生的機率 \(P\left ( { A\cap B } \right )=P\left ( { A } \right )\cdot P\left ( { B } \right )\)。"
            solution = "這是獨立事件的定義，敘述正確。"
        else:
            statement = r"對任意兩事件A與B，同時發生的機率 \(P\left ( { A\cap B } \right )=P\left ( { A } \right )\cdot P\left ( { B } \right )\)。"
            solution = "乘積公式需要獨立，任意兩事件不一定成立，敘述錯誤。"
    elif key == "tf3":
        if truth:
            statement = r"若A與B為獨立事件，且 \(P(A)>0,\ P(B)>0\)，則A與B不是互斥事件。"
            solution = "獨立使 P(A∩B)=P(A)P(B)>0，所以可同時發生，不互斥。敘述正確。"
        else:
            statement = pick(seed, key + "false", [
                r"若A與B為獨立事件，則 \(A\cap B=\varnothing\)。",
                r"若A與B為互斥事件，且 \(P(A)>0,\ P(B)>0\)，則A與B為獨立事件。",
            ])
            solution = "互斥表示不能同時發生，獨立表示交集機率等於乘積。兩者不同，敘述錯誤。"
    else:
        if truth:
            pa = pick(seed, key + "p", [Fraction(1, 4), Fraction(2, 5), Fraction(1, 5)])
            statement = rf"若 \(\left \{{ A_{{ 1 }} ,\ A_{{ 2 }} \right \}}\) 為樣本空間的一組分割，且 \(P\left ( {{ A_{{ 1 }} }} \right )={frac(pa)}\)，則 \(P\left ( {{ A_{{ 2 }} }} \right )={frac(1-pa)}\)。"
            solution = "分割的兩個事件機率和為 1，敘述正確。"
        else:
            statement = r"若 \(\left \{ A_{ 1 } ,\ A_{ 2 } \right \}\) 為樣本空間的一組分割，且 \(P\left ( { A_{ 1 } } \right )=\frac { 1 } { 3 }\)，則 \(P\left ( { A_{ 2 } } \right )=\frac { 1 } { 3 }\)。"
            solution = "分割的機率和為 1，P(A₂)=2/3，敘述錯誤。"
    return "下列敘述對的打「○」，錯的打「×」。\n" + statement, [tf_part("○" if truth else "×")], solution


def _exercise_variant(key, seed):
    F = Fraction
    if key == "q1":
        target, value = pick(seed, key, [(7, 3), (8, 2), (5, 2), (9, 4), (8, 3)])
        outcomes = [(i, j) for i in range(1, 7) for j in range(1, 7) if i + j == target]
        favorable = [pair for pair in outcomes if value in pair]
        answer = F(len(favorable), len(outcomes))
        text = f"同時擲兩粒公正骰子一次。已知這兩粒骰子的點數和為{target}，求其中一粒骰子出現 \\({value}\\) 點的機率。"
        return text, [num("probability", "機率", answer)], f"點數和為 {target} 的有序對有 {len(outcomes)} 個，其中符合條件的有 {len(favorable)} 個，機率為 {plain(answer)}。"
    if key == "q2":
        pa, pb, both = pick(seed, key, [
            (F(1, 10), F(1, 20), F(1, 40)), (F(1, 12), F(1, 18), F(1, 36)),
            (F(2, 15), F(1, 10), F(1, 30)), (F(1, 8), F(1, 12), F(1, 24)),
            (F(3, 20), F(1, 10), F(1, 20)),
        ])
        text = (f"某社區的住戶中，有 \\({frac(pa)}\\) 的住戶養狗，有 \\({frac(pb)}\\) 的住戶養貓，有 \\({frac(both)}\\) 的住戶兩種都養。今任選該社區一住戶，試回答下列問題。\n"
                "(1) 已知此住戶養狗，求該住戶也養貓的機率。\n(2) 已知此住戶養貓，求該住戶也養狗的機率。")
        return text, [num("first", "(1)", both / pa), num("second", "(2)", both / pb)], f"(1) {plain(both / pa)}。(2) {plain(both / pb)}。"
    if key == "q3":
        pa, pb, both = pick(seed, key, [
            (F(2, 5), F(1, 2), F(1, 5)), (F(3, 5), F(2, 5), F(1, 5)),
            (F(1, 3), F(1, 2), F(1, 6)), (F(3, 4), F(1, 2), F(1, 4)),
            (F(2, 3), F(1, 3), F(1, 6)),
        ])
        first = both / pa
        second = (pb - both) / (1 - pa)
        third = 1 - second
        text = (f"已知事件A與B滿足 \\(P\\left ( {{ A }} \\right )={frac(pa)},\\ P\\left ( {{ B }} \\right )={frac(pb)},\\ P\\left ( {{ A\\cap B }} \\right )={frac(both)}\\)，求下列各機率。\n"
                r"(1)\(P\left ( { B\left | { A } \right . } \right )\)。 (2)\(P\left ( { B\left | { A' } \right . } \right )\)。 (3)\(P\left ( { B'\left | { A' } \right . } \right )\)。")
        return text, [num("first", "(1)", first), num("second", "(2)", second), num("third", "(3)", third)], f"(1) {plain(first)}。(2) {plain(second)}。(3) {plain(third)}。"
    if key == "q4":
        a_red, a_white, b_white, target = pick(seed, key, [
            (2, 1, 2, 2), (1, 2, 1, 2), (2, 2, 2, 3), (1, 1, 3, 2), (3, 1, 2, 2),
        ])
        answer = _transfer(a_red, a_white, b_white, target)
        text = (f"已知甲袋內有紅球 \\({a_red}\\) 顆，白球 \\({a_white}\\) 顆；乙袋內有白球 \\({b_white}\\) 顆。今從甲袋中取出一球放入乙袋，再從乙袋中取出一球放回甲袋。"
                f"設每顆球被取到的機率都相等，求操作完後甲袋恰有 \\({target}\\) 顆白球的機率。")
        return text, [num("probability", "機率", answer)], f"依序考慮從甲袋移入乙袋的球，以及從乙袋放回甲袋的球，操作完後甲袋恰有 {target} 顆白球的機率為 {plain(answer)}。"
    if key == "q5":
        pa, pb = pick(seed, key, [(F(1, 3), F(1, 4)), (F(2, 5), F(1, 2)), (F(1, 4), F(2, 3)), (F(3, 5), F(1, 5)), (F(2, 3), F(1, 3))])
        statements = [
            (rf"\(P(A\cap B)={frac(pa + pb)}\)", pa + pb == pa * pb),
            (rf"\(P(B|A)={frac(pb)}\)", True),
            (rf"\(P(A|B)={frac(pb)}\)", pa == pb),
            (rf"\(P(B|A')={frac(pb)}\)", True),
        ]
        # Rotate the displayed equations with their truth values together; the
        # textbook's original order is retained only in the original route.
        shift = int(seed) % len(statements)
        statements = statements[shift:] + statements[:shift]
        answers = [str(i) for i, item in enumerate(statements, 1) if item[1]]
        text = (f"設A與B為獨立事件，且 \\(P\\left ( {{ A }} \\right )={frac(pa)},\\ P\\left ( {{ B }} \\right )={frac(pb)}\\)。選出所有正確的選項。\n"
                + "　".join(f"({i}){item[0]}" for i, item in enumerate(statements, 1)) + "。")
        return text, [multi("choices", "選出所有正確的選項", answers, [item[0] for item in statements])], "獨立時條件機率等於原本的機率。正確選項為 " + "、".join(f"({item})" for item in answers) + "。"
    if key == "q6":
        pa, pb = pick(seed, key, [(F(3, 10), F(6, 10)), (F(1, 2), F(2, 5)), (F(7, 10), F(1, 2)), (F(1, 5), F(4, 5)), (F(2, 5), F(3, 10))])
        both = pa * pb
        one = pa * (1 - pb) + (1 - pa) * pb
        union = pa + pb - both
        text = (f"設甲、乙兩人能解出數學問題的機率分別為{decimal(pa)}與{decimal(pb)}。已知兩人各自解同一數學問題，且兩人解出與否為獨立事件，求下列各事件的機率。\n"
                "(1) 兩人都解出。\n(2) 恰有一人解出。\n(3) 至少有一人解出。")
        return text, [num("both", "(1)", both), num("one", "(2)", one), num("union", "(3)", union)], f"(1) {plain(both)}。(2) {plain(one)}。(3) {plain(union)}。"
    if key == "q7":
        p, target, a_wins, b_wins = pick(seed, key, [
            (F(1, 2), 3, 1, 1), (F(1, 2), 3, 2, 1), (F(2, 3), 3, 2, 0),
            (F(1, 2), 2, 1, 0), (F(3, 5), 3, 1, 2),
        ])
        answer = _contest_win(p, target - a_wins, target - b_wins)
        best = 2 * target - 1
        text = (f"甲、乙兩人比賽下棋，約定 \\({best}\\) 戰{target}勝制（即先勝 \\({target}\\) 局者贏得比賽）。設甲每局獲勝的機率為 \\({frac(p)}\\)、每局比賽的結果互不影響且沒有和局。"
                f"已知目前甲勝 \\({a_wins}\\) 局、乙勝 \\({b_wins}\\) 局，求甲贏得比賽的機率。")
        return text, [num("probability", "甲贏得比賽的機率", answer)], f"依目前比數計算甲先達到 {target} 勝的機率，為 {plain(answer)}。"
    if key == "q8":
        prize, p, rounds = pick(seed, key, [
            (4000, F(1, 2), 3), (3000, F(2, 3), 3), (6000, F(1, 2), 2),
            (5000, F(2, 5), 3), (2000, F(3, 4), 3),
        ])
        expected = prize * sum(p ** k for k in range(1, rounds + 1))
        text = (f"電視台闖{['', '一', '二', '三'][rounds]}關遊戲規則如下：答對每題得獎金 \\({prize}\\) 元，並可繼續回答下一題，直到答錯或{['', '一', '二', '三'][rounds]}題皆答完為止。"
                f"已知某挑戰者答題的正確率為 \\({frac(p)}\\)，且每一題答對與否皆為獨立事件，求該挑戰者獲得獎金的期望值。")
        return text, [quantity("expected", "獲得獎金的期望值（元）", expected)], f"每答對一題都得到 {prize} 元。期望值為 {prize}×(" + "+".join(f"({plain(p)})^{k}" for k in range(1, rounds + 1)) + f")={plain(expected)} 元。"
    if key == "q9":
        rates, wanted = pick(seed, key, [
            ((F(1, 3), F(1, 2), F(1, 4)), 0),
            ((F(2, 5), F(1, 5), F(3, 5)), 2),
            ((F(1, 2), F(1, 4), F(3, 4)), 1),
            ((F(3, 5), F(2, 5), F(1, 5)), 0),
            ((F(1, 4), F(1, 2), F(1, 3)), 2),
        ])
        names = ["甲", "乙", "丙"]
        answer = rates[wanted] / sum(rates)
        text = (f"某零售店分別從甲、乙、丙三家廠商進貨相同數量的公仔，又甲、乙、丙三家廠商所提供的公仔中分別有 \\({frac(rates[0])},\\ {frac(rates[1])},\\ {frac(rates[2])}\\) 的「熊大」公仔。"
                f"今從這家零售店任選一隻「熊大」公仔，求該公仔來自{names[wanted]}廠商的機率。")
        return text, [num("probability", f"來自{names[wanted]}廠商的機率", answer)], f"所求機率為 {plain(answer)}。"
    if key == "q10":
        pa, union = pick(seed, key, [
            (F(2, 5), F(7, 10)), (F(3, 5), F(9, 10)), (F(1, 4), F(1, 2)),
            (F(2, 5), F(4, 5)), (F(3, 10), F(3, 5)),
        ])
        exclusive = union - pa
        independent = (union - pa) / (1 - pa)
        text = (f"設兩事件A與B滿足 \\(P\\left ( {{ A }} \\right )={decimal(pa)}\\) 且 \\(P\\left ( {{ A\\cup B }} \\right )={decimal(union)}\\)。\n"
                r"(1) 已知 \(A\cap B=\varnothing\)，求 \(P\left ( { B } \right )\)。" + "\n"
                r"(2) 已知A與B為獨立事件，求 \(P\left ( { B } \right )\)。")
        parts = [num("exclusive", "(1) 已知 A∩B=∅，P(B)", exclusive), num("independent", "(2) 已知 A 與 B 為獨立事件，P(B)", independent)]
        return text, parts, f"(1) 互斥時 P(B)={plain(exclusive)}。(2) 獨立時 P(B)={plain(independent)}。"
    if key == "q11":
        pa, neither = pick(seed, key, [
            (F(1, 4), F(1, 2)), (F(1, 3), F(1, 3)), (F(1, 5), F(2, 5)),
            (F(2, 5), F(3, 10)), (F(1, 6), F(1, 2)),
        ])
        pb = 1 - neither / (1 - pa)
        text = rf"已知 \(A,\ B\) 是兩獨立事件，\(P\left ( {{ A }} \right )={frac(pa)}\) 且A和B都不發生的機率是 \({frac(neither)}\)，求 \(P\left ( {{ B }} \right )\)。"
        return text, [num("probability", "P(B)", pb)], f"由 (1-P(A))(1-P(B))={plain(neither)}，得 P(B)={plain(pb)}。"
    if key == "q13":
        first, success, second_success = pick(seed, key, [
            (F(70, 100), F(60, 100), F(10, 100)),
            (F(60, 100), F(50, 100), F(0)),
            (F(75, 100), F(80, 100), F(20, 100)),
            (F(90, 100), F(60, 100), F(0)),
            (F(50, 100), F(40, 100), F(10, 100)),
        ])
        failure_first = first * (1 - success)
        failure = failure_first + (1 - first) * (1 - second_success)
        answer = failure_first / failure
        second_text = "使用藥物治療完全無效" if second_success == 0 else f"使用藥物治療的成功率為 {percent(second_success)}"
        text = (f"某疾病分為兩種類型：第一類型的患者占 {percent(first)}，使用藥物治療的成功率為 {percent(success)}；第二類型的患者占 {percent(1-first)}，{second_text}。"
                "今有一患此疾病的病人使用此藥物治療無效，求該病人患第一類型的機率。")
        return text, [num("probability", "患第一類型的機率", answer)], f"治療無效且為第一類型的機率除以治療無效的機率，得到 {plain(answer)}。"
    if key == "q14":
        shares, others, x, posterior = pick(seed, key, [
            ((F(40, 100), F(35, 100), F(25, 100)), (F(5, 100), F(2, 100)), 4, None),
            ((F(60, 100), F(25, 100), F(15, 100)), (F(3, 100), F(6, 100)), 2, None),
            ((F(50, 100), F(20, 100), F(30, 100)), (F(6, 100), F(4, 100)), 3, None),
            ((F(30, 100), F(40, 100), F(30, 100)), (F(2, 100), F(5, 100)), 6, None),
            ((F(45, 100), F(35, 100), F(20, 100)), (F(4, 100), F(1, 100)), 8, None),
        ])
        defect = shares[0] * F(x, 100) + shares[1] * others[0] + shares[2] * others[1]
        posterior = shares[0] * F(x, 100) / defect
        text = (f"某飲料公司有甲、乙、丙三條生產線，其產量分別占總產量的 {percent(shares[0])}、{percent(shares[1])}、{percent(shares[2])}，且知此三條生產線的產品中分別有 \\(x\\)％、{percent(others[0])} 與 {percent(others[1])} 的瑕疵品。"
                f"今任選一罐飲料，且在該罐飲料是瑕疵品的條件下，發現該飲料來自甲廠的機率為 \\({frac(posterior)}\\)，求 \\(x\\) 的值。")
        return text, [quantity("x", "x", x, percent_value=True)], f"由條件機率列式，解得 x={x}。"
    raise ValueError(f"no variant for {key}")


HINTS = {key: [
    "先找出題目給定的條件事件，以及在這個條件下要求的事件。",
    "用條件機率的定義，把同時發生的部分除以條件事件的部分。",
    "整理成最簡分數或等值的小數，並確認每一個小題都已作答。",
] for key in ORDER}
for key in ("ex6", "pr6", "tf2", "tf3", "q5"):
    HINTS[key] = [
        "先分別求出各事件的機率，以及事件同時發生的機率。",
        "比較同時發生的機率與各事件機率的乘積。",
        "兩者相等時事件獨立；獨立與互斥是不同的概念。",
    ]
for key in ("ex7", "ex8", "pr8", "q6"):
    HINTS[key] = [
        "確認題目說明兩個事件互相獨立。",
        "獨立事件同時發生時，可以把各自的機率相乘。",
        "至少一人或恰有一人的情形，可以分成互不重疊的情況相加，或使用補事件。",
    ]
for key in ("ex9", "pr9", "q7", "ex10", "pr10"):
    HINTS[key] = [
        "先看目前的比數，算出雙方各自還需要再贏幾局。",
        "列出比賽繼續進行時，使一方先達到獲勝局數的各種路徑。",
        "各局結果互不影響，把同一路徑上的機率相乘，再把不同路徑相加。",
    ]
for key in ("ex11", "pr11"):
    HINTS[key] = [
        "確認題目問的是至少發生一次，或是連續每一次都發生。",
        "利用每次試驗互相獨立，把補事件或連續成功的機率寫成次方。",
        "依題目的不等式找出符合條件的最小正整數。",
    ]
for key in ("ex12", "pr12", "ex13", "pr13", "q9", "q13", "q14", "tf4"):
    HINTS[key] = [
        "先把樣本空間依來源或原因分成互斥的情況。",
        "用全機率把各條路徑的機率加總，得到觀察結果的機率。",
        "已知觀察結果時，用該原因對應的路徑除以觀察結果的總機率。",
    ]
HINTS["q4"] = [
    "依題目順序，先從甲袋取一球放入乙袋。",
    "再從乙袋取一球放回甲袋，分別考慮移出與放回的球是什麼顏色。",
    "找出使甲袋最後符合題目白球數的情況，再計算這些情況的機率。",
]
HINTS["q8"] = [
    "注意規則是每答對一題就得到該題的獎金，答錯才停止。",
    "依序算出答對前一題、前兩題，直到答對前 n 題各有多少機率；n 是這個版本最多能答的題數。",
    "把各階段可得到的獎金乘上對應機率後相加。",
]
HINTS["q12"] = [
    "甲、乙依序輪流取球，先取到紅球者獲勝。",
    "放回時每次取球的機率相同；不放回時，後面取球的機率會隨剩餘的球改變。",
    "分別列出題目所問的獲勝情形，再把互不重疊的機率相加。",
]
HINTS["q10"] = [
    "第 (1) 小題使用互斥的條件，第 (2) 小題使用獨立的條件，兩欄分開計算。",
    "互斥時兩個事件不會同時發生；獨立時同時發生的機率等於各自機率的乘積。",
    "把題目給的聯集機率代入對應的關係，分別求出兩個欄位。",
]
for key in ("pr7", "q11"):
    HINTS[key] = [
        "確認題目給定的是聯集機率，或是兩個事件都不發生的機率。",
        "利用事件互相獨立，把同時發生的機率寫成各自機率的乘積。",
        "整理成含有所求機率的方程式，再解出這個機率。",
    ]
HINTS["pr14"] = [
    "區分由試驗次數估計的機率，以及個人對事件的判斷。",
    "檢查每個敘述中的機率是否介於 0 與 1 之間，以及互補事件的機率是否合理。",
    "選出所有正確的選項，不要只選其中一個。",
]


def _plain_reference(text):
    text = str(text)
    text = re.sub(r"\\left|\\right", "", text)
    text = re.sub(r"\\frac\s*\{\s*([^{}]+)\s*\}\s*\{\s*([^{}]+)\s*\}", r"\1/\2", text)
    text = text.replace(r"\(", "").replace(r"\)", "").replace(r"\ ", " ")
    return text


def _display(parts):
    values = []
    for part in parts:
        label = _plain_reference(part["label"])
        answer = _plain_reference(part["answer"])
        if part["checker"] == "multi_choice":
            answer = "、".join(f"({item})" for item in answer.split(","))
        elif part["checker"] == "choice":
            answer = f"({answer})"
        values.append(answer if label == "○ 或 ×" else f"{label}：{answer}")
    return "；".join(values)


def table_payload(text):
    match = re.search(r"\\begin\{array\}\{([^}]*)\}(.*?)\\end\{array\}", text, re.S)
    if not match:
        return None
    rows = []
    for raw in match.group(2).split(r"\\"):
        raw = raw.replace(r"\hline", "").strip()
        if not raw:
            continue
        cells = []
        for cell in raw.split("&"):
            cell = cell.strip()
            cell = re.sub(r"\\text\{([^{}]*)\}", r"\1", cell)
            cells.append(cell)
        rows.append(cells)
    if not rows:
        return None
    return {
        "type": "display_table",
        "headers": rows[0],
        "rows": rows[1:],
        "visible_table": rows,
        "blank_cells": [],
    }


def build(key, seed, *, reviewed_source, figure_loader):
    if key not in ORDER:
        raise ValueError("unknown Math4A unit 7 source")
    if reviewed_source.get("local_key", key) != key or reviewed_source.get("source_section") != "7.條件機率與貝氏定理":
        raise ValueError("Math4A unit 7 source identity changed")
    seed = 0 if seed is None else int(seed)
    if seed < 0:
        raise ValueError("seed must be nonnegative")
    original = seed == 0 or key in FIXED_ORIGINAL
    if original:
        text, parts, solution = _original(key, reviewed_source)
    else:
        text, parts, solution = _variant(key, seed)

    media = []
    for index, image in enumerate(reviewed_source.get("images") or [], 1):
        raw = figure_loader(image["file"], image["sha256"])
        if sha256(raw).hexdigest() != image["sha256"]:
            raise ValueError("Math4A unit 7 figure hash changed")
        media.append({"url": _png_url(raw), "alt": f"教材原圖 {index}", "origin": "reviewed_source",
                      "sha256": image["sha256"]})
    if media and key not in FIGURE_ORIGINALS:
        raise ValueError("Math4A unit 7 figure attached to an unexpected source")
    if key in FIGURE_ORIGINALS and len(media) != 1:
        raise ValueError("Math4A unit 7 reviewed figure missing")
    answer = {part["key"]: part["answer"] for part in parts}
    contract = {
        "answer_type": "multi_part",
        "parts": parts,
        "checker": "math4a_u07_source_contract",
        "checker_key": "math4a_u07_source_contract",
        "submission": "per_question",
    }
    if len(parts) == 1 and parts[0]["checker"] == "true_false":
        contract["answer_type"] = "single_choice"
        contract["choices"] = parts[0]["choices"]
    if len(parts) == 1 and parts[0]["checker"] == "multi_choice":
        contract["answer_type"] = "multi_choice"
        contract["choices"] = parts[0]["choices"]
    assessment = key in WORKSHEET
    question = {
        "candidate_source_key": key,
        "source_label": reviewed_source["source_label"],
        "skill_id": reviewed_source["skill_id"],
        "question_text": text,
        "answer": answer,
        "answer_contract": contract,
        "answer_type": contract["answer_type"],
        "presentation_mode": contract["answer_type"],
        "parameters": {"original": original, "seed": seed},
        "fixed_original": key in FIXED_ORIGINAL,
        "original_retention_reason": FIXED_ORIGINAL_REASON.get(key),
        "variation_available": key not in FIXED_ORIGINAL,
        "generator_mode": "original_fallback" if key in FIXED_ORIGINAL else "generated",
        "reference_solution": _plain_reference(solution),
        "reference_parts": [],
        "display_answer": _display(parts),
        "tutor_hints": list(HINTS[key]),
        "handwriting_hints": list(HINTS[key]),
        "part_hints": list(HINTS[key]),
        "handwriting_allowed": True,
        "graded": True,
        "auto_graded": True,
        "records_skill_mastery": not assessment,
        "assessment_total_score": False if assessment else None,
        "figure_media": media,
        "source_section": reviewed_source["source_section"],
        "boundary_notes": dict(BOUNDARY_NOTES),
        "concept": CONCEPTS.get(key, reviewed_source["skill_id"]),
        "chapter_assessment": assessment,
        "question_layout": "general_high_multipart",
    }
    for part in parts:
        part["display_label"] = _plain_reference(part["label"])
        part["label"] = part["display_label"]
        if part.get("choices") and part["checker"] in {"choice", "yes_no"}:
            part["input_type"] = "select"
    if contract.get("choices"):
        question["choices"] = contract["choices"]
    table = table_payload(text)
    if table:
        question["table_data"] = table
    if media:
        question["image_base64"] = media[0]["url"]
        question["visual_spec"] = {
            "kind": "image",
            "usage": "practice_scratchpad_background",
            "placement": "stem_with_handwriting",
            "handwriting_allowed": True,
            "count": len(media),
            "option_figure": False,
        }
    else:
        question["visual_spec"] = {"kind": "handwriting", "handwriting_allowed": True, "placement": "handwriting"}
    return question

"""Source-pinned Math 3A Unit 1 angle candidates; no persistent registration."""
import hashlib
import json
from fractions import Fraction
from math import pi
from pathlib import Path
from random import Random

from .domain import _frac_tex, _pi_tex, _trig
from core.checkers.exact_multi_choice import exact_choice_set_matches
from core.checkers.multi_part_answer_checker import check_multi_part_answer

SOURCES = {2100000 + n for n in (
    1343, 1344, 1345, 1346, 1348, 1349, 1350, 1351, 1352, 1355, 1356, 1357, 1358,
    1359, 1360, 1365, 1370,
)}
PIN = json.loads((Path(__file__).resolve().parents[2] /
                  "configs/general_high_math3a_u01_pilot_coverage.json").read_text(encoding="utf-8"))


def _deg_to_rad(value):
    angle = _pi_tex(Fraction(value, 180))
    return rf"{value}^\circ\cdot\frac{{\pi}}{{180^\circ}}={angle}", angle


def _rad_to_deg(coef, plain=False):
    product = coef * 180
    if not plain:
        input_tex, answer = _pi_tex(coef), _frac_tex(product)
    else:
        input_tex = _frac_tex(coef)
        answer = ("-" if product < 0 else "") + rf"\frac{{{_frac_tex(abs(product))}}}{{\pi}}"
    return rf"({input_tex})\cdot\frac{{180^\circ}}{{\pi}}={answer}^\circ", answer


def _math(expr):
    return rf"\({expr}\)"


def build(source, seed):
    """Build only for the authoritative Stage 1 row identity, owner and stem."""
    sid = source.get("id")
    if sid not in SOURCES:
        raise ValueError("Unreviewed source")
    pin = PIN["sources"][str(sid)]
    digest = hashlib.sha256(source["problem_text"].encode()).hexdigest()
    if (digest != pin["stem_sha256"] or source.get("skill_id") != pin["skill"]
            or any(source.get("source_" + k) != PIN[k] for k in ("curriculum", "volume", "chapter"))):
        raise ValueError("Source ownership or stem changed")
    rng = Random(seed)
    n = sid - 2100000
    parts = []
    solutions = []
    headline = ""

    def degree(d):
        step, answer = _deg_to_rad(d)
        tex = _math(str(d) + r'^\circ')
        parts.append((f"將 {tex} 換算為弧度。", answer, "expression_equivalence_checker"))
        solutions.append(_math(step))

    def radian(q, plain=False):
        step, answer = _rad_to_deg(q, plain)
        input_tex = _frac_tex(q) if plain else _pi_tex(q)
        suffix = "（以含 π 的精確值表示）" if plain else ""
        parts.append((f"將 {_math(input_tex)} 弧度換算為度數。{suffix}", answer,
                      "expression_equivalence_checker" if plain else "rational_checker"))
        solutions.append(_math(step))

    def select(values, answer, multi=False):
        return {
            "question_text": headline, "choices": [
                {"label": label, "text": text} for label, text in zip("ABCDE", values)],
            "answer": answer, "solution_steps": solutions,
            "presentation_mode": "multi_choice" if multi else "single_choice",
            "answer_contract": {"answer_type": "multi_choice" if multi else "single_choice",
                                "checker": "choice_label_checker",
                                "equivalence_type": "unordered_solution_set" if multi else "choice_label",
                                "order_matters": not multi},
        }

    if n in (1343, 1349):
        values = ((60, 110), (45, 130), (75, 160), (30, 100)) if n == 1343 else (
                  (80, 140), (100, 160), (50, 130), (40, 110))
        for d in rng.choice(values):
            degree(d)
    elif n == 1358:
        for d in rng.choice(((18, -150, 300), (36, -120, 330), (72, -240, 210), (54, -210, 240))):
            degree(d)
    elif n in (1344, 1350, 1359):
        pos = rng.choice((Fraction(3, 5), Fraction(2, 5), Fraction(8, 9), Fraction(5, 12)))
        if n == 1359:
            radian(rng.choice((Fraction(1, 12), Fraction(1, 10), Fraction(1, 15), Fraction(1, 18))))
            radian(-pos)
        else:
            radian(pos)
        radian(Fraction(rng.randint(2, 5)) if n != 1350 else rng.choice(
            tuple(q for q in (Fraction(5, 9), Fraction(7, 9), Fraction(5, 6)) if q != pos)), plain=n != 1350)
    elif n == 1351:
        # Stage 1 currently lacks PDF givens; this is a non-publishable sandbox
        # preview until the verified p6 table is restored and its row re-pinned.
        original = (0, 30, 45, 60, 90, 120, 135, 150, 180, 270, 360)
        variants = (original, (0, 15, 30, 45, 75, 90, 120, 135, 210, 300, 360),
                    (0, 45, 60, 90, 105, 135, 150, 180, 240, 330, 360))
        theta = variants[seed % len(variants)]
        missing_degrees = {3, 6, 9, 10}
        missing_radians = {2, 5, 7, 8, 11}
        heads = [str(i) for i in range(1, 12)]
        rows = [["度"], ["弧度"]]
        blanks = []
        for i, value in enumerate(theta, 1):
            is_deg = i in missing_degrees
            is_rad = i in missing_radians
            rad = _pi_tex(Fraction(value, 180))
            key = f"part_{len(parts) + 1}"
            rows[0].append("" if is_deg else str(value) + "°")
            rows[1].append("" if is_rad else _math(rad))
            if is_deg or is_rad:
                row_index = 0 if is_deg else 1
                blanks.append({"row":row_index,"col":i,"field_key":key,
                               "label":f"第 {i} 欄" + ("度數" if is_deg else "弧度"),
                               "input_type": "number" if is_deg else "math_expression"})
            if is_deg or is_rad:
                parts.append((f"第 {i} 欄的" + ("度數" if is_deg else "弧度"),
                              str(value) if is_deg else rad,
                              "rational_checker" if is_deg else "expression_equivalence_checker"))
                solutions.append(_math(_rad_to_deg(Fraction(value,180))[0] if is_deg else _deg_to_rad(value)[0]))
        headline = "完成下表中度與弧度的換算。"
    elif n == 1345:
        degree(-rng.choice((900, 1050, 1200, 1290, 1500, 1650)))
        radian(rng.choice((Fraction(35, 3), Fraction(50, 3), Fraction(59, 4), Fraction(71, 6))))
    elif n in (1346, 1352):
        target = rng.choice((Fraction(1, 3), Fraction(2, 5), Fraction(4, 7))) * (-1 if n == 1352 else 1)
        correct = 3 if n == 1352 else 2
        offsets = rng.sample((-3, -2, -1, 1, 2, 3), correct)
        values = [target + 2 * k for k in offsets]
        values += [target + q for q in rng.sample((Fraction(-1, 2), Fraction(2, 3), Fraction(4, 3)), 4 - correct)]
        rng.shuffle(values)
        headline = f"選出所有與 {_math(_pi_tex(target))} 弧度同界的角。（多選）"
        keys = tuple(k for k, v in zip("ABCD", values) if ((v - target) / 2).denominator == 1)
        solutions.extend("角度相減為 2π 的整數倍 ⇒ " + k for k in keys)
        return select([_math(_pi_tex(v)) + " 弧度" for v in values], keys, True)
    elif n == 1348:
        value = rng.randint(2, 5)
        theta = value * 180 / pi
        xs = sorted(rng.sample([j for j in range(60, 331, 15) if abs(j-theta)>18], 4)
                    + [round(theta / 15) * 15])
        best = min(xs, key=lambda v: abs(v - theta))
        headline = f"下列哪一個角度最接近 {value} 弧度？"
        solutions.append(f"{value} 弧度約為 {theta:.2f}°，最接近 {best}°。")
        return select([f"{v}°" for v in xs], "ABCDE"[xs.index(best)])
    elif n in (1355, 1356, 1357):
        yes = rng.choice((True, False))
        if n == 1355:
            rhs = 360 if yes else rng.choice((90, 180, 270, 720))
            formula = _math(r'2\pi') + f" 弧度等於 {rhs}°。"
            reason = "一周是 2π 弧度，也等於 360°。"
        elif n == 1356:
            lower, upper = rng.choice(((45, 60), (50, 60), (55, 65)) if yes else
                                      ((30, 50), (60, 70), (20, 55)))
            formula = f"{lower}° < 1 弧度 < {upper}°。"
            reason = "1 弧度約為 57.30°。"
        else:
            target = rng.choice((Fraction(1), Fraction(-1, 3), Fraction(2, 3)))
            other = target + rng.choice((-4, -2, 2, 4) if yes else (-3, -1, 1, 3))
            formula = f"{_math(_pi_tex(target))} 與 {_math(_pi_tex(other))} 互為同界角。"
            reason = "兩角相減必須是 2π 的整數倍。"
        headline = f"判斷下列敘述是否正確：{formula}"
        solutions.append(reason)
        return select(["○", "╳"], "A" if yes else "B")
    elif n in (1360, 1365, 1370):
        groups = {1360: ((90, 180, 270), (0, 90, 180, 270), (120, 135, 210, 240)),
                  1365: ((30, 45, 60), (120, 135, 150), (210, 225, 240)),
                  1370: ((90, 270, 450), (-30, -45, -60, -120), (30, 45, 60))}
        headline = "求下列各式的精確值。"
        for func, group in zip(("sin", "cos", "tan"), groups[n]):
            deg = rng.choice(group)
            angle = _pi_tex(Fraction(deg, 180))
            expr = "\\" + func + rf"\left({angle}\right)"
            result = _trig(func, deg)
            parts.append((_math(expr), result, "expression_equivalence_checker"))
            solutions.append(_math(expr + "=" + result))
    payload = {"question_text": (headline + "\n" if headline else "") + "\n".join(
                            f"({i}) {part[0]}" for i, part in enumerate(parts, 1)),
            "presentation_mode": "multiple_inputs",
            "answer": {f"part_{i}": part[1] for i, part in enumerate(parts, 1)},
            "answer_contract": {"answer_type": "multi_part", "checker": "multi_part_answer_checker",
                                "equivalence_type": "multi_part_answer", "order_matters": True, "parts": [
                                    {"key": f"part_{i}", "label": f"({i})", "checker": part[2]}
                                    for i, part in enumerate(parts, 1)]},
            "solution_steps": solutions}
    if n == 1351:
        payload["question_text"] = headline
        payload["table_data"] = {"type":"table_fill","headers":["單位", *heads],
                                 "rows":rows,"visible_table":rows,
                                 "blank_cells":blanks,
                                 "answer_order":[cell["field_key"] for cell in blanks]}
        payload["answer_contract"]["ui_contract"] = {"response_mode":"table_fill","inline_table_inputs":True}
    return payload


def grade(payload, submitted):
    """Use the actual native checkers without pretending to publish/register a route."""
    contract = payload["answer_contract"]
    expected = payload["answer"]
    if contract["answer_type"] == "multi_part":
        return check_multi_part_answer(submitted, expected, answer_contract=contract)["overall_correct"]
    if contract["answer_type"] == "multi_choice":
        return exact_choice_set_matches(submitted, expected, payload["choices"])
    return isinstance(submitted, str) and submitted.strip().upper() == expected

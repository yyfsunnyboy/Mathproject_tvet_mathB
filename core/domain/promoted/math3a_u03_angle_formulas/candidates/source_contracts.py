"""Source-pinned Math 3A Unit 3 candidates. No runtime registration or publication."""
from __future__ import annotations

import base64
from collections.abc import Mapping
from fractions import Fraction
from functools import lru_cache
from hashlib import sha256
import json
from pathlib import Path
from random import Random

from sympy import Rational, cos, simplify, sin, sqrt, tan

from . import checkers, domain, figures

ROOT = Path(__file__).resolve().parents[2]
SNAPSHOT = ROOT / "instance/u03_verified_source/verified-stage1.json"
SNAPSHOT_SHA256 = "d00d547c9391afacb27beb916332f4e59016137af0c083beaeaa6f087698a912"

# Figured items keep the reviewed original stem and PNG, so labels stay consistent
# with the figure. Complex illustrations are included here as well.
ORIGINAL_FIGURE = {2101431, 2101445, 2101447, 2101456, 2101459, 2101442, 2101461, 2101451, 2101428, 2101452}
YES_NO = [{"label": "A", "text": "○"}, {"label": "B", "text": "╳"}]
WORKSHEET = (
    2101437, 2101426, 2101460, 2101449, 2101438,
    2101439, 2101427, 2101440, 2101441, 2101450,
    2101442, 2101461, 2101462, 2101451,
    2101428, 2101443, 2101452, 2101453,
)

HINTS = {
    "sum": "把角拆成特殊角的和或差，或把乘積式看成和差角公式的展開。",
    "cofunction": "先用餘角關係把不同函數換成同一種函數，再套用和差角公式。",
    "quadrant": "先依象限決定另一個三角比的正負，再代入和差角公式。",
    "tan": "使用正切的和差角公式，並確認分母不為 0。",
    "line": "直線的斜率等於斜角的正切；兩直線夾角可由正切差角公式求得，並留意互補的另一個夾角。",
    "double": "依象限決定符號，再用二倍角公式。",
    "square": "把已知的和或差兩邊平方，再用平方關係與二倍角公式。",
    "geometry": "從圖中的直角三角形讀出角的三角比，再使用二倍角或半角關係。",
    "triple": "把 3θ 看成 2θ 與 θ 的和，再用和角與二倍角公式。",
    "half": "使用半角公式，並依半角所在象限決定根號前的正負。",
    "tf": "用公式或特殊角檢查敘述兩邊是否相等，並注意根號的正負。",
    "reverse": "把所求角寫成已知角的差，再用正切差角公式反求。",
    "bridge": "由圖中的直角三角形分別求兩個角的正切，再用差角公式。",
}


@lru_cache(maxsize=1)
def _fixture():
    raw = SNAPSHOT.read_bytes()
    if sha256(raw).hexdigest() != SNAPSHOT_SHA256:
        raise ValueError("Unexpected Unit 3 Stage 1 fixture")
    snap = json.loads(raw)
    if (snap["curriculum"], snap["volume"], snap["chapter"]) != ("general", "數學3A", "單元3 三角的和差角公式"):
        raise ValueError("Unit 3 source scope changed")
    return {row["id"]: row for row in snap["rows"]}


class _Rows(Mapping):
    def __getitem__(self, key):
        return _fixture()[key]

    def __iter__(self):
        return iter(_fixture())

    def __len__(self):
        return len(_fixture())


ROWS = _Rows()


def _row(source):
    sid = source["id"] if isinstance(source, dict) else int(source)
    row = ROWS[sid]
    if isinstance(source, dict):
        for key in ("problem_text", "skill_id", "source_label", "linked_example", "source_description"):
            if key in source and source.get(key) != row[key]:
                raise ValueError("Unit 3 source identity changed")
    return row


def T(value):
    return domain.tex(value)


def frac(n, d):
    return domain.fraction_tex(Fraction(n, d))


def deg(n):
    return rf"{n}{{}}^{{\circ}}"


def _parts(stem, parts, steps):
    answer = {key: value for key, _, value, _ in parts}
    return {
        "question_text": stem,
        "answer": answer,
        "presentation_mode": "multiple_inputs",
        "answer_type": "multi_part",
        "answer_contract": {
            "answer_type": "multi_part",
            "checker": "multi_part_answer_checker",
            "equivalence_type": "multi_part_answer",
            "order_matters": True,
            "suppress_answer_format_example": True,
            "parts": [
                {"key": key, "label": label, "display_label": label, "checker": checker, "expected_answer": value}
                for key, label, value, checker in parts
            ],
        },
        "explanation_steps": steps,
        "reference_solution": steps,
    }


def _short(stem, answer, steps, checker="expression_equivalence_checker"):
    return {
        "question_text": stem,
        "answer": answer,
        "presentation_mode": "short_answer",
        "answer_type": "short_answer",
        "answer_contract": {
            "answer_type": "short_answer",
            "checker": checker,
            "suppress_answer_format_example": True,
        },
        "explanation_steps": steps,
        "reference_solution": steps,
    }


def _choice(stem, choices, answer, steps, multi=False):
    labels = "ABCDE"
    packed = choices if choices and isinstance(choices[0], dict) else [
        {"label": labels[i], "text": text} for i, text in enumerate(choices)
    ]
    kind = "multi_choice" if multi else "single_choice"
    return {
        "question_text": stem,
        "choices": packed,
        "answer": answer,
        "presentation_mode": kind,
        "answer_type": kind,
        "answer_contract": {
            "answer_type": kind,
            "checker": "choice_label_checker",
            "equivalence_type": "unordered_solution_set" if multi else "choice_label",
            "suppress_answer_format_example": True,
        },
        "explanation_steps": steps,
        "reference_solution": steps,
    }


def _pick(rng, seed, options, original):
    if not seed:
        return original
    choices = [item for item in options if item != original] or list(options)
    return rng.choice(choices)


def _image(row):
    if not row["images"]:
        return None
    asset = row["images"][0]
    load_figure = row.get("_verified_image_loader")
    if load_figure is not None:
        raw = load_figure(row["id"], 0, asset["sha256"])
        if not raw.startswith(b"\x89PNG\r\n\x1a\n") or sha256(raw).hexdigest() != asset["sha256"]:
            raise ValueError("Unit 3 reviewed image bytes changed")
        return "data:image/png;base64," + base64.b64encode(raw).decode("ascii")
    return figures.load_snapshot(asset["file"], asset["sha256"])


def _finish(q, row, seed, hint, *, image=None, original=False, keyboard=None):
    original = original or row["id"] in ORIGINAL_FIGURE
    q.update(
        textbook_example_id=row["id"],
        component_id=f"src_{row['id']}",
        skill_id=row["skill_id"],
        source_label=row["source_label"],
        linked_example=row["linked_example"],
        source_order=row["source_order"],
        anchor_id=row["anchor_id"],
        seed=seed,
        graded=True,
        correct_answer=q["answer"],
        source_kind="gencode_candidate",
        generator_mode="original_fallback" if original else "variant",
        tutor_hints=[HINTS[hint]],
        tutor_policy="hint_only_no_answer",
    )
    q.setdefault("figure_facts", {})
    if image:
        q["image_base64"] = image
        q["requires_handwriting"] = True
        placement = "stem" if q["answer_contract"]["answer_type"] in {"single_choice", "multi_choice"} or any(
            part.get("checker") == "choice_label_checker" for part in q["answer_contract"].get("parts", [])
        ) else "stem_with_handwriting"
        q["visual_spec"] = {
            "kind": "image",
            "usage": "practice_scratchpad_background",
            "placement": placement,
            "handwriting_allowed": True,
        }
        q["figure_placement"] = placement
    if original:
        q["fixed_textbook_practice"] = "graded"
        q["original_exception"] = "配圖題保留教材原題、原圖與原解法，使圖上標記與題幹一致；客觀答案仍判分。"
    kind = q["answer_contract"]["answer_type"]
    if keyboard is None:
        if kind in {"single_choice", "multi_choice"} and not q["answer_contract"].get("parts"):
            keyboard = []
        else:
            keyboard = ["angle", "nth_root"]
            if q["answer_contract"].get("checker") == "angle_set_checker" or any(
                p.get("checker") == "angle_set_checker" for p in q["answer_contract"].get("parts", [])
            ):
                keyboard.append("set_braces")
    q["keyboard_groups"] = keyboard
    q["keyboard_first_page"] = list(keyboard)
    if row["id"] in WORKSHEET:
        position = WORKSHEET.index(row["id"]) + 1
        q["chapter_position"] = position
        q["chapter_total"] = 18
        q["chapter_header"] = f"第 {position} 題／共 18 題"
        q["records_skill_mastery"] = False
        q["shows_total_score"] = False
    return q


def _two(stem, a, b, steps):
    return _parts(stem, [
        ("p1", "(1)", a, "expression_equivalence_checker"),
        ("p2", "(2)", b, "expression_equivalence_checker"),
    ], steps)


def build(source, seed):
    return _build_row(_row(source), seed)


def validate_verified_row(source, *, pin, anchor):
    """Validate exact DB-owned material against the reviewed import pins."""
    parts = ("id", "source_description", "problem_type")
    if (
        type(source.get("id")) is not int
        or any(source.get(key) != pin.get(key) for key in parts)
        or source.get("skill_id") != pin["skill"]
        or anchor.get("anchor_id") != pin["anchor_id"]
        or anchor.get("source_order") != pin["source_order"]
        or not isinstance(source.get("problem_text"), str)
        or sha256(source["problem_text"].encode("utf8")).hexdigest() != pin["stem_sha256"]
        or sha256((source.get("detailed_solution") or "").encode("utf8")).hexdigest() != pin["solution_sha256"]
    ):
        raise ValueError("Unit 3 source identity changed")


def build_verified_row(source, seed, *, pin, anchor, load_figure):
    """Build from verified server DB fields without reading a local fixture."""
    validate_verified_row(source, pin=pin, anchor=anchor)
    digests = pin["figure_sha256"]
    if digests and not callable(load_figure):
        raise ValueError("Unit 3 reviewed figure loader unavailable")
    row = dict(source, source_label=pin["source_label"], linked_example=pin["linked_example"],
               source_order=pin["source_order"], anchor_id=pin["anchor_id"],
               images=[{"sha256": digest} for digest in digests], _verified_image_loader=load_figure)
    return _build_row(row, seed)


def _build_row(row, seed):
    seed = 0 if seed is None else int(seed)
    if row["id"] in ORIGINAL_FIGURE and row["id"] != 2101428:
        seed = 0
    q = BUILDERS[row["id"]](row, Random(seed), seed)
    for key in ("question_text",):
        q[key] = q[key].replace("BAR{", r"\overline{")
    if q.get("choices"):
        for choice in q["choices"]:
            if isinstance(choice, dict):
                choice["text"] = choice["text"].replace("BAR{", r"\overline{")
    q["explanation_steps"] = [step.replace("BAR{", r"\overline{") for step in q["explanation_steps"]]
    q["reference_solution"] = q["explanation_steps"]
    return q


# ---------- sine and cosine sum/difference ----------

def ex1(row, rng, seed):
    if not seed:
        stem = row["problem_text"]
        a, b = r"\frac{\sqrt{6}+\sqrt{2}}{4}", r"\frac{1}{2}"
    else:
        angle, left = _pick(rng, seed, [(75, 23), (105, 17), (15, 11)], (75, 23))
        stem = rf"求下列各式的值：" + "\n" + rf"(1)\(\sin {deg(angle)}\)。" + "\n" + rf"(2)\(\cos {deg(left)}\cos {deg(60-left)}-\sin {deg(left)}\sin {deg(60-left)}\)。"
        a, b = T(domain.exact_sin_deg(angle)), T(domain.exact_cos_deg(60))
    q = _two(stem, a, b, ["(1) 拆成特殊角的和，使用正弦和角公式。", "(2) 原式等於兩角和的餘弦。"])
    q["figure_facts"] = {"answers": [a, b]}
    return _finish(q, row, seed, "sum")


def pr1(row, rng, seed):
    if not seed:
        stem, a, b = row["problem_text"], r"\frac{\sqrt{6}-\sqrt{2}}{4}", r"\frac{\sqrt{3}}{2}"
    else:
        angle, left = _pick(rng, seed, [(75, 5), (15, 10), (105, 20)], (75, 5))
        stem = rf"求下列各式的值：" + "\n" + rf"(1)\(\cos {deg(angle)}\)。" + "\n" + rf"(2)\(\sin {deg(left)}\cos {deg(60-left)}+\cos {deg(left)}\sin {deg(60-left)}\)。"
        a, b = T(domain.exact_cos_deg(angle)), T(domain.exact_sin_deg(60))
    q = _two(stem, a, b, ["(1) 拆成特殊角的和，使用餘弦和角公式。", "(2) 原式等於兩角和的正弦。"])
    return _finish(q, row, seed, "sum")


def ex2(row, rng, seed):
    if not seed:
        stem, a, b = row["problem_text"], r"\frac{\sqrt{6}-\sqrt{2}}{4}", r"\frac{\sqrt{3}}{2}"
    else:
        angle, big = _pick(rng, seed, [(15, 70), (75, 80), (105, 75)], (15, 70))
        small = big - 30
        stem = rf"求下列各式的值：" + "\n" + rf"(1)\(\sin {deg(angle)}\)。" + "\n" + rf"(2)\(\cos {deg(big)}\cos {deg(small)}+\sin {deg(big)}\sin {deg(small)}\)。"
        a, b = T(domain.exact_sin_deg(angle)), T(domain.exact_cos_deg(big - small))
    q = _two(stem, a, b, ["(1) 拆成特殊角的差，使用正弦差角公式。", "(2) 原式等於兩角差的餘弦。"])
    return _finish(q, row, seed, "sum")


def pr2(row, rng, seed):
    if not seed:
        stem, a, b = row["problem_text"], r"\frac{\sqrt{6}+\sqrt{2}}{4}", r"\frac{\sqrt{3}}{2}"
    else:
        angle, big = _pick(rng, seed, [(15, 80), (75, 75), (105, 50)], (15, 80))
        small = big - 60
        stem = rf"求下列各式的值：" + "\n" + rf"(1)\(\cos {deg(angle)}\)。 (2)\(\sin {deg(big)}\cos {deg(small)}-\cos {deg(big)}\sin {deg(small)}\)。"
        a, b = T(domain.exact_cos_deg(angle)), T(domain.exact_sin_deg(big - small))
    q = _two(stem, a, b, ["(1) 拆成特殊角的差，使用餘弦差角公式。", "(2) 原式等於兩角差的正弦。"])
    return _finish(q, row, seed, "sum")


def ex3(row, rng, seed):
    if not seed:
        stem, a, b = row["problem_text"], r"\frac{1}{2}", r"\frac{1}{2}"
    else:
        x, sum_cos, y, sum_sin = _pick(rng, seed, [(48, 60, 67, 150),
                                                  (18, 45, 58, 135),
                                                  (11, 30, 51, 120)],
                                      (48, 60, 67, 150))
        u, v = sum_cos - x, sum_sin - y
        stem = (r"求下列各式的值：" + "\n"
                + rf"(1)\(\cos {deg(x)}\cos {deg(u)}-\cos {deg(90-x)}\cos {deg(90-u)}\)。" + "\n"
                + rf"(2)\(\sin {deg(y)}\cos {deg(v)}+\sin {deg(90-y)}\cos {deg(90-v)}\)。")
        a = T(domain.exact_cos_deg(sum_cos))
        b = T(domain.exact_sin_deg(sum_sin))
    q = _two(stem, a, b, ["利用餘角關係改寫，再用和角公式。"])
    return _finish(q, row, seed, "cofunction")


def pr3(row, rng, seed):
    if not seed:
        stem, a, b = row["problem_text"], r"\frac{\sqrt{3}}{2}", r"\frac{\sqrt{3}}{2}"
    else:
        x, diff, left, right = _pick(rng, seed, [(40, 30, 200, 10),
                                                 (20, 45, 200, 25),
                                                 (15, 60, 200, 40)],
                                     (40, 30, 200, 10))
        stem = (r"求下列各式的值：" + "\n"
                + rf"(1)\(\cos {deg(x)}\cos {deg(x+diff)}+\sin {deg(x)}\cos {deg(90-x-diff)}\)。" + "\n"
                + rf"(2)\(\sin {deg(left)}\sin {deg(right)}-\cos {deg(left)}\sin {deg(90-right)}\)。")
        a = T(domain.exact_cos_deg(diff))
        b = T(-domain.exact_cos_deg(left + right))
    q = _two(stem, a, b, ["利用餘角關係改寫後，套用餘弦差角或和角公式。"])
    return _finish(q, row, seed, "cofunction")


TRIPLES = [(3, 4, 5), (5, 12, 13), (8, 15, 17), (7, 24, 25)]


def _quad_pair(rng, seed, original):
    if not seed:
        return original
    options = [
        ((3, 4, 5), (5, 12, 13), 1, 2),
        ((5, 12, 13), (3, 4, 5), 1, 2),
        ((8, 15, 17), (7, 24, 25), 1, 2),
        ((7, 24, 25), (5, 12, 13), 1, 2),
    ]
    return _pick(rng, seed, options, original)


def ex4(row, rng, seed):
    ta, tb, qa, qb = _quad_pair(rng, seed, ((3, 4, 5), (5, 12, 13), 1, 2))
    cos_a = Rational(ta[0], ta[2])
    sin_b = Rational(tb[1], tb[2])
    sin_a = domain.missing_ratio(cos_a, "cos", qa)
    cos_b = domain.missing_ratio(sin_b, "sin", qb)
    s = domain.sin_sum(sin_a, cos_a, sin_b, cos_b)
    c = domain.cos_sum(sin_a, cos_a, sin_b, cos_b)
    if not seed:
        stem = row["problem_text"]
    else:
        stem = (rf"已知 \(0<\alpha<\frac{{\pi}}{{2}},\ \frac{{\pi}}{{2}}<\beta<\pi\)，且 "
                rf"\(\cos\alpha={T(cos_a)},\ \sin\beta={T(sin_b)}\)，求下列各式的值：" + "\n"
                + r"(1)\(\sin\left(\alpha+\beta\right)\)。 (2)\(\cos\left(\alpha+\beta\right)\)。")
    q = _two(stem, T(s), T(c), [
        rf"由第一象限得 \(\sin\alpha={T(sin_a)}\)，由第二象限得 \(\cos\beta={T(cos_b)}\)。",
        "代入正弦與餘弦的和角公式。",
    ])
    q["figure_facts"] = {"quadrants": [qa, qb], "sin_alpha": T(sin_a), "cos_beta": T(cos_b)}
    return _finish(q, row, seed, "quadrant")


def pr4(row, rng, seed):
    if not seed:
        sa, cb = Rational(-3, 5), Rational(2, 3)
        stem = row["problem_text"]
    else:
        sa, cb = _pick(rng, seed, [(Rational(-3, 5), Rational(2, 3)), (Rational(-5, 13), Rational(3, 5)),
                                   (Rational(-12, 13), Rational(4, 5))], (Rational(-3, 5), Rational(2, 3)))
        stem = (rf"已知 \(\alpha\) 為第三象限角，\(\beta\) 為第四象限角，且 "
                rf"\(\sin\alpha={T(sa)},\ \cos\beta={T(cb)}\)，求下列各式的值：" + "\n"
                + r"(1)\(\sin\left(\alpha-\beta\right)\)。 (2)\(\cos\left(\alpha-\beta\right)\)。")
    ca = domain.missing_ratio(sa, "sin", 3)
    sb = domain.missing_ratio(cb, "cos", 4)
    s = domain.sin_diff(sa, ca, sb, cb)
    c = domain.cos_diff(sa, ca, sb, cb)
    q = _two(stem, T(s), T(c), [
        rf"第三象限 \(\cos\alpha={T(ca)}\)，第四象限 \(\sin\beta={T(sb)}\)。",
        "代入正弦與餘弦的差角公式。",
    ])
    q["figure_facts"] = {"quadrants": [3, 4]}
    return _finish(q, row, seed, "quadrant")


# ---------- tangent ----------

def ex5(row, rng, seed):
    if not seed:
        stem, a, b = row["problem_text"], r"2+\sqrt{3}", r"\sqrt{3}"
    else:
        angle, big, small = _pick(rng, seed, [(75, 72, 12), (15, 80, 50), (105, 70, 25)], (75, 72, 12))
        # difference result must have defined tangent
        if (big - small) % 180 == 90:
            raise ValueError("undefined tangent")
        stem = (rf"求下列各式的值：" + "\n" + rf"(1)\(\tan {deg(angle)}\)。" + "\n"
                + rf"(2)\(\frac{{\tan {deg(big)}-\tan {deg(small)}}}{{1+\tan {deg(big)}\tan {deg(small)}}}\)。")
        a, b = T(domain.exact_tan_deg(angle)), T(domain.exact_tan_deg(big - small))
    q = _two(stem, a, b, ["使用正切的和角或差角公式，分母不為 0。"])
    return _finish(q, row, seed, "tan")


def pr5(row, rng, seed):
    ta, angle = _pick(rng, seed, [(Rational(1, 2), 45), (Rational(1, 3), 30),
                                  (Rational(2, 3), 60)], (Rational(1, 2), 45))
    target = domain.exact_tan_deg(angle)
    tb = simplify((target - ta) / (1 + target * ta))
    if not seed:
        stem = row["problem_text"]
    else:
        stem = (rf"已知 \(\alpha,\ \beta\) 為銳角，且 \(\tan\alpha={T(ta)},\ \tan\beta={T(tb)}\)，求" + "\n"
                + r"(1)\(\tan\left(\alpha+\beta\right)\) 的值。" + "\n" + r"(2)\(\alpha+\beta\) 的度數。")
    value = domain.tan_sum(ta, tb)
    q = _two(stem, T(value), str(angle), [
        r"先用正切和角公式。由題給兩個正切值可算出 \(1-\tan\alpha\tan\beta>0\)，因此兩銳角的和仍為銳角。",
        rf"因為 \(\tan(\alpha+\beta)={T(value)}\)，在銳角範圍內唯一解為 \(\alpha+\beta={deg(angle)}\)。",
    ])
    return _finish(q, row, seed, "tan")


def _line_answers(m1, m2):
    acute, other = domain.line_included_angles(m1, m2)
    return [T(acute), T(other)]


def ex6(row, rng, seed):
    if not seed:
        m1, m2, stem, image = Rational(3), Rational(1, 2), row["problem_text"], _image(row)
    else:
        m1, m2 = _pick(rng, seed, [(Rational(3), Rational(1, 2)), (Rational(2), Rational(1, 3)),
                                   (Rational(4), Rational(3, 5))], (Rational(3), Rational(1, 2)))
        stem = (rf"在坐標平面上，設兩直線 \(y={T(m1)}x\) 與 \(y={T(m2)}x\) 的斜角分別為 \(\alpha\) 與 \(\beta\)，如右圖所示。" + "\n"
                + r"(1)求 \(\tan\alpha\) 與 \(\tan\beta\) 的值。" + "\n(2)求兩直線的夾角。")
        image = figures.slope_lines(m1, m2)
    angles = _line_answers(m1, m2)
    q = _parts(stem, [
        ("tan_alpha", r"(1) \(\tan\alpha\)", T(m1), "expression_equivalence_checker"),
        ("tan_beta", r"(1) \(\tan\beta\)", T(m2), "expression_equivalence_checker"),
        ("angles", "(2) 兩直線的夾角（兩個夾角，用逗號分隔）", angles, "angle_set_checker"),
    ], ["斜角的正切等於斜率。", "用正切差角公式求一個夾角，另一個夾角與它互補。"])
    q["figure_facts"] = {"slopes": [T(m1), T(m2)], "angles": angles}
    return _finish(q, row, seed, "line", image=image)


def pr6(row, rng, seed):
    if not seed:
        m1, m2, intercept, stem = Rational(3), Rational(1, 2), -1, row["problem_text"]
    else:
        m1, m2, intercept = _pick(rng, seed, [(3, Rational(1, 2), -1), (2, Rational(1, 3), 2), (4, Rational(3, 5), -2)],
                                  (3, Rational(1, 2), -1))
        m1, m2 = Rational(m1), Rational(m2)
        sign = "+" if intercept > 0 else "-"
        stem = (rf"在坐標平面上，設兩直線 \(y={T(m1)}x\) 與 \(y={T(m2)}x{sign}{abs(intercept)}\) 的斜角分別為 \(\alpha\) 與 \(\beta\)。" + "\n"
                + r"(1)求 \(\tan\alpha\) 與 \(\tan\beta\) 的值。" + "\n(2)求兩直線的夾角。")
    angles = _line_answers(m1, m2)
    q = _parts(stem, [
        ("tan_alpha", r"(1) \(\tan\alpha\)", T(m1), "expression_equivalence_checker"),
        ("tan_beta", r"(1) \(\tan\beta\)", T(m2), "expression_equivalence_checker"),
        ("angles", "(2) 兩直線的夾角（兩個夾角，用逗號分隔）", angles, "angle_set_checker"),
    ], ["平移不改變斜角，斜率仍等於斜角的正切。", "以正切差角公式求夾角及其補角。"])
    return _finish(q, row, seed, "line")


def bridge(row, rng, seed):
    image = _image(row)
    # tan AOC = AC/OC = 1; tan BOC = BC/OC = 24/60.
    answer = domain.tan_diff(1, Rational(24, 60))
    q = _short(row["problem_text"], T(answer), [
        r"由圖，\(\tan\angle AOC=\frac{60}{60}=1\)，\(\tan\angle BOC=\frac{24}{60}=\frac{2}{5}\)。",
        r"\(\alpha=\angle AOC-\angle BOC\)，\(\tan\alpha=\frac{1-\frac{2}{5}}{1+\frac{2}{5}}=\frac{3}{7}\)。",
    ])
    q["figure_facts"] = {"mode": "original", "OC": 60, "AC": 60, "BC": 24}
    return _finish(q, row, seed, "bridge", image=image, original=True)


# ---------- double and triple ----------

def _double_parts(stem, values, steps):
    return _parts(stem, [
        ("sin", r"\(\sin 2\theta\)", T(values["sin"]), "expression_equivalence_checker"),
        ("cos", r"\(\cos 2\theta\)", T(values["cos"]), "expression_equivalence_checker"),
        ("tan", r"\(\tan 2\theta\)", T(values["tan"]), "expression_equivalence_checker"),
    ], steps)


def ex7(row, rng, seed):
    if not seed:
        value, stem = Rational(3, 5), row["problem_text"]
    else:
        value = _pick(rng, seed, [Rational(3, 5), Rational(5, 13), Rational(12, 13)], Rational(3, 5))
        stem = rf"已知 \(\frac{{\pi}}{{2}}<\theta<\pi\)，且 \(\sin\theta={T(value)}\)，求 \(\sin 2\theta,\ \cos 2\theta\) 與 \(\tan 2\theta\) 的值。"
    cosine = domain.missing_ratio(value, "sin", 2)
    values = domain.double_angle(value, cosine)
    q = _double_parts(stem, values, [rf"第二象限 \(\cos\theta={T(cosine)}\)。", "代入二倍角公式，分別求三個值。"])
    q["figure_facts"] = {"quadrant": 2}
    return _finish(q, row, seed, "double")


def pr7(row, rng, seed):
    if not seed:
        value, stem = Rational(3, 4), row["problem_text"]
    else:
        value = _pick(rng, seed, [Rational(3, 4), Rational(4, 5), Rational(5, 13)], Rational(3, 4))
        stem = rf"已知 \({deg(270)}<\theta<{deg(360)}\)，且 \(\cos\theta={T(value)}\)，求 \(\sin 2\theta,\ \cos 2\theta\) 與 \(\tan 2\theta\) 的值。"
    sine = domain.missing_ratio(value, "cos", 4)
    values = domain.double_angle(sine, value)
    q = _double_parts(stem, values, [rf"第四象限 \(\sin\theta={T(sine)}\)。", "代入二倍角公式。"])
    q["figure_facts"] = {"quadrant": 4}
    return _finish(q, row, seed, "double")


def ex8(row, rng, seed):
    value = Rational(1, 5) if not seed else _pick(rng, seed, [Rational(1, 5), Rational(1, 3), Rational(2, 5)], Rational(1, 5))
    stem = row["problem_text"] if not seed else rf"已知 \(\sin\theta+\cos\theta={T(value)}\)，求 \(\sin 2\theta\) 的值。"
    answer = domain.sin_double_from_sum(value)
    q = _short(stem, T(answer), ["兩邊平方，得 \(1+\sin 2\theta\) 等於已知值的平方。"])
    return _finish(q, row, seed, "square")


def pr8(row, rng, seed):
    value = Rational(1, 3) if not seed else _pick(rng, seed, [Rational(1, 3), Rational(1, 5), Rational(2, 3)], Rational(1, 3))
    stem = row["problem_text"] if not seed else rf"已知 \(\sin\theta-\cos\theta={T(value)}\)，求 \(\sin 2\theta\) 的值。"
    answer = domain.sin_double_from_difference(value)
    q = _short(stem, T(answer), ["兩邊平方，得 \(1-\sin 2\theta\) 等於已知值的平方。"])
    return _finish(q, row, seed, "square")


def ex9(row, rng, seed):
    if not seed:
        ac, ad, stem, image = 2, sqrt(5), row["problem_text"], _image(row)
        ad_text = r"\sqrt{5}"
    else:
        ac, ad = _pick(rng, seed, [(2, sqrt(5)), (3, sqrt(10)), (4, sqrt(20))], (2, sqrt(5)))
        ad_text = T(ad)
        stem = (rf"如右圖，在△ABC中，\(\angle C={deg(90)}\) 且 \(\angle BAD=\angle DAC=\theta\)。" + "\n"
                + rf"已知 \(BAR{{AC}}={ac},\ BAR{{AD}}={ad_text}\)，求 \(BAR{{AB}}\) 的長度。")
        image = figures.bisector_triangle(ac, "AD", ad_text)
    cos_theta = simplify(ac / ad)
    cos_double = simplify(2 * cos_theta ** 2 - 1)
    ab = simplify(ac / cos_double)
    q = _short(stem, T(ab), [
        rf"\(\cos\theta=\frac{{{ac}}}{{{ad_text}}}\)，\(\cos 2\theta=\frac{{{ac}}}{{BAR{{AB}}}}\)。",
        r"使用 \(\cos 2\theta=2\cos^2\theta-1\) 求 \(\overline{AB}\)。",
    ])
    q["figure_facts"] = {"AC": ac, "AD": ad_text}
    return _finish(q, row, seed, "geometry", image=image)


def pr9(row, rng, seed):
    if not seed:
        ac, cd, stem, image = 2, 1, row["problem_text"], _image(row)
    else:
        ac, cd = _pick(rng, seed, [(2, 1), (3, 1), (4, 2)], (2, 1))
        stem = (rf"如右圖，在△ABC中，\(\angle C={deg(90)}\) 且 \(\angle BAD=\angle DAC=\theta\)。" + "\n"
                + rf"已知 \(BAR{{AC}}={ac},\ BAR{{CD}}={cd}\)，利用正切的二倍角公式求 \(BAR{{BD}}\) 的長度。")
        image = figures.bisector_triangle(ac, "CD", cd)
    tan_theta = Rational(cd, ac)
    tan_double = domain.tan_double(tan_theta) if hasattr(domain, "tan_double") else domain.tan_sum(tan_theta, tan_theta)
    bc = simplify(ac * tan_double)
    bd = simplify(bc - cd)
    q = _short(stem, T(bd), [
        rf"\(\tan\theta=\frac{{{cd}}}{{{ac}}}\)。",
        r"由正切二倍角公式求 \(\tan 2\theta\)，得到 \(\overline{BC}\)，再減去 \(\overline{CD}\)。",
    ])
    q["figure_facts"] = {"AC": ac, "CD": cd}
    return _finish(q, row, seed, "geometry", image=image)


def pr10(row, rng, seed):
    value = Rational(1, 3) if not seed else _pick(rng, seed, [Rational(1, 3), Rational(1, 2), Rational(2, 3)], Rational(1, 3))
    stem = row["problem_text"] if not seed else rf"已知 \(\sin\theta={T(value)}\)，求 \(\sin 3\theta\) 的值。"
    answer = domain.triple_sine(value)
    q = _short(stem, T(answer), [r"\(\sin 3\theta=3\sin\theta-4\sin^3\theta\)。"])
    q["figure_facts"] = {"independent": True, "multiple": 3}
    return _finish(q, row, seed, "triple")


# ---------- half angle ----------

def ex10(row, rng, seed):
    if not seed:
        angle, stem = Rational(45, 2), row["problem_text"]
        shown = "22.5"
    else:
        shown = _pick(rng, seed, ["22.5", "15", "75"], "22.5")
        angle = Rational(shown) if "." not in shown else Rational(45, 2)
        stem = rf"求 \(\sin {shown}{{}}^{{\circ}},\ \cos {shown}{{}}^{{\circ}}\) 與 \(\tan {shown}{{}}^{{\circ}}\) 的值。"
    values = domain.half_angle(domain.exact_cos_deg(2 * angle), 1)
    q = _parts(stem, [
        ("sin", rf"\(\sin {shown}{{}}^{{\circ}}\)", T(values["sin"]), "expression_equivalence_checker"),
        ("cos", rf"\(\cos {shown}{{}}^{{\circ}}\)", T(values["cos"]), "expression_equivalence_checker"),
        ("tan", rf"\(\tan {shown}{{}}^{{\circ}}\)", T(values["tan"]), "expression_equivalence_checker"),
    ], ["此角在第一象限，正弦與餘弦的半角根式取正號。"])
    return _finish(q, row, seed, "half")


def pr11(row, rng, seed):
    if not seed:
        angle, shown, stem = 15, "15", row["problem_text"]
    else:
        shown = _pick(rng, seed, ["15", "22.5", "75"], "15")
        angle = Rational(45, 2) if shown == "22.5" else Rational(shown)
        stem = rf"利用半角公式求 \(\sin {shown}{{}}^{{\circ}}\) 與 \(\cos {shown}{{}}^{{\circ}}\) 的值。"
    values = domain.half_angle(domain.exact_cos_deg(2 * angle), 1)
    q = _parts(stem, [
        ("sin", rf"\(\sin {shown}{{}}^{{\circ}}\)", T(values["sin"]), "expression_equivalence_checker"),
        ("cos", rf"\(\cos {shown}{{}}^{{\circ}}\)", T(values["cos"]), "expression_equivalence_checker"),
    ], ["利用半角公式；角在第一象限，根式取正號。"])
    return _finish(q, row, seed, "half")


def ex11(row, rng, seed):
    if not seed:
        sine, stem = Rational(-4, 5), row["problem_text"]
    else:
        sine = _pick(rng, seed, [Rational(-4, 5), Rational(-3, 5), Rational(-12, 13)], Rational(-4, 5))
        stem = rf"已知 \({deg(180)}<\theta<{deg(270)}\)，且 \(\sin\theta={T(sine)}\)，求 \(\sin\frac{{\theta}}{{2}},\ \cos\frac{{\theta}}{{2}}\) 與 \(\tan\frac{{\theta}}{{2}}\) 的值。"
    cosine = domain.missing_ratio(sine, "sin", 3)
    values = domain.half_angle(cosine, 2)
    q = _parts(stem, [
        ("sin", r"\(\sin\frac{\theta}{2}\)", T(values["sin"]), "expression_equivalence_checker"),
        ("cos", r"\(\cos\frac{\theta}{2}\)", T(values["cos"]), "expression_equivalence_checker"),
        ("tan", r"\(\tan\frac{\theta}{2}\)", T(values["tan"]), "expression_equivalence_checker"),
    ], [rf"第三象限 \(\cos\theta={T(cosine)}\)。", r"\(90^\circ<\frac{\theta}{2}<135^\circ\)，半角在第二象限，正弦取正、餘弦取負。"])
    q["figure_facts"] = {"theta_quadrant": 3, "half_quadrant": 2}
    return _finish(q, row, seed, "half")


def pr12(row, rng, seed):
    if not seed:
        value, stem = Rational(-4, 5), row["problem_text"]
    else:
        value = _pick(rng, seed, [Rational(-4, 5), Rational(-3, 5), Rational(-5, 13)], Rational(-4, 5))
        stem = rf"已知 \({deg(45)}<\theta<{deg(90)}\)，且 \(\cos 2\theta={T(value)}\)，求 \(\sin\theta,\ \cos\theta\) 與 \(\tan\theta\) 的值。"
    values = domain.half_angle(value, 1)
    q = _parts(stem, [
        ("sin", r"\(\sin\theta\)", T(values["sin"]), "expression_equivalence_checker"),
        ("cos", r"\(\cos\theta\)", T(values["cos"]), "expression_equivalence_checker"),
        ("tan", r"\(\tan\theta\)", T(values["tan"]), "expression_equivalence_checker"),
    ], [r"\(\theta\) 是 \(2\theta\) 的半角，且在第一象限，正弦與餘弦取正號。"])
    return _finish(q, row, seed, "half")


def ex12(row, rng, seed):
    values = domain.half_angle(Rational(1, 9), 1)
    length = simplify(1 / values["sin"])
    choices = [r"\(\frac{\theta}{3}\)", r"\(\frac{\theta}{2}\)", r"\(\theta\)", r"\(2\theta\)", r"\(3\theta\)"]
    stem = "\n".join(line for line in row["problem_text"].splitlines() if not line.startswith("①"))
    q = _parts(stem, [
        ("p1", "(1)", "B", "choice_label_checker"),
        ("p2", r"(2) \(\overline{MO}\)", T(length), "expression_equivalence_checker"),
    ], row["detailed_solution"].splitlines())
    q["answer_contract"]["parts"][0]["choices"] = [{"label": "ABCDE"[i], "text": text} for i, text in enumerate(choices)]
    q["choices"] = q["answer_contract"]["parts"][0]["choices"]
    q["figure_facts"] = {"mode": "original", "panels": ["(a) left", "(a) right", "(b)"]}
    if row["detailed_solution"]:
        steps = [line for line in row["detailed_solution"].splitlines() if line.strip()]
        q["explanation_steps"] = q["reference_solution"] = steps
    return _finish(q, row, seed, "geometry", image=_image(row), original=True)


# ---------- chapter exercises ----------

def _tf(row, seed, rng, statement, truth, variants):
    if seed:
        statement, truth = variants[(seed - 1) % len(variants)]
    stem = "下列敘述對的打「○」，錯的打「╳」。\n" + statement
    q = _choice(stem, YES_NO, "A" if truth else "B", ["依對應的三角公式判斷敘述。"])
    q["figure_facts"] = {"statement": statement, "truth": truth}
    return _finish(q, row, seed, "tf", keyboard=[])


def tf1(row, rng, seed):
    return _tf(row, seed, rng, r"\(\sin\left(\alpha+\beta\right)=\sin\alpha+\sin\beta\)。", False, [
        (r"\(\sin\left(\alpha-\beta\right)=\sin\alpha-\sin\beta\)。", False),
        (r"\(\sin\left(\alpha+\beta\right)=\sin\alpha\cos\beta+\cos\alpha\sin\beta\)。", True),
        (r"\(\cos\left(\alpha+\beta\right)=\cos\alpha+\cos\beta\)。", False),
    ])


def tf2(row, rng, seed):
    return _tf(row, seed, rng, rf"\(\cos\left({deg(8)}+{deg(2)}\right)=\cos {deg(8)}\cos {deg(2)}+\sin {deg(8)}\sin {deg(2)}\)。", False, [
        (rf"\(\cos\left({deg(8)}+{deg(2)}\right)=\cos {deg(8)}\cos {deg(2)}-\sin {deg(8)}\sin {deg(2)}\)。", True),
        (rf"\(\cos\left({deg(20)}-{deg(5)}\right)=\cos {deg(20)}\cos {deg(5)}+\sin {deg(20)}\sin {deg(5)}\)。", True),
        (rf"\(\sin\left({deg(8)}+{deg(2)}\right)=\sin {deg(8)}\cos {deg(2)}-\cos {deg(8)}\sin {deg(2)}\)。", False),
    ])


def tf3(row, rng, seed):
    return _tf(row, seed, rng, rf"\(\cos {deg(100)}=\sqrt{{\frac{{1+\cos {deg(200)}}}{{2}}}}\)。", False, [
        (rf"\(\cos {deg(100)}=-\sqrt{{\frac{{1+\cos {deg(200)}}}{{2}}}}\)。", True),
        (rf"\(\sin {deg(15)}=\sqrt{{\frac{{1-\cos {deg(30)}}}{{2}}}}\)。", True),
        (rf"\(\cos {deg(120)}=\sqrt{{\frac{{1+\cos {deg(240)}}}{{2}}}}\)。", False),
    ])


def tf4(row, rng, seed):
    return _tf(row, seed, rng, rf"\(\sin {deg(15)}=2\sin {deg('7.5')}\cos {deg('7.5')}\)。", True, [
        (rf"\(\sin {deg(30)}=2\sin {deg(15)}\cos {deg(15)}\)。", True),
        (rf"\(\cos {deg(30)}=2\cos^2 {deg(15)}\)。", False),
        (rf"\(\sin {deg(40)}=2\sin {deg(20)}\cos {deg(20)}\)。", True),
    ])


def tf5(row, rng, seed):
    return _tf(row, seed, rng, r"\(\sin 3\theta=\sin 2\theta\cos\theta+\cos 2\theta\sin\theta\)。", True, [
        (r"\(\sin 3\theta=3\sin\theta-4\sin^3\theta\)。", True),
        (r"\(\sin 3\theta=\sin 2\theta+\sin\theta\)。", False),
        (r"\(\cos 3\theta=\cos 2\theta\cos\theta-\sin 2\theta\sin\theta\)。", True),
    ])


def b1(row, rng, seed):
    sx, sa, cx, ca, tx, ta = _pick(rng, seed, [(27, 60, 82, 120, 10, 60),
                                               (18, 45, 51, 90, 8, 30),
                                               (21, 30, 71, 135, 12, 45)],
                                  (27, 60, 82, 120, 10, 60))
    if not seed:
        stem = row["problem_text"]
    else:
        stem = ("求下列各式的值：\n"
                + rf"(1)\(\sin {deg(sx)}\cos {deg(sa-sx)}+\cos {deg(sx)}\sin {deg(sa-sx)}\)。" + "\n"
                + rf"(2)\(\cos {deg(cx)}\cos {deg(ca-cx)}-\sin {deg(cx)}\cos {deg(90-ca+cx)}\)。" + "\n"
                + rf"(3)\(\frac{{\tan {deg(tx)}+\tan {deg(ta-tx)}}}{{1-\tan {deg(tx)}\tan {deg(ta-tx)}}}\)。")
    answers = [T(domain.exact_sin_deg(sa)), T(domain.exact_cos_deg(ca)), T(domain.exact_tan_deg(ta))]
    q = _parts(stem, [(f"p{i}", f"({i})", value, "expression_equivalence_checker") for i, value in enumerate(answers, 1)],
               ["(1) 正弦和角。", "(2) 先用餘角關係，再看成餘弦和角。", "(3) 正切和角，分母不為 0。"])
    return _finish(q, row, seed, "sum")


def b2(row, rng, seed):
    if not seed:
        sine, stem = Rational(4, 5), row["problem_text"]
    else:
        sine = _pick(rng, seed, [Rational(4, 5), Rational(3, 5), Rational(12, 13)], Rational(4, 5))
        stem = rf"已知 \(\theta\) 為第二象限角且 \(\sin\theta={T(sine)}\)，求 \(\cos\left(\theta+\frac{{\pi}}{{3}}\right)\) 的值。"
    cosine = domain.missing_ratio(sine, "sin", 2)
    answer = domain.cos_sum(sine, cosine, sin(domain.PI / 3), cos(domain.PI / 3))
    q = _short(stem, T(answer), [rf"第二象限 \(\cos\theta={T(cosine)}\)。", "展開餘弦和角公式。"])
    return _finish(q, row, seed, "quadrant")


def b3(row, rng, seed):
    if not seed:
        ta, td, stem = Rational(1), Rational(2), row["problem_text"]
    else:
        ta, td = _pick(rng, seed, [(1, 2), (2, 3), (Rational(1, 2), 3)], (1, 2))
        ta, td = Rational(ta), Rational(td)
        stem = rf"已知 \(\tan\alpha={T(ta)},\ \tan\left(\alpha-\beta\right)={T(td)}\)，求 \(\tan\beta\) 的值。"
    answer = domain.reverse_tangent_beta(ta, td)
    q = _short(stem, T(answer), [r"\(\beta=\alpha-(\alpha-\beta)\)，用正切差角公式反求，並排除分母為 0 的情形。"])
    return _finish(q, row, seed, "reverse")


def b4(row, rng, seed):
    if not seed:
        m1, m2, stem = Rational(-3), Rational(-1, 2), row["problem_text"]
    else:
        m1, m2 = _pick(rng, seed, [(-3, Rational(-1, 2)),
                                    (-sqrt(3), -sqrt(3)/3),
                                    (-2, Rational(-1, 3))], (-3, Rational(-1, 2)))
        stem = rf"求坐標平面上兩直線 \(y={T(m1)}x\) 與 \(y={T(m2)}x+1\) 的夾角。"
    angles = _line_answers(m1, m2)
    stem = stem + "（請寫出兩個夾角，並用逗號分隔）"
    q = _short(stem, angles, ["由兩斜率使用夾角的正切公式，列出一個夾角與它的補角。"], checker="angle_set_checker")
    return _finish(q, row, seed, "line")


def b5(row, rng, seed):
    if not seed:
        cosine, stem = Rational(-4, 5), row["problem_text"]
    else:
        cosine = _pick(rng, seed, [Rational(-4, 5), Rational(-3, 5), Rational(-5, 13)], Rational(-4, 5))
        stem = (rf"已知 \(\pi<\theta<\frac{{3\pi}}{{2}}\) 且 \(\cos\theta={T(cosine)}\)，求下列各式的值：" + "\n"
                + r"(1)\(\sin 2\theta\)。 (2)\(\cos 2\theta\)。 (3)\(\tan 2\theta\)。")
    sine = domain.missing_ratio(cosine, "cos", 3)
    values = domain.double_angle(sine, cosine)
    q = _parts(stem, [
        ("p1", "(1)", T(values["sin"]), "expression_equivalence_checker"),
        ("p2", "(2)", T(values["cos"]), "expression_equivalence_checker"),
        ("p3", "(3)", T(values["tan"]), "expression_equivalence_checker"),
    ], [rf"第三象限 \(\sin\theta={T(sine)}\)。", "代入二倍角公式。"])
    return _finish(q, row, seed, "double")


def b6(row, rng, seed):
    if not seed:
        ratio, stem, image = 3, row["problem_text"], _image(row)
    else:
        ratio = _pick(rng, seed, [3, 2, 4], 3)
        stem = (rf"如右圖，在△ABC中，已知 \(\angle B={deg(90)},\ BAR{{AC}}={ratio}BAR{{AB}}\)，且" + "\n"
                + rf"\(\angle CAD=\angle DAB=\theta\)，求 \(\sin\theta\) 的值。")
        image = figures.bisector_triangle(ratio, "ratio", ratio, right_at="B")
    answer = domain.half_angle(Rational(1, ratio), 1)["sin"]
    q = _short(stem, T(answer), [rf"\(\cos 2\theta=\frac{{1}}{{{ratio}}}\)。", r"\(\theta\) 為銳角，\(\sin\theta=\sqrt{\frac{1-\cos 2\theta}{2}}\)。"])
    q["figure_facts"] = {"ratio": ratio}
    return _finish(q, row, seed, "half", image=image)


def b7(row, rng, seed):
    if not seed:
        parts, stem, image = 8, row["problem_text"], _image(row)
    else:
        parts = _pick(rng, seed, [8, 6, 12], 8)
        stem = rf"如右圖，\(A_1,\ A_2,\ A_3,\ \cdots,\ A_{{{parts}}}\) {parts} 個點，將單位圓的圓周 {parts} 等分，求圓心 O 到 \(BAR{{A_1A_2}}\) 的距離。"
        image = figures.unit_circle(parts)
    answer = domain.exact_cos_deg(Rational(180, parts))
    q = _short(stem, T(answer), [rf"圓心角為 \({deg(Rational(360, parts))}\)，圓心到弦的垂線平分此角。", "距離等於半個圓心角的餘弦，可用半角公式。"])
    q["figure_facts"] = {"parts": parts}
    return _finish(q, row, seed, "half", image=image)


def b8(row, rng, seed):
    if not seed:
        cosine, stem = Rational(1, 3), row["problem_text"]
    else:
        cosine = _pick(rng, seed, [Rational(1, 3), Rational(1, 2), Rational(3, 5)], Rational(1, 3))
        stem = (rf"已知 \({deg(270)}<\theta<{deg(360)}\) 且 \(\cos\theta={T(cosine)}\)，求下列各式的值：" + "\n"
                + r"(1)\(\sin\frac{\theta}{2}\)。 (2)\(\cos\frac{\theta}{2}\)。 (3)\(\tan\frac{\theta}{2}\)。")
    values = domain.half_angle(cosine, 2)
    q = _parts(stem, [
        ("p1", "(1)", T(values["sin"]), "expression_equivalence_checker"),
        ("p2", "(2)", T(values["cos"]), "expression_equivalence_checker"),
        ("p3", "(3)", T(values["tan"]), "expression_equivalence_checker"),
    ], [r"\(135^\circ<\frac{\theta}{2}<180^\circ\)，半角在第二象限，正弦為正、餘弦為負。"])
    q["figure_facts"] = {"half_quadrant": 2}
    return _finish(q, row, seed, "half")


def b9(row, rng, seed):
    q = _short(row["problem_text"], "100", [
        r"設半圓半徑為 10，矩形底邊在直徑上。以圓心角表示，面積為 \(100\sin 2\phi\)。",
        r"\(\sin 2\phi\) 的最大值為 1，所以面積最大值為 100 平方公尺。",
    ])
    q["figure_facts"] = {"mode": "original", "radius": 10}
    return _finish(q, row, seed, "double", image=_image(row), original=True)


def adv10(row, rng, seed):
    # Keep the imported figure and its givens; only option order may change.
    a1, a2 = 20, 40
    stem, image = row["problem_text"].split("\n(1)", 1)[0], _image(row)
    # Geometry: AE=cos a1; BE=AE sin a2; angle CEF=a2;
    # CE=sin a1 cos a2; AD=sin(a1+a2).
    options = [
        rf"\(BAR{{AE}}=\cos {deg(a1)}\)",
        rf"\(BAR{{BE}}=\cos {deg(a1)}\sin {deg(a2)}\)",
        rf"\(\angle CEF={deg(a2)}\)",
        rf"\(BAR{{CE}}=\sin {deg(a1)}\sin {deg(a2)}\)",
        rf"\(BAR{{AD}}=\sin {deg(a1)}\cos {deg(a2)}+\cos {deg(a1)}\sin {deg(a2)}\)",
    ]
    marked = [(text, index != 3) for index, text in enumerate(options)]
    if seed:
        rng.shuffle(marked)
    answer = [label for label, (_, correct) in zip("ABCDE", marked) if correct]
    q = _choice(stem, [text for text, _ in marked], answer, [
        "直角三角形 AEF 中，AE 是角 FAE 的鄰邊。",
        "BE 由 AE 與角 EAB 求得；CE 等於 AD 減 BE。",
        "AD 等於 AF 乘以角 FAB 的正弦，等於正弦和角。",
    ], multi=True)
    q["figure_facts"] = {"angles": [a1, a2], "correct": answer}
    return _finish(q, row, seed, "sum", image=image)


def adv11(row, rng, seed):
    cos_a, angle = _pick(rng, seed, [(Rational(3, 5), 45), (Rational(5, 13), 45),
                                    (Rational(8, 17), 45), (Rational(5, 13), 30)],
                         (Rational(3, 5), 45))
    tan_a = simplify(sqrt(1 - cos_a ** 2) / cos_a)
    target_tan = domain.exact_tan_deg(angle)
    # Choose B so A+B=180°-C, with A and B acute and tan B positive.
    tan_b = simplify((tan_a + target_tan) / (tan_a * target_tan - 1))
    tan_c = simplify(-domain.tan_sum(tan_a, tan_b))
    if not seed:
        stem = row["problem_text"]
    else:
        stem = (rf"在△ABC中，設 \(\cos A={T(cos_a)}\) 且 \(\tan B={T(tan_b)}\)。" + "\n"
                + r"(1)求 \(\tan C\) 的值。 (2)求 \(\angle C\) 的度數。")
    q = _two(stem, T(tan_c), str(angle), [
        r"三角形內角和為 180°，所以 \(C=180^\circ-(A+B)\)，\(\tan C=-\tan(A+B)\)。",
        rf"因此 \(\tan C={T(tan_c)}\)。在 \(0^\circ<C<180^\circ\) 中，得 \(C={deg(angle)}\)。",
    ])
    return _finish(q, row, seed, "tan")


def adv12(row, rng, seed):
    bc, bd, stem, image = 5, 3, row["problem_text"], _image(row)
    cd = sqrt(bc ** 2 - bd ** 2)
    cos_b = Rational(bd, bc)
    sin_b = simplify(cd / bc)
    cos_bcd = simplify(cd / bc)
    sin_bcd = Rational(bd, bc)
    answer = simplify(cos_b * cos_bcd + sin_b * sin_bcd)
    q = _short(stem, T(answer), [
        rf"等腰三角形的底角相等，\(\cos\angle ABC=\frac{{{bd}}}{{{bc}}}\)。",
        r"\(\angle ACD=\angle ACB-\angle BCD\)，用餘弦差角公式。",
    ])
    q["figure_facts"] = {"BC": bc, "BD": bd}
    return _finish(q, row, seed, "sum", image=image)


def adv13(row, rng, seed):
    original = (60, sqrt(3))
    doubled_angle, target = _pick(rng, seed, [
        original, (45, 1), (30, 1 / sqrt(3)), (120, -sqrt(3)), (135, -1),
    ], original)
    solution = str(doubled_angle / 2).removesuffix(".0")
    if not seed:
        stem = row["problem_text"]
    else:
        stem = (r"(1)化簡 \(\frac{1}{1-\tan\theta}-\frac{1}{1+\tan\theta}\)。" + "\n"
                + rf"(2)承(1)，已知 \({deg(0)}<\theta<{deg(90)}\) 且 \(\frac{{1}}{{1-\tan\theta}}-\frac{{1}}{{1+\tan\theta}}={T(target)}\)，求 \(\theta\) 的度數。")
    q = _parts(stem, [
        ("p1", "(1)", r"\tan 2\theta", "expression_equivalence_checker"),
        ("p2", "(2)", [solution], "angle_set_checker"),
    ], [
        r"通分得 \(\frac{2\tan\theta}{1-\tan^2\theta}=\tan 2\theta\)。在題給範圍內，原式於 \(\theta=45^\circ\) 時無定義。",
        rf"由 \(0^\circ<\theta<90^\circ\) 得 \(0^\circ<2\theta<180^\circ\)。在這個區間內，\(\tan 2\theta={T(target)}\) 只在 \(2\theta={deg(doubled_angle)}\) 成立，所以 \(\theta={deg(solution)}\)。",
    ])
    q["figure_facts"] = {"excluded_undefined_angle": 45, "solutions": [solution]}
    return _finish(q, row, seed, "double", keyboard=["trig", "angle", "nth_root", "set_braces"])


BUILDERS = {
    2101420: ex1, 2101423: pr1, 2101421: ex2, 2101424: pr2,
    2101422: ex3, 2101425: pr3, 2101429: ex4, 2101433: pr4,
    2101430: ex5, 2101434: pr5, 2101431: ex6, 2101435: pr6,
    2101432: ex7, 2101436: pr7, 2101444: ex8, 2101446: pr8,
    2101445: ex9, 2101447: pr9, 2101448: pr10,
    2101454: ex10, 2101457: pr11, 2101455: ex11, 2101458: pr12,
    2101456: ex12, 2101459: bridge,
    2101437: tf1, 2101426: tf2, 2101460: tf3, 2101449: tf4, 2101438: tf5,
    2101439: b1, 2101427: b2, 2101440: b3, 2101441: b4, 2101450: b5,
    2101442: b6, 2101461: b7, 2101462: b8, 2101451: b9,
    2101428: adv10, 2101443: adv11, 2101452: adv12, 2101453: adv13,
}


def chapter_bundle(seeds):
    if len(seeds) != len(WORKSHEET):
        raise ValueError("chapter bundle needs one seed for each of 18 positions")
    return [build(sid, seed) for sid, seed in zip(WORKSHEET, seeds)]


def regenerate_chapter_item(seeds, position, new_seed):
    """Replace only one chapter position; neighboring positions keep their seeds."""
    if not 1 <= position <= len(WORKSHEET):
        raise ValueError("chapter position out of range")
    updated = list(seeds)
    updated[position - 1] = new_seed
    return chapter_bundle(updated)

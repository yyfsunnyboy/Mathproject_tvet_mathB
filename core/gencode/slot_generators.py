from __future__ import annotations

import math
import random
import re
from fractions import Fraction
from typing import Any, Callable

from core.gencode.answer_payload import (
    RATIONAL_TYPES,
    answer_type_family,
    apply_coordinate_pair_runtime_fields,
)
from core.gencode.problem_type_spec import get_answer_contract, get_semantic_contract, get_stem_contract
from core.gencode.symbolic_coordinate_templates import (
    SYMBOLIC_QUADRANT_SHORT_ANSWER_TEMPLATES,
    SYMBOLIC_STATEMENT_CHOICE_TEMPLATES,
    build_symbolic_quadrant_metadata,
    build_symbolic_quadrant_question_text,
)
from core.gencode.division_point_slot_engine import (
    DIVISION_POINT_SLOT,
    generate_division_point_payload,
    is_division_point_target_task,
)
from core.gencode.answer_contract_policy import build_line_equation_answer_contract
from core.gencode.task_families import LINE_EQUATION_FAMILY, task_family_for_task
from core.gencode.scenario_pool_manager import (
    build_quadratic_extremum_literacy_stem,
    finalize_question_text,
    format_answer_example_text,
    generate_quadratic_extremum_application,
    pick_quadratic_extremum_scenario,
    should_use_application_scenario,
    should_use_literacy_scenario,
)
from core.gencode.template_slot_resolver import infer_registered_task_token, resolve_template_slot
from core.gencode.validators import validate_generator_payload
from core.domain.statistics.frequency_distribution_domain import (
    build_frequency_distribution_table_matrix,
)
from core.gencode.domain_matrix_adapter import convert_domain_matrix_to_question_payload

GeneratorFn = Callable[[str, str, dict[str, Any], int | None], dict[str, Any]]


def _quadrant_name(x: int, y: int) -> str:
    if x > 0 and y > 0:
        return "第一象限"
    if x < 0 and y > 0:
        return "第二象限"
    if x < 0 and y < 0:
        return "第三象限"
    return "第四象限"


def _build_choice_payload(
    skill_id: str,
    problem_type_id: str,
    stem: str,
    correct_text: str,
    wrong_texts: list[str],
    *,
    answer_type: str,
    checker_type: str,
    metadata: dict[str, Any],
    diagnosis_tags: list[str],
    explanation: str,
    seed: int | None,
) -> dict[str, Any]:
    rng = random.Random(seed)
    option_pool = [{"is_correct": True, "text": correct_text}] + [
        {"is_correct": False, "text": t} for t in wrong_texts[:3]
    ]
    rng.shuffle(option_pool)
    choices: list[dict[str, str]] = []
    ans = "A"
    for i, opt in enumerate(option_pool):
        label = chr(ord("A") + i)
        choices.append({"label": label, "text": str(opt.get("text", ""))})
        if opt.get("is_correct"):
            ans = label
    return {
        "skill_id": skill_id,
        "problem_type_id": problem_type_id,
        "question_text": stem,
        "question": stem,
        "choices": choices,
        "options": [str(c["text"]) for c in choices],
        "answer": ans,
        "correct_answer": ans,
        "answer_type": answer_type,
        "checker_type": checker_type,
        "checker_key": checker_type,
        "answer_contract": {
            "answer_type": answer_type,
            "answer_shape": "choice_label",
            "answer_equivalence": "choice_label",
            "equivalence_type": "choice_label",
            "checker": checker_type,
            "checker_key": checker_type,
            "presentation_mode": "single_choice",
            "choices_required": True,
            "choice_count": len(choices),
            "correct_choice_count": 1,
            "frontend_render_choices": True,
        },
        "explanation": explanation,
        "diagnosis_tags": diagnosis_tags,
        "metadata": metadata,
        "source": "gencode_slot_generator",
    }


def _slot_point_quadrant(skill_id: str, pt: str, spec: dict[str, Any], seed: int | None) -> dict[str, Any]:
    rng = random.Random(seed)
    x = rng.choice([i for i in range(-9, 10) if i != 0])
    y = rng.choice([i for i in range(-9, 10) if i != 0])
    quadrant = _quadrant_name(x, y)
    q = f"點 P({x},{y}) 位於第幾象限？"
    return {
        "skill_id": skill_id,
        "problem_type_id": pt,
        "question_text": q,
        "question": q,
        "choices": [],
        "answer": quadrant,
        "correct_answer": quadrant,
        "answer_type": "short_answer",
        "checker_type": "text_checker",
        "explanation": "依 x 與 y 的正負判斷象限。",
        "diagnosis_tags": ["quadrant_sign_reasoning"],
        "metadata": {
            "givens": [f"x={x}", f"y={y}"],
            "target": quadrant,
            "derivation": [f"x={x}", f"y={y}", f"象限={quadrant}"],
        },
        "source": "gencode_slot_generator",
    }


def _slot_point_quadrant_choice(skill_id: str, pt: str, spec: dict[str, Any], seed: int | None) -> dict[str, Any]:
    rng = random.Random(seed)
    x = rng.choice([i for i in range(-9, 10) if i != 0])
    y = rng.choice([i for i in range(-9, 10) if i != 0])
    quadrant = _quadrant_name(x, y)
    stem = f"點 P({x},{y}) 位於第幾象限？"
    return _build_choice_payload(
        skill_id,
        pt,
        stem,
        quadrant,
        [q for q in ["第一象限", "第二象限", "第三象限", "第四象限"] if q != quadrant],
        answer_type="single_choice",
        checker_type="choice_label_checker",
        metadata={"givens": [f"x={x}", f"y={y}"], "target": quadrant, "derivation": [f"x={x}", f"y={y}", f"象限={quadrant}"]},
        diagnosis_tags=["quadrant_sign_reasoning"],
        explanation="依座標符號判斷象限。",
        seed=seed,
    )


def _requires_symbolic_coordinate(spec: dict[str, Any]) -> bool:
    required = get_stem_contract(spec).get("required_math_objects", [])
    if not isinstance(required, list):
        return False
    return "symbolic_condition" in required and "coordinate_point" in required


def _slot_symbolic_quadrant(skill_id: str, pt: str, spec: dict[str, Any], seed: int | None) -> dict[str, Any]:
    rng = random.Random(seed)
    template = SYMBOLIC_QUADRANT_SHORT_ANSWER_TEMPLATES[rng.randrange(len(SYMBOLIC_QUADRANT_SHORT_ANSWER_TEMPLATES))]
    metadata = build_symbolic_quadrant_metadata(template)
    q = build_symbolic_quadrant_question_text(template)
    answer = str(template["answer"])
    return {
        "skill_id": skill_id,
        "problem_type_id": pt,
        "question_text": q,
        "question": q,
        "choices": [],
        "answer": answer,
        "correct_answer": answer,
        "answer_type": "short_answer",
        "checker_type": "text_checker",
        "explanation": " ".join(metadata["derivation"]),
        "diagnosis_tags": ["symbolic_sign_reasoning", f"template_{template['template_id']}"],
        "metadata": metadata,
        "source": "gencode_slot_generator",
    }


def _slot_symbolic_quadrant_choice(skill_id: str, pt: str, spec: dict[str, Any], seed: int | None) -> dict[str, Any]:
    rng = random.Random(seed)
    a = rng.randint(-9, -2)
    b = rng.randint(a + 1, -1)
    x = a * b
    y = a + b
    stem = f"設 $a,b$ 為實數，且 $a<b<0$，則點 $Q({x},{y})$ 位於第幾象限？"
    correct = "第四象限"
    return _build_choice_payload(
        skill_id,
        pt,
        stem,
        correct,
        ["第一象限", "第二象限", "第三象限"],
        answer_type="single_choice",
        checker_type="choice_label_checker",
        metadata={
            "givens": ["a<b<0", f"x={x}", f"y={y}"],
            "target": correct,
            "derivation": ["a<0,b<0", f"x={x}>0", f"y={y}<0", "故為第四象限"],
        },
        diagnosis_tags=["symbolic_sign_reasoning"],
        explanation="由符號條件推得象限。",
        seed=seed,
    )


def _slot_axis_distance_choice(skill_id: str, pt: str, spec: dict[str, Any], seed: int | None) -> dict[str, Any]:
    rng = random.Random(seed)
    x = rng.choice([i for i in range(-9, 10) if i != 0])
    y = rng.choice([i for i in range(-9, 10) if i != 0])
    axis = rng.choice(["x_axis", "y_axis"])
    if axis == "x_axis":
        target = abs(y)
        axis_label = "x 軸"
        derivation = f"到 x 軸距離為 |y|=|{y}|={target}"
        explanation = f"點 P({x},{y}) 到 x 軸的距離為 y 座標的絕對值 |y|={target}。"
        wrong_axis_value = abs(x)
    else:
        target = abs(x)
        axis_label = "y 軸"
        derivation = f"到 y 軸距離為 |x|=|{x}|={target}"
        explanation = f"點 P({x},{y}) 到 y 軸的距離為 x 座標的絕對值 |x|={target}。"
        wrong_axis_value = abs(y)
    stem = f"點 P({x},{y}) 到 {axis_label}的距離為何？"
    correct = str(target)
    distractors: list[str] = []
    for candidate in (wrong_axis_value, target + 1, max(1, target - 1), target + 2, wrong_axis_value + 1):
        text = str(candidate)
        if text != correct and text not in distractors:
            distractors.append(text)
    while len(distractors) < 3:
        filler = str(target + len(distractors) + 3)
        if filler not in distractors and filler != correct:
            distractors.append(filler)
    return _build_choice_payload(
        skill_id,
        pt,
        stem,
        correct,
        distractors[:3],
        answer_type="single_choice",
        checker_type="choice_label_checker",
        metadata={
            "givens": [
                {
                    "type": "coordinate_point",
                    "text": f"P({x},{y})",
                    "variables": [],
                }
            ],
            "target": {
                "type": "axis_distance",
                "label": "P",
                "x_expr": str(x),
                "y_expr": str(y),
                "variables": [],
                "distance_to": axis,
                "value": correct,
            },
            "derivation": [derivation],
        },
        diagnosis_tags=["axis_distance"],
        explanation=explanation,
        seed=seed,
    )


def _slot_symbolic_quadrant_statement_choice(skill_id: str, pt: str, spec: dict[str, Any], seed: int | None) -> dict[str, Any]:
    rng = random.Random(seed)
    template = SYMBOLIC_STATEMENT_CHOICE_TEMPLATES[rng.randrange(len(SYMBOLIC_STATEMENT_CHOICE_TEMPLATES))]
    meta = template["metadata"]
    return _build_choice_payload(
        skill_id,
        pt,
        str(template["stem"]),
        str(template["correct"]),
        list(template["wrongs"]),
        answer_type="single_choice",
        checker_type="choice_label_checker",
        metadata={
            "givens": list(meta.get("givens", [])),
            "target": dict(meta.get("target", {})),
            "derivation": list(meta.get("derivation", [])),
        },
        diagnosis_tags=["symbolic_sign_reasoning", f"template_{template['template_id']}"],
        explanation=" ".join(meta.get("derivation", [])),
        seed=seed,
    )


def _slot_generic_single_choice(skill_id: str, pt: str, spec: dict[str, Any], seed: int | None) -> dict[str, Any]:
    rng = random.Random(seed)
    a = rng.randint(2, 12)
    b = rng.randint(2, 12)
    stem = f"已知 a={a}, b={b}，下列何者為 a+b？"
    correct = str(a + b)
    return _build_choice_payload(
        skill_id,
        pt,
        stem,
        correct,
        [str(a + b + 1), str(a + b - 1), str(a + b + 2)],
        answer_type="single_choice",
        checker_type="choice_label_checker",
        metadata={"givens": [f"a={a}", f"b={b}"], "target": correct, "derivation": [f"a+b={correct}"]},
        diagnosis_tags=["generic_arithmetic"],
        explanation="計算 a+b。",
        seed=seed,
    )


def _slot_generic_short_answer(skill_id: str, pt: str, spec: dict[str, Any], seed: int | None) -> dict[str, Any]:
    if _requires_symbolic_coordinate(spec):
        raise RuntimeError("generator_not_semantically_safe:symbolic_condition_requires_symbolic_coordinate_template")
    rng = random.Random(seed)
    a = rng.randint(2, 12)
    b = rng.randint(2, 12)
    ans = str(a + b)
    q = f"計算 {a}+{b} 的值。"
    return {
        "skill_id": skill_id,
        "problem_type_id": pt,
        "question_text": q,
        "question": q,
        "choices": [],
        "answer": ans,
        "correct_answer": ans,
        "answer_type": "short_answer",
        "checker_type": "text_checker",
        "explanation": f"{a}+{b}={ans}",
        "diagnosis_tags": ["generic_arithmetic"],
        "metadata": {
            "givens": [{"type": "numeric", "text": f"a={a}", "variables": []}],
            "target": {"type": "numeric", "label": "", "x_expr": ans, "y_expr": "", "variables": []},
            "derivation": [f"{a}+{b}={ans}"],
        },
        "source": "gencode_slot_generator",
    }


def _slot_two_point_distance_solution_set(
    skill_id: str, pt: str, spec: dict[str, Any], seed: int | None
) -> dict[str, Any]:
    rng = random.Random(seed)
    for _ in range(80):
        mid = rng.randint(-4, 8)
        t = rng.randint(2, 6)
        dx = rng.choice([4, 6, 8])
        d2 = dx * dx + t * t
        d = math.isqrt(d2)
        if d * d != d2:
            continue
        x1, x2 = 3, 3 + dx
        y2 = mid
        k1, k2 = mid - t, mid + t
        solutions = sorted({k1, k2})
        q = f"已知 $A({x1}, k)$、$B({x2}, {y2})$，且 $AB={d}$，求 $k$ 的所有可能值。"
        ac = get_answer_contract(spec)
        return {
            "skill_id": skill_id,
            "problem_type_id": pt,
            "question_text": q,
            "question": q,
            "choices": [],
            "answer": solutions,
            "correct_answer": solutions,
            "answer_type": str(ac.get("answer_type", "solution_set")),
            "checker_type": str(ac.get("checker", "solution_set_checker")),
            "explanation": f"由距離公式得 $(k-{y2})^2+{dx}^2={d}^2$，解得 $k={solutions[0]}$ 或 $k={solutions[1]}$。",
            "diagnosis_tags": ["distance_formula_reasoning"],
            "metadata": {
                "givens": [f"A=({x1},k)", f"B=({x2},{y2})", f"AB={d}"],
                "target": "k",
                "derivation": [f"(k-{y2})^2+{dx}^2={d}^2", f"k∈{solutions}"],
            },
            "source": "gencode_slot_generator",
        }
    raise RuntimeError("two_point_distance_solution_set_generation_failed")


def _slot_two_point_distance_compute(
    skill_id: str, pt: str, spec: dict[str, Any], seed: int | None
) -> dict[str, Any]:
    rng = random.Random(seed)
    for _ in range(80):
        x1, y1 = rng.randint(-6, 6), rng.randint(-6, 6)
        x2, y2 = rng.randint(-6, 6), rng.randint(-6, 6)
        dx, dy = x2 - x1, y2 - y1
        d2 = dx * dx + dy * dy
        if d2 <= 0:
            continue
        d = math.isqrt(d2)
        if d * d == d2:
            ans = str(d)
        else:
            ans = f"\\sqrt{{{d2}}}"
        q = f"求 $A({x1},{y1})$ 與 $B({x2},{y2})$ 的距離。"
        ac = get_answer_contract(spec)
        return {
            "skill_id": skill_id,
            "problem_type_id": pt,
            "question_text": q,
            "question": q,
            "choices": [],
            "answer": ans,
            "correct_answer": ans,
            "answer_type": str(ac.get("answer_type", "numeric_or_radical")),
            "checker_type": str(ac.get("checker", "expression_equivalence_checker")),
            "explanation": f"由距離公式得 $AB=\\sqrt{{({dx})^2+({dy})^2}}={ans}$。",
            "diagnosis_tags": ["distance_formula_reasoning"],
            "metadata": {
                "givens": [f"A=({x1},{y1})", f"B=({x2},{y2})"],
                "target": "AB",
                "derivation": [f"dx={dx}", f"dy={dy}", f"AB={ans}"],
            },
            "source": "gencode_slot_generator",
        }
    raise RuntimeError("two_point_distance_compute_generation_failed")


def _format_slope_display(slope: Fraction) -> str:
    if slope.denominator == 1:
        return str(slope.numerator)
    return f"{slope.numerator}/{slope.denominator}"


def _format_general_linear_equation(a: int, b: int, c: int) -> str:
    terms: list[str] = []

    def _append(coeff: int, var: str) -> None:
        if coeff == 0:
            return
        if not terms:
            if coeff == 1:
                terms.append(var)
            elif coeff == -1:
                terms.append(f"-{var}")
            else:
                terms.append(f"{coeff}{var}")
            return
        if coeff > 0:
            if coeff == 1:
                terms.append(f" + {var}")
            else:
                terms.append(f" + {coeff}{var}")
        elif coeff == -1:
            terms.append(f" - {var}")
        else:
            terms.append(f" - {abs(coeff)}{var}")

    _append(a, "x")
    _append(b, "y")
    if c != 0 or not terms:
        if not terms:
            terms.append(str(c))
        elif c > 0:
            terms.append(f" + {c}")
        else:
            terms.append(f" - {abs(c)}")
    return f"{''.join(terms)} = 0"


def _normalize_linear_equation_coefficients(
    a: Fraction, b: Fraction, c: Fraction
) -> tuple[int, int, int, str]:
    denoms = [a.denominator, b.denominator, c.denominator]
    lcm = 1
    for d in denoms:
        lcm = lcm * d // math.gcd(lcm, d)
    a_int = int(a * lcm)
    b_int = int(b * lcm)
    c_int = int(c * lcm)
    g = math.gcd(math.gcd(abs(a_int), abs(b_int)), abs(c_int))
    if g:
        a_int //= g
        b_int //= g
        c_int //= g
    return a_int, b_int, c_int, _format_general_linear_equation(a_int, b_int, c_int)


def _canonical_line_equation_from_point_slope(
    x1: int, y1: int, slope: Fraction
) -> tuple[int, int, int, str]:
    ax = slope
    by = Fraction(-1, 1)
    c = Fraction(y1, 1) - slope * Fraction(x1, 1)
    return _normalize_linear_equation_coefficients(ax, by, c)


def _canonical_line_equation_from_two_points(
    x1: int, y1: int, x2: int, y2: int
) -> tuple[int, int, int, str]:
    if x1 == x2:
        return _normalize_linear_equation_coefficients(Fraction(1, 1), Fraction(0, 1), Fraction(-x1, 1))
    if y1 == y2:
        return _normalize_linear_equation_coefficients(Fraction(0, 1), Fraction(1, 1), Fraction(-y1, 1))
    slope = Fraction(y2 - y1, x2 - x1)
    return _canonical_line_equation_from_point_slope(x1, y1, slope)


def _canonical_perpendicular_bisector_from_two_points(
    x1: int, y1: int, x2: int, y2: int
) -> tuple[int, int, int, str]:
    mx = Fraction(x1 + x2, 2)
    my = Fraction(y1 + y2, 2)
    dx = x2 - x1
    dy = y2 - y1
    if dx == 0:
        # Vertical segment AB → horizontal bisector y = my
        return _normalize_linear_equation_coefficients(Fraction(0, 1), Fraction(1, 1), Fraction(-my, 1))
    if dy == 0:
        # Horizontal segment AB → vertical bisector x = mx
        return _normalize_linear_equation_coefficients(Fraction(1, 1), Fraction(0, 1), Fraction(-mx, 1))
    # Oblique: direction AB=(dx,dy) is normal to the bisector.
    c = Fraction(-dx, 1) * mx + Fraction(-dy, 1) * my
    return _normalize_linear_equation_coefficients(Fraction(dx, 1), Fraction(dy, 1), c)


def _build_line_equation_slot_payload(
    skill_id: str,
    pt: str,
    spec: dict[str, Any],
    *,
    target_task: str,
    template_variant: str,
    question_text: str,
    canonical: str,
    explanation: str,
    metadata: dict[str, Any],
    diagnosis_tags: list[str],
) -> dict[str, Any]:
    task_family = str(spec.get("task_family", "")).strip() or task_family_for_task(target_task)
    ac = get_answer_contract(spec)
    if not str(ac.get("checker", "")).strip():
        ac = build_line_equation_answer_contract(existing_ac=ac)
    checker = str(ac.get("checker", "linear_equation_equivalent_checker")).strip()
    equivalence = str(
        ac.get("answer_equivalence", ac.get("equivalence_type", "linear_equation_equivalent"))
    ).strip()
    return {
        "skill_id": skill_id,
        "problem_type_id": pt,
        "question_text": question_text,
        "question": question_text,
        "choices": [],
        "answer": canonical,
        "correct_answer": canonical,
        "answer_type": str(ac.get("answer_type", "equation")),
        "checker_type": checker,
        "checker": checker,
        "checker_key": checker,
        "equivalence": equivalence,
        "equivalence_type": equivalence,
        "target_task": target_task,
        "task_family": task_family or LINE_EQUATION_FAMILY,
        "template_variant": template_variant,
        "answer_contract": dict(ac),
        "presentation_mode": "short_answer",
        "explanation": explanation,
        "diagnosis_tags": diagnosis_tags,
        "metadata": metadata,
        "source": "gencode_slot_generator",
    }


def _pick_line_equation_slope(rng: random.Random) -> Fraction:
    if rng.random() < 0.65:
        slope_candidates = [i for i in range(-5, 6) if i != 0]
        return Fraction(rng.choice(slope_candidates), 1)
    numerators = [1, 2, 3, -1, -2, -3]
    denominators = [2, 3]
    slope = Fraction(rng.choice(numerators), rng.choice(denominators))
    return Fraction(1, 2) if slope == 0 else slope


def _slot_line_equation_from_point_slope(
    skill_id: str, pt: str, spec: dict[str, Any], seed: int | None
) -> dict[str, Any]:
    rng = random.Random(seed)
    target_task = str(spec.get("target_task", "write_line_equation_from_point_slope")).strip()

    variants = [
        (
            "given_point_and_slope_find_point_slope_form",
            "已知直線過點 $({x1}, {y1})$，斜率為 ${m}$，求此直線的點斜式方程式。",
        ),
        (
            "given_point_and_slope_find_slope_intercept_form",
            "已知直線過點 $({x1}, {y1})$，斜率為 ${m}$，求此直線的斜截式方程式（$y = mx + b$）。",
        ),
        (
            "given_point_and_slope_find_general_form",
            "已知直線過點 $({x1}, {y1})$，斜率為 ${m}$，求此直線的一般式方程式（$Ax + By + C = 0$）。",
        ),
    ]
    template_variant, template = rng.choice(variants)

    x1 = rng.randint(-8, 8)
    y1 = rng.randint(-8, 8)
    slope = _pick_line_equation_slope(rng)

    m_text = _format_slope_display(slope)
    question_text = template.format(x1=x1, y1=y1, m=m_text)
    a_int, b_int, c_int, canonical = _canonical_line_equation_from_point_slope(x1, y1, slope)
    explanation = (
        f"由點斜式 $y - {y1} = {m_text}(x - {x1})$ 整理，"
        f"可得一般式 ${canonical}$。"
    )

    return _build_line_equation_slot_payload(
        skill_id,
        pt,
        spec,
        target_task=target_task,
        template_variant=template_variant,
        question_text=question_text,
        canonical=canonical,
        explanation=explanation,
        metadata={
            "givens": [f"point=({x1},{y1})", f"slope={m_text}"],
            "target": canonical,
            "template_variant": template_variant,
            "equation_form": template_variant,
            "coefficients": {"A": a_int, "B": b_int, "C": c_int},
            "derivation": [f"y - {y1} = {m_text}(x - {x1})", canonical],
        },
        diagnosis_tags=["line_equation", "point_slope_form", template_variant],
    )


def _slot_line_equation_from_two_points(
    skill_id: str, pt: str, spec: dict[str, Any], seed: int | None
) -> dict[str, Any]:
    rng = random.Random(seed)
    target_task = str(spec.get("target_task", "write_line_equation_from_two_points")).strip()
    variants = [
        (
            "two_points_general_form",
            "已知直線通過兩點 $A({x1}, {y1})$、$B({x2}, {y2})$，請寫出此直線的一個方程式。",
        ),
        (
            "two_points_through_ab",
            "試求通過 $A({x1}, {y1})$、$B({x2}, {y2})$ 兩點的直線方程式。",
        ),
    ]
    template_variant, template = rng.choice(variants)
    for _ in range(200):
        x1, y1 = rng.randint(-8, 8), rng.randint(-8, 8)
        x2, y2 = rng.randint(-8, 8), rng.randint(-8, 8)
        if x1 == x2 and y1 == y2:
            continue
        break
    else:
        x1, y1, x2, y2 = -3, 1, 2, 4
    question_text = template.format(x1=x1, y1=y1, x2=x2, y2=y2)
    a_int, b_int, c_int, canonical = _canonical_line_equation_from_two_points(x1, y1, x2, y2)
    explanation = (
        f"由兩點 $A({x1},{y1})$、$B({x2},{y2})$ 求斜率並整理，"
        f"可得一般式 ${canonical}$。"
    )
    return _build_line_equation_slot_payload(
        skill_id,
        pt,
        spec,
        target_task=target_task,
        template_variant=template_variant,
        question_text=question_text,
        canonical=canonical,
        explanation=explanation,
        metadata={
            "givens": [f"A=({x1},{y1})", f"B=({x2},{y2})"],
            "target": canonical,
            "template_variant": template_variant,
            "coefficients": {"A": a_int, "B": b_int, "C": c_int},
            "derivation": [f"through A and B", canonical],
        },
        diagnosis_tags=["line_equation", "two_points", template_variant],
    )


def _slot_perpendicular_bisector_from_two_points(
    skill_id: str, pt: str, spec: dict[str, Any], seed: int | None
) -> dict[str, Any]:
    rng = random.Random(seed)
    target_task = str(spec.get("target_task", "write_perpendicular_bisector_from_two_points")).strip()
    variants = [
        (
            "perpendicular_bisector_segment",
            "已知兩點 $A({x1}, {y1})$、$B({x2}, {y2})$，請寫出線段 $AB$ 的垂直平分線方程式。",
        ),
        (
            "perpendicular_bisector_equal_distance",
            "平面上有兩點 $A({x1}, {y1})$、$B({x2}, {y2})$。若某直線上的點到 $A$、$B$ 距離相等，請寫出此直線的一個方程式。",
        ),
    ]
    preferred = str(
        spec.get("presentation_variant")
        or spec.get("template_variant")
        or (spec.get("generator_contract") or {}).get("presentation_variant")
        or ""
    ).strip()
    by_id = {vid: (vid, tmpl) for vid, tmpl in variants}
    if preferred in by_id:
        template_variant, template = by_id[preferred]
    else:
        template_variant, template = rng.choice(variants)
    # Mix oblique / horizontal / vertical segments so special cases are covered.
    case = rng.choice(["oblique", "oblique", "oblique", "horizontal", "vertical"])
    for _ in range(240):
        if case == "horizontal":
            y = rng.randint(-8, 8)
            x1, x2 = rng.randint(-8, 8), rng.randint(-8, 8)
            y1 = y2 = y
            if x1 == x2 or (x1 + x2) % 2 != 0:
                continue
        elif case == "vertical":
            x = rng.randint(-8, 8)
            y1, y2 = rng.randint(-8, 8), rng.randint(-8, 8)
            x1 = x2 = x
            if y1 == y2 or (y1 + y2) % 2 != 0:
                continue
        else:
            x1, y1 = rng.randint(-8, 8), rng.randint(-8, 8)
            x2, y2 = rng.randint(-8, 8), rng.randint(-8, 8)
            if x1 == x2 or y1 == y2:
                continue
            if (x1 + x2) % 2 != 0 or (y1 + y2) % 2 != 0:
                continue
        break
    else:
        x1, y1, x2, y2 = -1, 1, 3, -1
    question_text = template.format(x1=x1, y1=y1, x2=x2, y2=y2)
    mx, my = (x1 + x2) // 2, (y1 + y2) // 2
    a_int, b_int, c_int, canonical = _canonical_perpendicular_bisector_from_two_points(x1, y1, x2, y2)
    explanation = (
        f"中點為 $M({mx},{my})$，取 $AB$ 方向向量並作法線，"
        f"可得垂直平分線 ${canonical}$。"
    )
    return _build_line_equation_slot_payload(
        skill_id,
        pt,
        spec,
        target_task=target_task,
        template_variant=template_variant,
        question_text=question_text,
        canonical=canonical,
        explanation=explanation,
        metadata={
            "givens": [f"A=({x1},{y1})", f"B=({x2},{y2})", f"M=({mx},{my})"],
            "target": canonical,
            "template_variant": template_variant,
            "coefficients": {"A": a_int, "B": b_int, "C": c_int},
            "derivation": [f"midpoint=({mx},{my})", canonical],
        },
        diagnosis_tags=["line_equation", "perpendicular_bisector", template_variant],
    )


def _slot_line_equation_from_slope_and_intercept(
    skill_id: str, pt: str, spec: dict[str, Any], seed: int | None
) -> dict[str, Any]:
    rng = random.Random(seed)
    target_task = str(spec.get("target_task", "write_line_equation_from_slope_and_intercept")).strip()
    use_x_intercept = rng.random() < 0.5
    slope = _pick_line_equation_slope(rng)
    m_text = _format_slope_display(slope)
    if use_x_intercept:
        intercept = rng.randint(-8, 8)
        if intercept == 0:
            intercept = 5
        template_variant = "slope_with_x_intercept"
        question_text = (
            f"已知直線斜率為 ${m_text}$，且 $x$ 截距為 ${intercept}$，"
            "請寫出此直線的一個方程式。"
        )
        x1, y1 = intercept, 0
    else:
        intercept = rng.randint(-8, 8)
        template_variant = "slope_with_y_intercept"
        question_text = (
            f"已知直線斜率為 ${m_text}$，且 $y$ 截距為 ${intercept}$，"
            "請寫出此直線的一個方程式。"
        )
        x1, y1 = 0, intercept
    a_int, b_int, c_int, canonical = _canonical_line_equation_from_point_slope(x1, y1, slope)
    explanation = (
        f"由斜率 ${m_text}$ 與截距條件得通過點 $({x1},{y1})$，"
        f"整理得一般式 ${canonical}$。"
    )
    return _build_line_equation_slot_payload(
        skill_id,
        pt,
        spec,
        target_task=target_task,
        template_variant=template_variant,
        question_text=question_text,
        canonical=canonical,
        explanation=explanation,
        metadata={
            "givens": [f"slope={m_text}", f"intercept_point=({x1},{y1})", f"intercept_axis={'x' if use_x_intercept else 'y'}"],
            "target": canonical,
            "template_variant": template_variant,
            "coefficients": {"A": a_int, "B": b_int, "C": c_int},
            "derivation": [f"point=({x1},{y1})", f"slope={m_text}", canonical],
        },
        diagnosis_tags=["line_equation", "slope_intercept", template_variant],
    )


def _slot_triangle_median_line_from_vertices(
    skill_id: str, pt: str, spec: dict[str, Any], seed: int | None
) -> dict[str, Any]:
    rng = random.Random(seed)
    target_task = str(spec.get("target_task", "write_triangle_median_line_from_vertices")).strip()
    through_labels = ("A", "B", "C")
    through = rng.choice(through_labels)
    template_variant = rng.choice(
        [
            "triangle_median_through_vertex",
            "triangle_median_area_bisector",
            "triangle_median_coordinate_plane",
        ]
    )
    for _ in range(200):
        ax, ay = rng.randint(-8, 8), rng.randint(-8, 8)
        bx, by = rng.randint(-8, 8), rng.randint(-8, 8)
        cx, cy = rng.randint(-8, 8), rng.randint(-8, 8)
        det = (bx - ax) * (cy - ay) - (cx - ax) * (by - ay)
        if det == 0:
            continue
        coords = {"A": (ax, ay), "B": (bx, by), "C": (cx, cy)}
        opposite = [label for label in through_labels if label != through]
        p1 = coords[opposite[0]]
        p2 = coords[opposite[1]]
        if (p1[0] + p2[0]) % 2 != 0 or (p1[1] + p2[1]) % 2 != 0:
            continue
        break
    else:
        ax, ay, bx, by, cx, cy = 8, -4, 4, 2, 2, -2
        through = "B"
        coords = {"A": (ax, ay), "B": (bx, by), "C": (cx, cy)}
        opposite = ["A", "C"]
        p1, p2 = coords["A"], coords["C"]
    vx, vy = coords[through]
    mx, my = (p1[0] + p2[0]) // 2, (p1[1] + p2[1]) // 2
    if template_variant == "triangle_median_area_bisector":
        question_text = (
            f"設三角形 $ABC$ 的頂點為 $A({ax}, {ay})$、$B({bx}, {by})$、$C({cx}, {cy})$。"
            f"請寫出過頂點 ${through}$ 且將三角形 $ABC$ 面積平分的直線方程式。"
        )
    elif template_variant == "triangle_median_coordinate_plane":
        question_text = (
            f"在坐標平面上，三角形 $ABC$ 的頂點分別為 $A({ax}, {ay})$、$B({bx}, {by})$、$C({cx}, {cy})$。"
            f"求過點 ${through}({vx}, {vy})$ 並將三角形面積分成相等兩部分的直線方程式。"
        )
    else:
        question_text = (
            f"已知三角形 $ABC$ 的頂點為 $A({ax}, {ay})$、$B({bx}, {by})$、$C({cx}, {cy})$。"
            f"若直線通過點 ${through}({vx}, {vy})$ 並將三角形 $ABC$ 的面積平分，請寫出此直線方程式。"
        )
    a_int, b_int, c_int, canonical = _canonical_line_equation_from_two_points(vx, vy, mx, my)
    explanation = (
        f"對邊中點為 $M({mx},{my})$，中線為 ${through}M$，"
        f"整理得一般式 ${canonical}$。"
    )
    return _build_line_equation_slot_payload(
        skill_id,
        pt,
        spec,
        target_task=target_task,
        template_variant=template_variant,
        question_text=question_text,
        canonical=canonical,
        explanation=explanation,
        metadata={
            "givens": [
                f"A=({ax},{ay})",
                f"B=({bx},{by})",
                f"C=({cx},{cy})",
                f"through={through}",
                f"M=({mx},{my})",
            ],
            "target": canonical,
            "template_variant": template_variant,
            "coefficients": {"A": a_int, "B": b_int, "C": c_int},
            "derivation": [f"median {through}M", canonical],
        },
        diagnosis_tags=["line_equation", "triangle_median", template_variant],
    )


def _slot_division_point_coordinates(
    skill_id: str, pt: str, spec: dict[str, Any], seed: int | None
) -> dict[str, Any]:
    target = str(spec.get("target_task", "")).strip()
    if not is_division_point_target_task(target):
        raise RuntimeError(f"division_point_slot_unsupported_target:{target}")
    return generate_division_point_payload(skill_id, pt, spec, seed)


def _slot_linear_triangle_median_compute(
    skill_id: str, pt: str, spec: dict[str, Any], seed: int | None
) -> dict[str, Any]:
    rng = random.Random(f"{seed}|triangle_median|{pt}")
    ac = get_answer_contract(spec)
    answer_family = answer_type_family(str(ac.get("answer_type", "")))

    def _fmt_fraction(value: Fraction) -> str:
        return str(value.numerator) if value.denominator == 1 else f"{value.numerator}/{value.denominator}"

    def _sqrt_fraction(value: Fraction) -> tuple[str, bool]:
        numerator_root = math.isqrt(value.numerator)
        denominator_root = math.isqrt(value.denominator)
        if numerator_root * numerator_root == value.numerator and denominator_root * denominator_root == value.denominator:
            return _fmt_fraction(Fraction(numerator_root, denominator_root)), True
        return f"\\sqrt{{{_fmt_fraction(value)}}}", False

    for _ in range(200):
        ax, ay = rng.randint(-8, 8), rng.randint(-8, 8)
        bx, by = rng.randint(-8, 8), rng.randint(-8, 8)
        cx, cy = rng.randint(-8, 8), rng.randint(-8, 8)
        determinant = (bx - ax) * (cy - ay) - (cx - ax) * (by - ay)
        if determinant == 0:
            continue
        mx = Fraction(bx + cx, 2)
        my = Fraction(by + cy, 2)
        dx = mx - ax
        dy = my - ay
        distance_squared = dx * dx + dy * dy
        answer, is_rational = _sqrt_fraction(distance_squared)
        if answer_family == "numeric" and (not is_rational or "/" in answer):
            continue
        break
    else:
        raise RuntimeError("triangle_median_generation_failed")

    question = (
        "在平面直角坐標系中，已知三角形 ABC 的三個頂點坐標分別為 "
        f"$A({ax},{ay})$、$B({bx},{by})$、$C({cx},{cy})$。"
        "若 $M$ 為線段 $BC$ 的中點，請先使用中點公式，再求頂點 $A$ 到對邊中點 "
        "$M$ 的中線線段 $\\overline{AM}$ 長度。"
    )
    explanation = (
        f"由中點公式得 $M=({_fmt_fraction(mx)},{_fmt_fraction(my)})$。"
        f"再由兩點距離公式得 $\\overline{{AM}}={answer}$。"
    )
    checker = str(ac.get("checker") or ac.get("checker_key") or "expression_equivalence_checker").strip()
    return {
        "skill_id": skill_id,
        "problem_type_id": pt,
        "question_text": question,
        "question": question,
        "choices": [],
        "answer": answer,
        "correct_answer": answer,
        "answer_type": str(ac.get("answer_type") or "numeric_or_radical"),
        "checker_type": checker,
        "checker": checker,
        "explanation": explanation,
        "diagnosis_tags": ["midpoint_coordinates", "triangle_median", "distance_formula"],
        "metadata": {
            "givens": [
                {"type": "coordinate_point", "text": f"A({ax},{ay})", "variables": []},
                {"type": "coordinate_point", "text": f"B({bx},{by})", "variables": []},
                {"type": "coordinate_point", "text": f"C({cx},{cy})", "variables": []},
            ],
            "target": "median_length",
            "derivation": [
                f"M=({_fmt_fraction(mx)},{_fmt_fraction(my)})",
                f"AM^2={_fmt_fraction(distance_squared)}",
                f"AM={answer}",
            ],
            "problem_type_id": pt,
            "template_slot": "linear_triangle_median_compute",
        },
        "source": "gencode_slot_generator",
    }


def _linear_expression(slope: int, intercept: int, variable: str = "x") -> str:
    slope_term = variable if slope == 1 else f"-{variable}" if slope == -1 else f"{slope}{variable}"
    if intercept == 0:
        return slope_term
    sign = "+" if intercept > 0 else "-"
    return f"{slope_term}{sign}{abs(intercept)}"


def _function_value_choice_requested(spec: dict[str, Any], ac: dict[str, Any]) -> bool:
    gc = spec.get("generator_contract") if isinstance(spec.get("generator_contract"), dict) else {}
    pt_key = str(spec.get("problem_type_id", "")).strip().lower()
    target_task = str(spec.get("target_task", "")).strip().lower()
    answer_type = str(ac.get("answer_type", "")).strip()
    return bool(
        answer_type_family(answer_type) == "single_choice"
        or "choice" in pt_key
        or target_task == "interpret_function_notation"
        or bool(ac.get("source_has_choices"))
        or bool(gc.get("has_choices"))
    )


def _function_value_application_requested(spec: dict[str, Any], ac: dict[str, Any]) -> bool:
    gc = spec.get("generator_contract") if isinstance(spec.get("generator_contract"), dict) else {}
    pt_key = str(spec.get("problem_type_id", "")).strip().lower()
    target_task = str(spec.get("target_task", "")).strip().lower()
    answer_type = str(ac.get("answer_type", "")).strip()
    checker = str(ac.get("checker") or ac.get("checker_key") or "").strip()
    return bool(
        "application" in pt_key
        or "word_problem" in pt_key
        or pt_key.startswith("expression_evaluate_function_value")
        or (
            target_task == "evaluate_function_value"
            and bool(gc.get("contextual_application"))
            and (answer_type == "expression" or checker == "expression_checker")
        )
    )


def _slot_linear_function_two_point_choice(
    skill_id: str, pt: str, spec: dict[str, Any], seed: int | None
) -> dict[str, Any]:
    rng = random.Random(seed)
    ac = get_answer_contract(spec)
    slope = rng.choice([i for i in range(-5, 6) if i != 0])
    intercept = rng.randint(-8, 8)
    x1 = rng.randint(-5, 2)
    x2 = rng.randint(x1 + 1, 7)
    y1 = slope * x1 + intercept
    y2 = slope * x2 + intercept
    correct = f"$f(x)={_linear_expression(slope, intercept)}$"
    wrong_candidates = [
        f"$f(x)={_linear_expression(-slope, intercept)}$",
        f"$f(x)={_linear_expression(slope, intercept + 1)}$",
        f"$f(x)={_linear_expression(slope, intercept - 1)}$",
        f"$f(x)={_linear_expression(slope + 1 if slope != -1 else slope - 1, intercept)}$",
    ]
    wrongs: list[str] = []
    for candidate in wrong_candidates:
        if candidate != correct and candidate not in wrongs:
            wrongs.append(candidate)
    choice_contract = dict(ac)
    choice_contract.update(
        {
            "answer_type": "single_choice",
            "answer_shape": "choice_label",
            "answer_equivalence": "choice_label",
            "equivalence_type": "choice_label",
            "checker": "choice_label_checker",
            "checker_key": "choice_label_checker",
            "choices_required": True,
            "choice_count": 4,
            "correct_choice_count": 1,
            "frontend_render_choices": True,
        }
    )
    spec["answer_contract"] = choice_contract
    payload = _build_choice_payload(
        skill_id,
        pt,
        (
            f"已知線型函數 $f(x)=ax+b$ 的圖形通過點 $({x1},{y1})$ 與點 $({x2},{y2})$，"
            "請利用兩點條件聯立求出斜率與截距，並選出正確的函數關係式。"
        ),
        correct,
        wrongs,
        answer_type="single_choice",
        checker_type="choice_label_checker",
        metadata={
            "givens": [f"f({x1})={y1}", f"f({x2})={y2}"],
            "target": "f(x)=ax+b",
            "derivation": [
                f"{slope}=({y2}-{y1})/({x2}-{x1})",
                f"{intercept}={y1}-{slope}*({x1})",
                correct,
            ],
            "problem_type_id": pt,
            "template_slot": "linear_function_two_point_choice",
            "scenario": "two_point_linear_function_choice",
        },
        diagnosis_tags=["linear_function_two_point_system", "slope_intercept_reasoning"],
        explanation=f"由兩點可得斜率為 {slope}，再代回任一點得到截距為 {intercept}，所以 {correct}。",
        seed=seed,
    )
    payload["answer_contract"] = choice_contract
    payload["checker"] = "choice_label_checker"
    return payload


def _slot_linear_function_contextual_word_problem(
    skill_id: str, pt: str, spec: dict[str, Any], seed: int | None
) -> dict[str, Any]:
    rng = random.Random(seed)
    ac = get_answer_contract(spec)
    answer_type = str(ac.get("answer_type", "")).strip()
    checker = str(ac.get("checker") or ac.get("checker_key") or "").strip()
    scenario = rng.choice(["fuel_remaining", "mobile_plan", "mileage_subscription"])
    expression_answer = answer_type == "expression" or checker == "expression_checker"
    if scenario == "fuel_remaining":
        initial = rng.randint(45, 75)
        rate = rng.randint(1, 4)
        query_x = rng.randint(4, 10)
        expression = _linear_expression(-rate, initial)
        evaluated = initial - rate * query_x
        stem = (
            f"某輛汽車油箱原有 {initial} 公升汽油，之後每行駛 10 公里固定消耗 {rate} 公升。"
            f"若以 $x$ 表示已行駛的 10 公里數，$f(x)$ 表示剩餘油量，"
            + ("請寫出線型函數 $f(x)$ 的關係式。" if expression_answer else f"請求行駛 {query_x * 10} 公里後的剩餘油量。")
        )
        givens = [f"initial={initial}", f"rate={rate}", f"x={query_x}"]
    elif scenario == "mobile_plan":
        base_fee = rng.choice([199, 299, 399, 499])
        unit_fee = rng.randint(2, 6)
        query_x = rng.randint(10, 40)
        expression = _linear_expression(unit_fee, base_fee)
        evaluated = base_fee + unit_fee * query_x
        stem = (
            f"某手機方案每月基本費為 {base_fee} 元，超過基本額度後每增加 1 分鐘需加收 {unit_fee} 元。"
            f"若以 $x$ 表示超額分鐘數，$f(x)$ 表示當月總費用，"
            + ("請寫出線型函數 $f(x)$ 的關係式。" if expression_answer else f"請求超額使用 {query_x} 分鐘時的總費用。")
        )
        givens = [f"base_fee={base_fee}", f"unit_fee={unit_fee}", f"x={query_x}"]
    else:
        base_mileage = rng.randint(80, 150)
        per_km = rng.randint(2, 5)
        query_x = rng.randint(20, 120)
        expression = _linear_expression(per_km, base_mileage)
        evaluated = base_mileage + per_km * query_x
        stem = (
            f"某訂閱制租車方案每月含 {base_mileage} 公里基本里程，超額後每公里加收 {per_km} 元。"
            f"若以 $x$ 表示超額公里數，$f(x)$ 表示當月額外里程費用，"
            + ("請寫出線型函數 $f(x)$ 的關係式。" if expression_answer else f"請求超額行駛 {query_x} 公里時的額外費用。")
        )
        givens = [f"base_mileage={base_mileage}", f"per_km={per_km}", f"x={query_x}"]
    answer = expression if expression_answer else str(evaluated)
    checker_type = "expression_checker" if expression_answer else "numeric_checker"
    return {
        "skill_id": skill_id,
        "problem_type_id": pt,
        "question_text": stem,
        "question": stem,
        "choices": [],
        "answer": answer,
        "correct_answer": answer,
        "answer_type": "expression" if expression_answer else "numeric",
        "checker_type": checker_type,
        "checker": checker_type,
        "answer_contract": dict(ac),
        "explanation": f"依題意建立線型函數 $f(x)={expression}$。",
        "diagnosis_tags": ["linear_function_contextual_application", scenario],
        "metadata": {
            "givens": givens,
            "target": "f(x)" if expression_answer else f"f({query_x})",
            "derivation": [f"f(x)={expression}", f"f({query_x})={evaluated}"],
            "problem_type_id": pt,
            "template_slot": "linear_function_contextual_word_problem",
            "scenario": scenario,
        },
        "source": "gencode_slot_generator",
    }


def _fmt_signed_int(value: int) -> str:
    return f"+{value}" if value > 0 else str(value)


# ── Raw formula helpers (no $...$ — for metadata/derivation/internal use) ────

def _quadratic_vertex_form(a: int, h: int, k: int) -> str:
    """Raw vertex-form string without $...$ (metadata / checker use)."""
    x_term = "(x)" if h == 0 else f"(x-{h})" if h > 0 else f"(x+{abs(h)})"
    tail = "" if k == 0 else _fmt_signed_int(k)
    if a == 1:
        return f"y={x_term}^2{tail}"
    if a == -1:
        return f"y=-{x_term}^2{tail}"
    return f"y={a}{x_term}^2{tail}"


def _quadratic_standard_form_from_vertex(a: int, h: int, k: int) -> str:
    """Raw standard-form string without $...$ (metadata / checker use)."""
    b = -2 * a * h
    c = a * h * h + k
    parts = [f"y={a}x^2"]
    if b:
        parts.append(_fmt_signed_int(b) + "x")
    if c:
        parts.append(_fmt_signed_int(c))
    return "".join(parts)


# ── Display formula helpers ($...$ wrapped — for student-facing fields) ───────

def _display_math(raw: str) -> str:
    """Wrap a raw formula string in $...$ for student-facing display."""
    return f"${raw}$"


def _quadratic_vertex_form_display(a: int, h: int, k: int) -> str:
    """Display vertex-form with $...$ (question_text / choices / explanation)."""
    return _display_math(_quadratic_vertex_form(a, h, k))


def _quadratic_standard_form_display(a: int, h: int, k: int) -> str:
    """Display standard-form with $...$ (question_text / choices / explanation)."""
    return _display_math(_quadratic_standard_form_from_vertex(a, h, k))


# ── Chinese-language phrase helpers ──────────────────────────────────────────

def _shift_phrase_zh(h: int, k: int) -> str:
    """Chinese description of 2-D translation e.g. '向左 2、向上 3'."""
    if h == 0 and k == 0:
        return "不移動"
    parts: list[str] = []
    if h != 0:
        parts.append(f"向右 {h}" if h > 0 else f"向左 {abs(h)}")
    if k != 0:
        parts.append(f"向上 {k}" if k > 0 else f"向下 {abs(k)}")
    return "、".join(parts)


def _vertical_shift_phrase_zh(k: int) -> str:
    """Chinese description of vertical-only translation e.g. '向上 5'."""
    return f"向上 {k}" if k > 0 else f"向下 {abs(k)}"


def _extreme_phrase_zh(a: int, k: int) -> str:
    """Chinese extreme-value description e.g. '最大值為 k' or '最小值為 k'."""
    return f"最大值為 {k}" if a < 0 else f"最小值為 {k}"


def _vertex_axis_option_zh(
    vertex: tuple[int, int], axis_x: int, extreme_zh: str
) -> str:
    """Chinese choice-option text: '頂點 (h,k)，對稱軸 $x=axis_x$，最小值為 k'."""
    return f"頂點 ({vertex[0]},{vertex[1]})，對稱軸 $x={axis_x}$，{extreme_zh}"


def _quadratic_standard_form_from_abc(a: int, b: int, c: int) -> str:
    """Raw standard-form y=ax^2+bx+c without $...$."""
    if a == 1:
        head = "y=x^2"
    elif a == -1:
        head = "y=-x^2"
    else:
        head = f"y={a}x^2"
    parts = [head]
    if b:
        parts.append(_fmt_signed_int(b) + "x")
    if c:
        parts.append(_fmt_signed_int(c))
    return "".join(parts)


def _quadratic_standard_form_display_from_abc(a: int, b: int, c: int) -> str:
    return _display_math(_quadratic_standard_form_from_abc(a, b, c))


def _resolve_rational_scalar_answer(value: Fraction) -> int | Fraction:
    return int(value) if value.denominator == 1 else value


def _requires_vertex_rational_compute(spec: dict[str, Any], pt: str) -> bool:
    """True when vertex/extremum task must emit rational short_answer (not choice labels)."""
    if pt == "integer_compute_quadratic_vertex":
        return True
    target = str(spec.get("target_task", "")).strip()
    if target != "compute_quadratic_vertex":
        return False
    ac = get_answer_contract(spec)
    pm = str(ac.get("presentation_mode", "")).strip()
    at = str(ac.get("answer_type", "")).strip()
    if pm != "short_answer":
        return False
    return at in RATIONAL_TYPES or at in {"integer", "numeric"} or answer_type_family(at) == "fraction"


def _resolve_slot_difficulty(spec: dict[str, Any], default: str = "level_1") -> str:
    gc = spec.get("generator_contract")
    if isinstance(gc, dict):
        slots = gc.get("parameter_slots")
        if isinstance(slots, dict):
            diff = str(slots.get("difficulty", "")).strip()
            if diff:
                mapping = {"easy": "level_1", "medium": "level_2", "hard": "level_3"}
                return mapping.get(diff, diff)
        schema = gc.get("parameter_schema")
        if isinstance(schema, dict):
            diff_cfg = schema.get("difficulty_level")
            if isinstance(diff_cfg, dict):
                choices = diff_cfg.get("choices")
                if isinstance(choices, list) and choices:
                    return str(choices[0]).strip()
    return default


def _slot_quadratic_vertex_extremum_rational(seed: int, difficulty: str = "level_1", *, require_integer: bool = False) -> dict[str, Any]:
    """SOP v0.3.2 獨立算力插槽：用 Fraction 精確計算極值，合約要求整數時保證整數極值。"""
    _ = difficulty
    a, b, c, k_frac = _sample_quadratic_vertex_coefficients(seed, require_integer=require_integer)
    resolved_answer = int(k_frac) if k_frac.denominator == 1 else k_frac
    extremum_word = "最大值" if a < 0 else "最小值"
    equation = _quadratic_standard_form_display_from_abc(a, b, c)

    return {
        "question_text": f"已知二次函數 {equation}，試求此二次函數的{extremum_word}為何？",
        "answer": resolved_answer,
        "correct_answer": resolved_answer,
        "choices": [],
        "checker_key": "integer_checker" if require_integer else "rational_checker",
        "equivalence_type": "numeric_exact" if require_integer else "rational_equivalent",
        "presentation_mode": "short_answer",
        "metadata": {
            "givens": {"a": a, "b": b, "c": c},
            "target": "vertex_extremum",
            "derivation": ["Computed via vertex formula k = (4ac - b^2)/4a"],
        },
    }


def _sample_quadratic_vertex_coefficients(
    seed: int,
    *,
    require_integer: bool = False,
) -> tuple[int, int, int, Fraction]:
    """Deterministic coefficient sampling with optional integer-extremum guarantee."""
    if require_integer:
        rng = random.Random(f"{seed}|quad_vertex|constructive")
        for attempt in range(256):
            sub = random.Random(f"{seed}|quad_vertex|constructive|{attempt}")
            a = sub.choice([x for x in range(-4, 5) if x != 0])
            h = sub.randint(-5, 5)
            k = sub.randint(-12, 12)
            b = -2 * a * h
            c = k + a * h * h
            k_frac = Fraction(4 * a * c - b * b, 4 * a)
            if k_frac.denominator == 1:
                return a, b, c, k_frac
        a, h, k = 1, 2, 3
        b = -2 * a * h
        c = k + a * h * h
        return a, b, c, Fraction(k)

    rng = random.Random(seed)
    for attempt in range(128):
        sub = random.Random(f"{seed}|quad_vertex|{attempt}")
        a = sub.choice([x for x in range(-4, 5) if x != 0])
        b = sub.choice([x for x in range(-6, 7) if x % 2 == 0])
        c = sub.randint(-10, 10)
        k_frac = Fraction(4 * a * c - b * b, 4 * a)
        return a, b, c, k_frac
    a, b, c = 1, -4, 1
    return a, b, c, Fraction(0)


def _contract_checker_and_type(spec: dict[str, Any], core_payload: dict[str, Any]) -> tuple[str, str, str]:
    ac = dict(get_answer_contract(spec))
    checker = str(
        ac.get("checker")
        or ac.get("checker_key")
        or core_payload.get("checker_key")
        or core_payload.get("checker")
        or "integer_checker"
    ).strip()
    answer_type = str(ac.get("answer_type") or ("integer" if checker == "integer_checker" else "rational")).strip()
    equivalence = str(
        ac.get("equivalence_type")
        or ac.get("answer_equivalence")
        or core_payload.get("equivalence_type")
        or ("numeric_exact" if answer_type == "integer" else "rational_equivalent")
    ).strip()
    return checker, answer_type, equivalence


def _finalize_quadratic_vertex_extremum_payload(
    core_payload: dict[str, Any],
    *,
    skill_id: str,
    problem_type_id: str,
    spec: dict[str, Any],
    seed: int | None,
    force_direct_formula: bool = False,
) -> dict[str, Any]:
    ac = dict(get_answer_contract(spec))
    checker, answer_type, equivalence = _contract_checker_and_type(spec, core_payload)
    ac["checker"] = checker
    ac["checker_key"] = checker
    ac["selected_checker"] = checker
    ac["answer_type"] = answer_type
    ac["answer_equivalence"] = equivalence
    ac["equivalence_type"] = equivalence
    ac["presentation_mode"] = "short_answer"
    ac["choices_required"] = False

    givens = dict((core_payload.get("metadata") or {}).get("givens") or {})
    a_val = int(givens.get("a", 1))
    b_val = int(givens.get("b", 0))
    c_val = int(givens.get("c", 0))
    k_fraction = Fraction(4 * a_val * c_val - b_val * b_val, 4 * a_val)
    h_fraction = Fraction(-b_val, 2 * a_val)
    extreme_label = "最小值" if a_val > 0 else "最大值"
    resolved_numeric_answer = core_payload.get("correct_answer", core_payload.get("answer"))

    stem = str(core_payload.get("question_text") or "").strip()
    use_literacy = (
        not force_direct_formula
        and should_use_literacy_scenario(skill_id, problem_type_id)
        and random.Random(f"{seed}|quadratic_extremum_mode|{problem_type_id}").random() < 0.6
    )
    scenario_meta = "direct_standard_form"
    if use_literacy:
        scenario_id, template = pick_quadratic_extremum_scenario(seed=seed, problem_type_id=problem_type_id)
        equation_display = _quadratic_standard_form_display_from_abc(a_val, b_val, c_val)
        stem = build_quadratic_extremum_literacy_stem(
            equation_display=equation_display,
            extreme_label=extreme_label,
            template=template,
        )
        scenario_meta = scenario_id

    h_text = str(int(h_fraction)) if h_fraction.denominator == 1 else f"{h_fraction.numerator}/{h_fraction.denominator}"
    k_text = (
        str(resolved_numeric_answer)
        if isinstance(resolved_numeric_answer, int)
        else f"{resolved_numeric_answer.numerator}/{resolved_numeric_answer.denominator}"
    )
    explanation = (
        f"頂點橫座標 $h=-b/(2a)={h_text}$，"
        f"{extreme_label} $k=(4ac-b^2)/(4a)={k_text}$。"
    )

    metadata = dict(core_payload.get("metadata") or {})
    metadata.update(
        {
            "template_slot": "quadratic_vertex_extremum_rational",
            "template_variant": scenario_meta,
            "problem_type_id": problem_type_id,
            "scenario_id": scenario_meta,
            "routing_track": "formula_rational",
            "derivation": [
                f"h={h_fraction}",
                f"k={k_fraction}",
                "Step 1: Computed via vertex formula k = (4ac - b^2)/4a",
            ],
        }
    )

    return {
        "skill_id": skill_id,
        "problem_type_id": problem_type_id,
        "question_text": stem,
        "question": stem,
        "choices": [],
        "answer": resolved_numeric_answer,
        "correct_answer": resolved_numeric_answer,
        "answer_type": answer_type,
        "checker_type": checker,
        "checker": checker,
        "checker_key": checker,
        "equivalence_type": equivalence,
        "answer_contract": ac,
        "presentation_mode": "short_answer",
        "explanation": explanation,
        "diagnosis_tags": ["quadratic_vertex", "quadratic_extreme", "vertex_formula"],
        "metadata": metadata,
        "source": "gencode_slot_generator",
    }


def _finalize_quadratic_extremum_application_payload(
    core_payload: dict[str, Any],
    *,
    skill_id: str,
    problem_type_id: str,
    spec: dict[str, Any],
) -> dict[str, Any]:
    resolved_answer = core_payload.get("correct_answer", core_payload.get("answer"))
    stem = str(core_payload.get("question_text") or "").strip()
    metadata = dict(core_payload.get("metadata") or {})
    givens = dict(metadata.get("givens") or {})
    scenario_type = str(givens.get("scenario_type", "application")).strip()

    if str(core_payload.get("answer_type") or "") == "multi_part" or isinstance(resolved_answer, dict):
        checker = "multi_part_answer_checker"
        answer_type = "multi_part"
        equivalence = "multi_part_answer"
        ac = dict(core_payload.get("answer_contract") or get_answer_contract(spec))
        ac.update(
            {
                "checker": checker,
                "checker_key": checker,
                "selected_checker": checker,
                "answer_type": answer_type,
                "answer_equivalence": equivalence,
                "equivalence_type": equivalence,
                "presentation_mode": "short_answer",
                "choices_required": False,
            }
        )
        ans_text = "；".join(str(v) for v in dict(resolved_answer).values()) if isinstance(resolved_answer, dict) else str(resolved_answer)
        explanation = (
            f"將{scenario_type}應用題轉化為二次函數極值模型後，"
            f"依序求得 {ans_text}。"
        )
        metadata.update(
            {
                "template_slot": "quadratic_extremum_application",
                "template_variant": scenario_type,
                "problem_type_id": problem_type_id,
                "routing_track": "application_scenario_multi_part",
            }
        )
        return {
            "skill_id": skill_id,
            "problem_type_id": problem_type_id,
            "question_text": stem,
            "question": stem,
            "choices": [],
            "answer": resolved_answer,
            "correct_answer": resolved_answer,
            "answer_type": answer_type,
            "checker_type": checker,
            "checker": checker,
            "checker_key": checker,
            "equivalence_type": equivalence,
            "answer_contract": ac,
            "explanation": explanation,
            "metadata": metadata,
            "source": "gencode_slot_generator",
        }

    ac = dict(get_answer_contract(spec))
    checker, answer_type, equivalence = _contract_checker_and_type(spec, core_payload)
    ac["checker"] = checker
    ac["checker_key"] = checker
    ac["selected_checker"] = checker
    ac["answer_type"] = answer_type
    ac["answer_equivalence"] = equivalence
    ac["equivalence_type"] = equivalence
    ac["presentation_mode"] = "short_answer"
    ac["choices_required"] = False

    resolved_numeric_answer = resolved_answer
    ans_text = format_answer_example_text(resolved_numeric_answer)
    explanation = (
        f"將{scenario_type}應用題轉化為二次函數極值模型後，"
        f"可得最值為 {ans_text}。"
    )
    metadata.update(
        {
            "template_slot": "quadratic_extremum_application",
            "template_variant": scenario_type,
            "problem_type_id": problem_type_id,
            "routing_track": "application_scenario",
        }
    )

    return {
        "skill_id": skill_id,
        "problem_type_id": problem_type_id,
        "question_text": stem,
        "question": stem,
        "choices": [],
        "answer": resolved_numeric_answer,
        "correct_answer": resolved_numeric_answer,
        "answer_type": answer_type,
        "checker_type": checker,
        "checker": checker,
        "checker_key": checker,
        "equivalence_type": equivalence,
        "answer_contract": ac,
        "presentation_mode": "short_answer",
        "explanation": explanation,
        "diagnosis_tags": ["quadratic_vertex", "quadratic_extreme", "application_modeling"],
        "metadata": metadata,
        "source": "gencode_slot_generator",
    }


def _requires_integer_vertex_answer(spec: dict[str, Any]) -> bool:
    ac = get_answer_contract(spec)
    checker = str(ac.get("checker") or ac.get("checker_key") or "").strip()
    answer_type = str(ac.get("answer_type") or "").strip()
    return checker == "integer_checker" or answer_type == "integer"


def _slot_quadratic_vertex_extremum_rational_runtime(
    skill_id: str, pt: str, spec: dict[str, Any], seed: int | None
) -> dict[str, Any]:
    difficulty = _resolve_slot_difficulty(spec)
    core = _slot_quadratic_vertex_extremum_rational(
        seed if seed is not None else 0,
        difficulty,
        require_integer=_requires_integer_vertex_answer(spec),
    )
    return _finalize_quadratic_vertex_extremum_payload(
        core,
        skill_id=skill_id,
        problem_type_id=pt,
        spec=spec,
        seed=seed,
    )


def _make_quadratic_choice_options_zh(
    h: int, k: int, a: int
) -> tuple[str, list[str]]:
    """
    Build correct option + 3 unique wrong options in Chinese.
    Uses a cascade of 8 deterministic candidate distractors to guarantee
    no duplicates even when h=0 or k=0.
    """
    correct_ext = _extreme_phrase_zh(a, k)
    correct = _vertex_axis_option_zh((h, k), h, correct_ext)
    seen: set[str] = {correct}

    def opt(vh: int, vk: int, ax: int, ea: int, ek: int) -> str:
        return _vertex_axis_option_zh((vh, vk), ax, _extreme_phrase_zh(ea, ek))

    candidates = [
        opt(-h,    k,    -h,    a,      k),       # flip vertex/axis sign
        opt(h,    -k,     h,    a,     -k),       # flip k sign
        opt(h + 1, k,   h + 1, -a,     k),       # offset h, flip a-sign
        opt(h,    k + 1,  h,    a,    k + 1),    # offset k up
        opt(h - 1, k,   h - 1,  a,     k),       # offset h the other way
        opt(h,    k - 1,  h,    a,    k - 1),    # offset k down
        opt(h + 2, k,   h + 2,  a,     k),       # larger h offset
        opt(h,    k + 2,  h,    a,    k + 2),    # larger k offset
    ]

    wrongs: list[str] = []
    for c in candidates:
        if c not in seen:
            seen.add(c)
            wrongs.append(c)
        if len(wrongs) == 3:
            break

    return correct, wrongs


# ── Legacy English helpers (kept for backward compatibility, not used in slots) ─

def _shift_phrase(h: int, k: int) -> str:
    horizontal = "none" if h == 0 else f"right {h}" if h > 0 else f"left {abs(h)}"
    vertical = "none" if k == 0 else f"up {k}" if k > 0 else f"down {abs(k)}"
    return f"{horizontal}, {vertical}"


def _extreme_phrase(a: int, k: int) -> str:
    return f"maximum {k}" if a < 0 else f"minimum {k}"


def _vertex_axis_option(vertex: tuple[int, int], axis_x: int, extreme: str) -> str:
    return f"vertex ({vertex[0]},{vertex[1]}), axis x={axis_x}, {extreme}"


def _format_linear_factor(p: int, q: int) -> str:
    if p == 1:
        coeff = "x"
    elif p == -1:
        coeff = "-x"
    else:
        coeff = f"{p}x"
    if q == 0:
        return f"({coeff})"
    sign = "+" if q > 0 else "-"
    return f"({coeff}{sign}{abs(q)})"


def _format_quadratic_trinomial_latex(a: int, b: int, c: int) -> str:
    parts: list[str] = []
    if a == 1:
        parts.append("x^2")
    elif a == -1:
        parts.append("-x^2")
    else:
        parts.append(f"{a}x^2")
    if b != 0:
        sign = "+" if b > 0 else "-"
        parts.append(f"{sign}{abs(b)}x")
    if c != 0:
        sign = "+" if c > 0 else "-"
        parts.append(f"{sign}{abs(c)}")
    return "".join(parts)


def _slot_factor_quadratic_by_cross_multiplication(
    skill_id: str, pt: str, spec: dict[str, Any], seed: int | None
) -> dict[str, Any]:
    rng = random.Random(f"{seed}|factor_cross|{pt}")
    variants = ["monic", "general", "leading_negative"]
    template_variant = rng.choice(variants)

    if template_variant == "monic":
        p = r = 1
        q = rng.randint(-9, 9)
        while q == 0:
            q = rng.randint(-9, 9)
        s = rng.randint(-9, 9)
        while s == 0 or s == q:
            s = rng.randint(-9, 9)
    elif template_variant == "general":
        p = rng.randint(2, 4)
        r = rng.randint(1, 3)
        q = rng.randint(-7, 7)
        while q == 0:
            q = rng.randint(-7, 7)
        s = rng.randint(-7, 7)
        while s == 0:
            s = rng.randint(-7, 7)
    else:
        p = -rng.randint(1, 3)
        r = rng.randint(1, 3)
        q = rng.randint(-7, 7)
        while q == 0:
            q = rng.randint(-7, 7)
        s = rng.randint(-7, 7)
        while s == 0:
            s = rng.randint(-7, 7)

    a = p * r
    b = p * s + q * r
    c = q * s
    poly = _format_quadratic_trinomial_latex(a, b, c)
    factor1 = _format_linear_factor(p, q)
    factor2 = _format_linear_factor(r, s)
    answer = f"{factor1}{factor2}"

    stem_templates = [
        f"請使用十字交乘法因式分解：${poly}$",
        f"請利用十字交乘法，將二次多項式 ${poly}$ 分解為兩個一次因式的乘積。",
        f"利用十字交乘法分解：${poly}$",
    ]
    stem = rng.choice(stem_templates)
    explanation = (
        f"將 ${poly}$ 因式分解，可寫成 ${factor1}{factor2}$。"
        f"其中一次項係數為 ${b}$，常數項為 ${c}$。"
    )
    return {
        "skill_id": skill_id,
        "problem_type_id": pt,
        "question_text": stem,
        "question": stem,
        "choices": [],
        "answer": answer,
        "correct_answer": answer,
        "answer_type": "expression",
        "checker_type": "expression_checker",
        "explanation": explanation,
        "diagnosis_tags": ["quadratic_factoring", "cross_multiplication"],
        "metadata": {
            "givens": [f"polynomial={poly}"],
            "target": "factored_expression",
            "derivation": [f"{a}x^2+{b}x+{c}={factor1}{factor2}"],
            "problem_type_id": pt,
            "template_slot": "factor_quadratic_by_cross_multiplication",
            "template_variant": template_variant,
            "coefficients": {"a": a, "b": b, "c": c},
        },
        "source": "gencode_slot_generator",
    }


def _format_inequality_symbol(op: str, strict: bool) -> str:
    if op == ">":
        return ">" if strict else ">="
    return "<" if strict else "<="


def _build_quadratic_inequality_solution(
    alpha: int,
    beta: int,
    *,
    a_positive: bool,
    direction: str,
    strict: bool,
) -> str:
    """Construct interval literal aligned with interval_checker parser."""
    if alpha >= beta:
        alpha, beta = beta, alpha
    gt = _format_inequality_symbol(">", strict)
    lt = _format_inequality_symbol("<", strict)
    outside = f"x{lt}{alpha} or x{gt}{beta}"
    between = f"{alpha}{lt}x{lt}{beta}"
    want_positive = direction in {">", ">="}
    if a_positive:
        return outside if want_positive else between
    return between if want_positive else outside


def _slot_solve_quadratic_inequality(
    skill_id: str, pt: str, spec: dict[str, Any], seed: int | None
) -> dict[str, Any]:
    rng = random.Random(f"{seed}|solve_quad_ineq|{pt}")
    variants = ["factored_strict", "expanded_strict", "factored_leading_negative"]
    template_variant = rng.choice(variants)

    alpha = rng.randint(-8, 2)
    beta = rng.randint(alpha + 2, 9)
    a_lead = 1
    if template_variant == "factored_leading_negative":
        a_lead = -rng.randint(1, 3)

    b = -a_lead * (alpha + beta)
    c = a_lead * alpha * beta
    poly = _format_quadratic_trinomial_latex(a_lead, b, c)
    factor1 = _format_linear_factor(1, -alpha)
    factor2 = _format_linear_factor(1, -beta)
    factored = f"{factor1}{factor2}"
    if a_lead == -1:
        factored_display = f"-{factored}"
    elif a_lead != 1:
        factored_display = f"{a_lead}{factored}"
    else:
        factored_display = factored

    direction = rng.choice([">", "<"])
    strict = rng.choice([True, True, False])
    op = _format_inequality_symbol(direction, strict)
    rhs = "0"

    if template_variant == "expanded_strict":
        expr = poly
    else:
        expr = factored_display

    stem_templates = [
        f"解不等式 ${expr}{op}{rhs}$",
        f"求滿足 ${expr}{op}{rhs}$ 的 $x$ 之範圍。",
        f"請解一元二次不等式 ${expr}{op}{rhs}$。",
    ]
    stem = rng.choice(stem_templates)
    answer = _build_quadratic_inequality_solution(
        alpha,
        beta,
        a_positive=a_lead > 0,
        direction=direction,
        strict=strict,
    )
    explanation = (
        f"令 ${expr}=0$，得根為 $x={alpha}$ 與 $x={beta}$。"
        f"依領導係數與不等號方向，解為 ${answer}$。"
    )
    return {
        "skill_id": skill_id,
        "problem_type_id": pt,
        "question_text": stem,
        "question": stem,
        "choices": [],
        "answer": answer,
        "correct_answer": answer,
        "answer_type": "interval",
        "checker_type": "interval_checker",
        "explanation": explanation,
        "diagnosis_tags": ["quadratic_inequality", "interval_solution"],
        "metadata": {
            "givens": [f"inequality={expr}{op}{rhs}", f"roots=({alpha},{beta})", f"a={a_lead}"],
            "target": "interval_solution",
            "derivation": [f"{expr}=0", f"x={alpha} or x={beta}", answer],
            "problem_type_id": pt,
            "template_slot": "solve_quadratic_inequality",
            "template_variant": template_variant,
            "roots": {"alpha": alpha, "beta": beta},
            "leading_coefficient": a_lead,
        },
        "source": "gencode_slot_generator",
    }


def _special_case_label(*, a_lead: int, direction: str) -> str:
    want_above_zero = direction in {">", ">="}
    if a_lead > 0:
        return "任意實數" if want_above_zero else "無解"
    return "無解" if want_above_zero else "任意實數"


def _slot_solve_quadratic_inequality_special_cases(
    skill_id: str, pt: str, spec: dict[str, Any], seed: int | None
) -> dict[str, Any]:
    rng = random.Random(f"{seed}|quad_ineq_special|{pt}")
    a_lead = rng.choice([1, 2, 3])
    b = rng.randint(-6, 6)
    while b == 0:
        b = rng.randint(-6, 6)
    min_c = (b * b // 4) + 1
    c = rng.randint(min_c, min_c + 8)
    poly = _format_quadratic_trinomial_latex(a_lead, b, c)
    direction_base = rng.choice([">", "<"])
    strict = rng.choice([True, False])
    op = _format_inequality_symbol(direction_base, strict)
    answer = _special_case_label(a_lead=a_lead, direction=direction_base)
    stem_templates = [
        f"解不等式 ${poly}{op}0$",
        f"求滿足 ${poly}{op}0$ 的 $x$ 之解。",
        f"請解一元二次不等式 ${poly}{op}0$（判別式 $D<0$）。",
    ]
    stem = rng.choice(stem_templates)
    discriminant = b * b - 4 * a_lead * c
    explanation = (
        f"判別式 $D={discriminant}<0$，拋物線與 $x$ 軸無交點。"
        f"依領導係數與不等號方向，解為「{answer}」。"
    )
    return {
        "skill_id": skill_id,
        "problem_type_id": pt,
        "question_text": stem,
        "question": stem,
        "choices": [],
        "answer": answer,
        "correct_answer": answer,
        "answer_type": "text_short",
        "checker_type": "text_short_checker",
        "explanation": explanation,
        "diagnosis_tags": ["quadratic_inequality", "special_case_solution"],
        "metadata": {
            "givens": [f"inequality={poly}{op}0", f"D={discriminant}"],
            "target": "special_case_label",
            "derivation": [f"D={discriminant}<0", answer],
            "problem_type_id": pt,
            "template_slot": "solve_quadratic_inequality_special_cases",
            "template_variant": "discriminant_negative",
            "leading_coefficient": a_lead,
        },
        "source": "gencode_slot_generator",
    }


def _slot_solve_quadratic_inequality_parameter_range(
    skill_id: str, pt: str, spec: dict[str, Any], seed: int | None
) -> dict[str, Any]:
    """Parameter m/k range from D<0 definite-sign constraints (deterministic Vieta-style)."""
    rng = random.Random(f"{seed}|quad_ineq_param_range|{pt}")
    variant = rng.choice(["always_positive_m", "always_negative_k"])

    if variant == "always_positive_m":
        # x^2 - 2x + m > 0 for all x  →  D = 4 - 4m < 0  →  m > 1
        param = "m"
        boundary = Fraction(1, 1)
        poly = f"x^2-2x+{param}"
        op = ">"
        stem_templates = [
            f"若 $y={poly}$ 恆正，求 ${param}$ 的範圍。",
            f"若不等式 ${poly}{op}0$ 對於任意實數 $x$ 均成立，求 ${param}$ 的範圍。",
            f"求使 ${poly}{op}0$ 恆成立之 ${param}$ 的範圍。",
        ]
        answer = f"({boundary},∞)"
        explanation = (
            f"開口向上且需判別式 $D=4-4{param}<0$，得 ${param}>{boundary}$。"
        )
        template_variant = "always_positive_m"
    else:
        # -2x^2 + 4x + k < 0 for all x  →  D = 16 + 8k < 0  →  k < -2
        param = "k"
        boundary = Fraction(-2, 1)
        poly = f"-2x^2+4x+{param}"
        op = "<"
        stem_templates = [
            f"若 $y={poly}$ 恆負，求 ${param}$ 的範圍。",
            f"若不等式 ${poly}{op}0$ 對於任意實數 $x$ 均成立，求 ${param}$ 的範圍。",
            f"求使 ${poly}{op}0$ 恆成立之 ${param}$ 的範圍。",
        ]
        answer = f"(-∞,{boundary})"
        explanation = (
            f"開口向下且需判別式 $D=16+8{param}<0$，得 ${param}<{boundary}$。"
        )
        template_variant = "always_negative_k"

    stem = rng.choice(stem_templates) + "可用不等式或區間表示。"
    return {
        "skill_id": skill_id,
        "problem_type_id": pt,
        "question_text": stem,
        "question": stem,
        "choices": [],
        "answer": answer,
        "correct_answer": answer,
        "answer_type": "interval",
        "checker_type": "interval_checker",
        "checker_key": "interval_checker",
        "answer_contract": {
            "answer_type": "interval",
            "answer_shape": "parameter_interval",
            "suppress_answer_format_example": True,
            "answer_equivalence": "interval_equivalence",
            "equivalence_type": "interval_equivalence",
            "checker": "interval_checker",
            "checker_key": "interval_checker",
            "presentation_mode": "short_answer",
        },
        "explanation": explanation,
        "diagnosis_tags": ["quadratic_inequality", "parameter_range", template_variant],
        "metadata": {
            "givens": [f"inequality={poly}{op}0", "definite_sign=True"],
            "target": "parameter_interval",
            "derivation": [f"D<0", answer],
            "problem_type_id": pt,
            "template_slot": "solve_quadratic_inequality_parameter_range",
            "template_variant": template_variant,
            "parameter": param,
            "boundary": str(boundary),
        },
        "source": "gencode_slot_generator",
    }


def _slot_reverse_quadratic_inequality_coefficients(
    skill_id: str, pt: str, spec: dict[str, Any], seed: int | None
) -> dict[str, Any]:
    rng = random.Random(f"{seed}|quad_ineq_reverse|{pt}")
    alpha = rng.randint(-5, 0)
    beta = rng.randint(2, 6)
    scale = rng.randint(1, 3)
    a_val = scale
    b_val = -scale * (alpha + beta)
    c_val = scale * alpha * beta
    poly_full = _format_quadratic_trinomial_latex(a_val, b_val, c_val)
    strict = rng.choice([True, False])
    op = _format_inequality_symbol("<", strict)
    interval_text = (
        f"${alpha}<x<{beta}$"
        if strict
        else f"${alpha}\\le x\\le {beta}$"
    )
    ask_target = rng.choice(["a", "b", "a_plus_b"])
    template_variant = f"ask_{ask_target}"
    b_display = f"{b_val:+d}" if b_val != 0 else ""
    c_display = f"{c_val:+d}" if c_val != 0 else ""
    if ask_target == "a":
        stem = (
            f"若不等式 $ax^2{b_display}x{c_display}{op}0$ 的解為 {interval_text}，"
            f"求 $a$ 的值。"
        )
        answer = str(a_val)
    elif ask_target == "b":
        stem = (
            f"若不等式 ${scale}x^2+bx{c_display}{op}0$ 的解為 {interval_text}，"
            f"且與 ${poly_full}{op}0$ 的解相同，求 $b$ 的值。"
        )
        answer = str(b_val)
    else:
        stem = (
            f"若不等式 $ax^2{b_display}x{c_display}{op}0$ 的解為 {interval_text}，"
            f"求 $a+b$ 的值。"
        )
        answer = str(a_val + b_val)
        template_variant = "ask_a_plus_b"
    explanation = (
        f"由根 $x={alpha}$ 與 $x={beta}$ 反推得 ${poly_full}{op}0$，"
        f"故 ${'a+b' if ask_target == 'a_plus_b' else ask_target}={answer}$。"
    )
    return {
        "skill_id": skill_id,
        "problem_type_id": pt,
        "question_text": stem,
        "question": stem,
        "choices": [],
        "answer": answer,
        "correct_answer": answer,
        "answer_type": "integer",
        "checker_type": "integer_checker",
        "explanation": explanation,
        "diagnosis_tags": ["quadratic_inequality", "reverse_coefficients"],
        "metadata": {
            "givens": [f"roots=({alpha},{beta})", f"scaled={poly_full}"],
            "target": ask_target,
            "derivation": [f"alpha={alpha}", f"beta={beta}", f"{ask_target}={answer}"],
            "problem_type_id": pt,
            "template_slot": "reverse_quadratic_inequality_coefficients",
            "template_variant": template_variant,
            "roots": {"alpha": alpha, "beta": beta},
            "coefficients": {"a": a_val, "b": b_val, "c": c_val},
        },
        "source": "gencode_slot_generator",
    }


def _resolve_applied_quadratic_presentation_variant(spec: dict[str, Any], rng: random.Random) -> str:
    """Prefer explicit presentation_variant; otherwise keep legacy random mix."""
    for key in ("presentation_variant", "template_variant", "preferred_scenario"):
        raw = str(spec.get(key) or "").strip()
        if raw:
            return raw
    gc = spec.get("generator_contract")
    if isinstance(gc, dict):
        for key in ("presentation_variant", "template_variant", "preferred_scenario"):
            raw = str(gc.get(key) or "").strip()
            if raw:
                return raw
        variants = gc.get("template_variants")
        if isinstance(variants, list):
            for row in variants:
                if isinstance(row, dict) and row.get("enabled", True):
                    vid = str(row.get("id") or "").strip()
                    if vid and vid != "default":
                        return vid
    return rng.choice(["triangle_side", "coffee_profit"])


def _slot_applied_quadratic_inequality_problem(
    skill_id: str, pt: str, spec: dict[str, Any], seed: int | None
) -> dict[str, Any]:
    rng = random.Random(f"{seed}|quad_ineq_applied|{pt}")
    scenario = _resolve_applied_quadratic_presentation_variant(spec, rng)
    direction = ">"
    strict = True
    op = ">"

    # Textbook fidelity variants: cake/coffee/profit sources ask for the minimal
    # positive integer that satisfies a profit inequality — not an interval stem.
    if scenario in {
        "min_integer_profit",
        "coffee_profit_min_integer",
        "integer_min_profit",
        "profit_min_integer",
    }:
        # Model: income - cost = (n - beta)(n + c) > 0 with c>0.
        # For n>0 this forces n>beta; minimal positive integer is beta+1.
        beta = rng.randint(10, 28)
        c = rng.randint(3, 12)
        cost_a = rng.randint(1, 9)
        income_linear = cost_a + (c - beta)
        cost_b = beta * c
        income_term = (
            f"n^{{2}}+{income_linear}n"
            if income_linear > 0
            else (f"n^{{2}}{income_linear}n" if income_linear < 0 else "n^{2}")
        )
        stem = (
            f"已知製作 $n$ 杯飲品的成本為 ${cost_a}n+{cost_b}$ 元，"
            f"而售出 $n$ 杯的收入為 ${income_term}$ 元。"
            f"假設全部售出，問最少要製作多少杯才會開始賺錢？"
        )
        answer = beta + 1
        explanation = (
            f"收入−成本 $=(n-{beta})(n+{c})>0$，在 $n>0$ 時得 $n>{beta}$，"
            f"故最少製作 ${answer}$ 杯。"
        )
        return {
            "skill_id": skill_id,
            "problem_type_id": pt,
            "question_text": stem,
            "question": stem,
            "choices": [],
            "answer": answer,
            "correct_answer": answer,
            "answer_type": "integer",
            "checker_type": "integer_checker",
            "answer_contract": {
                "answer_type": "integer",
                "checker": "integer_checker",
                "checker_key": "integer_checker",
                "equivalence_type": "numeric_exact",
                "answer_equivalence": "numeric_exact",
                "presentation_mode": "short_answer",
                "answer_format_example": "41",
                "accepted_formats": ["41", "12"],
            },
            "explanation": explanation,
            "diagnosis_tags": ["quadratic_inequality", "contextual_application", "min_integer_profit"],
            "metadata": {
                "givens": [f"scenario=min_integer_profit", f"beta={beta}", f"c={c}"],
                "target": "min_positive_integer",
                "derivation": [str(answer)],
                "problem_type_id": pt,
                "template_slot": "applied_quadratic_inequality_problem",
                "template_variant": "min_integer_profit",
            },
            "source": "gencode_slot_generator",
        }

    if scenario in {"consecutive_integer_product", "min_consecutive_integers"}:
        # n(n+1) > K ⇒ n^2 + n - K > 0; pick K so roots are clean-ish.
        n0 = rng.randint(8, 14)
        k = n0 * (n0 + 1) - rng.randint(1, n0)
        # smallest positive integer n with n(n+1) > k is n0
        stem = (
            f"已知兩個連續正整數的積大於 ${k}$，試求滿足條件的最小連續兩數。"
            f"（請以「a,b」格式作答，且 a < b）"
        )
        answer = f"{n0},{n0 + 1}"
        return {
            "skill_id": skill_id,
            "problem_type_id": pt,
            "question_text": stem,
            "question": stem,
            "choices": [],
            "answer": answer,
            "correct_answer": answer,
            "answer_type": "text_short",
            "checker_type": "text_short_checker",
            "answer_contract": {
                "answer_type": "text_short",
                "checker": "text_short_checker",
                "checker_key": "text_short_checker",
                "equivalence_type": "exact_string",
                "answer_equivalence": "exact_string",
                "presentation_mode": "short_answer",
                "answer_format_example": "10,11",
                "accepted_formats": ["10,11"],
            },
            "explanation": f"由 $n(n+1)>{k}$ 得最小正整數解 $n={n0}$，故為 ${n0},{n0 + 1}$。",
            "diagnosis_tags": ["quadratic_inequality", "consecutive_integers"],
            "metadata": {
                "givens": [f"scenario=consecutive_integer_product", f"k={k}"],
                "target": "min_consecutive_pair",
                "derivation": [answer],
                "problem_type_id": pt,
                "template_slot": "applied_quadratic_inequality_problem",
                "template_variant": "consecutive_integer_product",
            },
            "source": "gencode_slot_generator",
        }

    if scenario in {
        "right_triangle_area_mcq",
        "triangle_area_mcq",
        "applied_triangle_area_choice",
    }:
        # Faithful to src_4517: height h, base = h+d, area ≤ A → choose interval for h>0.
        # ½ h(h+d) ≤ A ⇒ h² + d h - 2A ≤ 0. Pick d even and A so positive root is integer.
        d = rng.choice([2, 4, 6])
        h_max = rng.choice([4, 5, 6, 8])
        # Root of h² + d h - 2A = 0 at h_max ⇒ 2A = h_max(h_max+d)
        two_a = h_max * (h_max + d)
        area_bound = two_a // 2
        neg_root = -h_max - d  # other root of monic quadratic
        correct_interval = f"0 < h \\le {h_max}"
        choices = [
            {"id": "A", "label": "A", "text": f"$0 < h \\le {h_max}$"},
            {"id": "B", "label": "B", "text": f"$0 \\le h \\le {h_max}$"},
            {"id": "C", "label": "C", "text": f"${neg_root} \\le h \\le {h_max}$"},
            {"id": "D", "label": "D", "text": f"${neg_root} \\le h < {h_max}$"},
        ]
        stem = (
            f"某直角三角形的高度 $h$ cm 比它的底邊長度少 ${d}$ cm，"
            f"且三角形的面積不大於 ${area_bound}$ cm$^2$，則 $h$ 可取的範圍為"
        )
        return {
            "skill_id": skill_id,
            "problem_type_id": pt,
            "question_text": stem,
            "question": stem,
            "choices": choices,
            "answer": "A",
            "correct_answer": "A",
            "answer_type": "choice_label",
            "checker_type": "choice_label_checker",
            "presentation_mode": "single_choice",
            "answer_contract": {
                "answer_type": "choice_label",
                "checker": "choice_label_checker",
                "checker_key": "choice_label_checker",
                "equivalence_type": "choice_label",
                "answer_equivalence": "choice_label",
                "presentation_mode": "single_choice",
                "answer_format_example": "A",
                "accepted_formats": ["A", "B", "C", "D"],
            },
            "explanation": (
                f"底邊為 $h+{d}$，由 $\\tfrac12 h(h+{d})\\le {area_bound}$ 得"
                f"$h^2+{d}h-{two_a}\\le 0$，正根為 $h={h_max}$；"
                f"配合 $h>0$ 得 ${correct_interval}$，選 (A)。"
            ),
            "diagnosis_tags": ["quadratic_inequality", "right_triangle_area", "mcq"],
            "metadata": {
                "givens": [
                    f"scenario=right_triangle_area_mcq",
                    f"d={d}",
                    f"h_max={h_max}",
                    f"area={area_bound}",
                ],
                "target": "choice_label",
                "derivation": ["A"],
                "problem_type_id": pt,
                "template_slot": "applied_quadratic_inequality_problem",
                "template_variant": "right_triangle_area_mcq",
            },
            "source": "gencode_slot_generator",
        }

    if scenario == "triangle_side":
        third = rng.randint(6, 9)
        lower = max(1, (third - 1) // 2 + (1 if (third - 1) % 2 else 0))
        upper = third - 2
        alpha = lower
        beta = upper + 1
        stem = (
            f"已知三角形的三邊長分別為 $x$、$x+1$ 與 ${third}$（$x$ 為正數），"
            f"求使三邊能構成三角形之 $x$ 的範圍。"
        )
        answer = _build_quadratic_inequality_solution(
            alpha,
            beta,
            a_positive=True,
            direction=direction,
            strict=strict,
        )
        explanation = (
            f"由 $x+(x+1)>{third}$、$x+1<{third}$ 與 $x>0$ 整理，"
            f"得 $x$ 的範圍為 ${answer}$。"
        )
        template_variant = "triangle_side"
        answer_type = "interval"
        checker_type = "interval_checker"
    else:
        # Legacy coffee_profit interval stem (kept for non-overridden components).
        alpha = rng.randint(1, 3)
        beta = rng.randint(alpha + 3, alpha + 8)
        b_val = alpha + beta
        c_val = alpha * beta
        poly = _format_quadratic_trinomial_latex(-1, b_val, -c_val)
        stem = (
            f"某咖啡車每日售出 $x$ 杯時，利潤可表示為 ${poly}{op}0$（$x$ 為正整數）。"
            f"求可獲利的 $x$ 之範圍。"
        )
        answer = _build_quadratic_inequality_solution(
            alpha,
            beta,
            a_positive=False,
            direction=direction,
            strict=strict,
        )
        explanation = (
            f"令 ${poly}=0$ 得 $x={alpha}$ 與 $x={beta}$，"
            f"開口向下且要求 ${op}0$，解為 ${answer}$。"
        )
        template_variant = "coffee_profit"
        answer_type = "interval"
        checker_type = "interval_checker"
    return {
        "skill_id": skill_id,
        "problem_type_id": pt,
        "question_text": stem,
        "question": stem,
        "choices": [],
        "answer": answer,
        "correct_answer": answer,
        "answer_type": answer_type,
        "checker_type": checker_type,
        "explanation": explanation,
        "diagnosis_tags": ["quadratic_inequality", "contextual_application", scenario],
        "metadata": {
            "givens": [f"scenario={scenario}"],
            "target": "interval_solution",
            "derivation": [answer],
            "problem_type_id": pt,
            "template_slot": "applied_quadratic_inequality_problem",
            "template_variant": template_variant,
        },
        "source": "gencode_slot_generator",
    }


def _slot_quadratic_graph_vertex_axis_choice(
    skill_id: str, pt: str, spec: dict[str, Any], seed: int | None
) -> dict[str, Any]:
    if _requires_vertex_rational_compute(spec, pt):
        return _slot_quadratic_vertex_extremum_rational_runtime(skill_id, pt, spec, seed)
    rng = random.Random(f"{seed}|quadratic_vertex_axis|{pt}")
    a = rng.choice([-3, -2, -1, 1, 2, 3])
    h = rng.randint(-4, 4)
    k = rng.randint(-4, 5)
    correct, wrongs = _make_quadratic_choice_options_zh(h, k, a)
    stem = (
        f"已知拋物線 {_quadratic_vertex_form_display(a, h, k)}，"
        "請選出其頂點、對稱軸與最大值或最小值的正確敘述。"
    )
    return _build_choice_payload(
        skill_id,
        pt,
        stem,
        correct,
        wrongs,
        answer_type="single_choice",
        checker_type="choice_label_checker",
        metadata={
            "givens": [f"equation={_quadratic_vertex_form(a, h, k)}"],
            "target": "vertex-axis-extreme",
            "derivation": [f"vertex=({h},{k})", f"axis=x={h}", _extreme_phrase_zh(a, k)],
            "template_slot": "quadratic_graph_vertex_axis_choice",
            "problem_type_id": pt,
        },
        diagnosis_tags=["quadratic_vertex", "quadratic_axis", "quadratic_extreme"],
        explanation=(
            f"拋物線 {_quadratic_vertex_form_display(a, h, k)} 的頂點為 $({h},{k})$，"
            f"對稱軸為 $x={h}$，{_extreme_phrase_zh(a, k)}。"
        ),
        seed=seed,
    )


def _slot_quadratic_graph_translation_fill_blank(
    skill_id: str, pt: str, spec: dict[str, Any], seed: int | None
) -> dict[str, Any]:
    rng = random.Random(f"{seed}|quadratic_translation_blank|{pt}")
    a = rng.choice([-3, -2, -1, 1, 2, 3])
    h = rng.choice([-3, -2, -1, 1, 2, 3])
    k = rng.choice([-4, -3, -2, -1, 1, 2, 3, 4])
    answer = _shift_phrase_zh(h, k)
    base_display = _display_math(f"y={a}x^2")
    shifted_display = _quadratic_vertex_form_display(a, h, k)
    stem = (
        f"相較於 {base_display}，拋物線 {shifted_display} 如何平移？"
        "請分別寫出水平、鉛直的平移方向與單位數。"
    )
    h_desc = f"向右 {h}" if h > 0 else f"向左 {abs(h)}"
    k_desc = f"向上 {k}" if k > 0 else f"向下 {abs(k)}"
    explanation = (
        f"水平方向平移：{h_desc}（頂點式中 $x$ 的位移）；"
        f"鉛直方向平移：{k_desc}（常數項的移動）。"
        f"答案為「{answer}」。"
    )
    return {
        "skill_id": skill_id,
        "problem_type_id": pt,
        "question_text": stem,
        "question": stem,
        "choices": [],
        "answer": answer,
        "correct_answer": answer,
        "answer_type": "text_short",
        "checker_type": "text_short_checker",
        "checker": "text_short_checker",
        "answer_contract": {**get_answer_contract(spec), "suppress_answer_format_example": True},
        "explanation": explanation,
        "diagnosis_tags": ["quadratic_translation", "vertex_form_shift"],
        "metadata": {
            "givens": [f"base=y={a}x^2", f"shifted={_quadratic_vertex_form(a, h, k)}"],
            "target": "translation",
            "derivation": [f"h={h}", f"k={k}", answer],
            "template_slot": "quadratic_graph_translation_fill_blank",
            "problem_type_id": pt,
        },
        "source": "gencode_slot_generator",
    }


def _slot_quadratic_graph_translation_short_answer(
    skill_id: str, pt: str, spec: dict[str, Any], seed: int | None
) -> dict[str, Any]:
    rng = random.Random(f"{seed}|quadratic_translation_short|{pt}")
    a = rng.choice([-3, -2, -1, 1, 2, 3])
    k = rng.choice([-5, -4, -3, -2, -1, 1, 2, 3, 4, 5])
    answer = _vertical_shift_phrase_zh(k)
    base_raw = f"y={a}x^2"
    shifted_raw = f"y={a}x^2{_fmt_signed_int(k)}"
    base_display = _display_math(base_raw)
    shifted_display = _display_math(shifted_raw)
    stem = f"相較於 {base_display}，拋物線 {shifted_display} 在鉛直方向如何平移？"
    if k > 0:
        explanation = (
            f"函數 {shifted_display} 是在 {base_display} 外部加上 ${k}$，"
            f"圖形向上平移 ${k}$ 單位，答案為「{answer}」。"
        )
    else:
        explanation = (
            f"函數 {shifted_display} 是在 {base_display} 外部減去 ${abs(k)}$，"
            f"圖形向下平移 ${abs(k)}$ 單位，答案為「{answer}」。"
        )
    return {
        "skill_id": skill_id,
        "problem_type_id": pt,
        "question_text": stem,
        "question": stem,
        "choices": [],
        "answer": answer,
        "correct_answer": answer,
        "answer_type": "text_short",
        "checker_type": "text_short_checker",
        "checker": "text_short_checker",
        "answer_contract": dict(get_answer_contract(spec)),
        "explanation": explanation,
        "diagnosis_tags": ["quadratic_translation", "vertical_shift"],
        "metadata": {
            "givens": [f"base={base_raw}", f"shifted={shifted_raw}"],
            "target": "vertical-shift",
            "derivation": [f"k={k}", answer],
            "template_slot": "quadratic_graph_translation_short_answer",
            "problem_type_id": pt,
        },
        "source": "gencode_slot_generator",
    }


def _slot_quadratic_vertex_form_properties(
    skill_id: str, pt: str, spec: dict[str, Any], seed: int | None
) -> dict[str, Any]:
    rng = random.Random(f"{seed}|quadratic_vertex_form_properties|{pt}")
    a = rng.choice([-3, -2, -1, 1, 2, 3])
    h = rng.randint(-5, 5)
    k = rng.randint(-5, 5)
    correct, wrongs = _make_quadratic_choice_options_zh(h, k, a)
    stem = (
        f"已知二次函數 {_quadratic_vertex_form_display(a, h, k)}，"
        "請選出其圖形性質的正確敘述。"
    )
    return _build_choice_payload(
        skill_id,
        pt,
        stem,
        correct,
        wrongs,
        answer_type="single_choice",
        checker_type="choice_label_checker",
        metadata={
            "givens": [f"equation={_quadratic_vertex_form(a, h, k)}"],
            "target": "graph-properties",
            "derivation": [f"vertex=({h},{k})", f"axis=x={h}", _extreme_phrase_zh(a, k)],
            "template_slot": "quadratic_vertex_form_properties",
            "problem_type_id": pt,
        },
        diagnosis_tags=["quadratic_vertex_form", "quadratic_properties"],
        explanation=(
            f"對於 {_quadratic_vertex_form_display(a, h, k)}，"
            f"頂點為 $({h},{k})$，對稱軸為 $x={h}$，{_extreme_phrase_zh(a, k)}。"
        ),
        seed=seed,
    )


def _slot_quadratic_standard_to_vertex_properties(
    skill_id: str, pt: str, spec: dict[str, Any], seed: int | None
) -> dict[str, Any]:
    rng = random.Random(f"{seed}|quadratic_standard_to_vertex|{pt}")
    a = rng.choice([-2, -1, 1, 2])
    h = rng.randint(-4, 4)
    k = rng.randint(-4, 4)
    standard_raw = _quadratic_standard_form_from_vertex(a, h, k)
    vertex_raw = _quadratic_vertex_form(a, h, k)
    standard_display = _quadratic_standard_form_display(a, h, k)
    vertex_display = _quadratic_vertex_form_display(a, h, k)

    def ch_opt(vf_disp: str, vh: int, vk: int, ax: int) -> str:
        return f"{vf_disp}；頂點 $({vh},{vk})$；對稱軸 $x={ax}$"

    correct = ch_opt(vertex_display, h, k, h)

    # Cascade of 6 distinct distractor candidates — handles h=0 / k=0 edge cases
    cands = [
        ch_opt(vertex_display, -h, k, -h),
        ch_opt(standard_display, h, k, h),
        ch_opt(_quadratic_vertex_form_display(a, h, k + 1), h, k + 1, h),
        ch_opt(vertex_display, h, k - 1, h),
        ch_opt(_quadratic_vertex_form_display(a, h + 1, k), h + 1, k, h + 1),
        ch_opt(vertex_display, h, k + 2, h),
    ]
    seen: set[str] = {correct}
    wrongs: list[str] = []
    for c in cands:
        if c not in seen:
            seen.add(c)
            wrongs.append(c)
        if len(wrongs) == 3:
            break

    stem = f"將 {standard_display} 化為頂點式，並選出正確的頂點與對稱軸。"
    explanation = (
        f"{standard_display} 可化為 {vertex_display}，"
        f"頂點為 $({h},{k})$，對稱軸為 $x={h}$。"
    )
    return _build_choice_payload(
        skill_id,
        pt,
        stem,
        correct,
        wrongs,
        answer_type="single_choice",
        checker_type="choice_label_checker",
        metadata={
            "givens": [f"standard_form={standard_raw}"],
            "target": "vertex-form-conversion",
            "derivation": [vertex_raw, f"vertex=({h},{k})", f"axis=x={h}"],
            "template_slot": "quadratic_standard_to_vertex_properties",
            "problem_type_id": pt,
        },
        diagnosis_tags=["quadratic_complete_square", "quadratic_vertex_form"],
        explanation=explanation,
        seed=seed,
    )


def _vertex_form_expression_answer(a: int, h: int, k: int) -> str:
    """Sympy-friendly vertex expression built from `_quadratic_vertex_form`."""
    raw = _quadratic_vertex_form(a, h, k)
    expr = raw[2:] if raw.startswith("y=") else raw
    expr = expr.replace("^", "**")
    # Coefficient juxtaposition like 2(x-1) is not sympy-safe; insert explicit *.
    expr = re.sub(r"(?<=\d)\(", "*(", expr)
    return expr


def _slot_complete_square_to_vertex_expression(
    skill_id: str, pt: str, spec: dict[str, Any], seed: int | None
) -> dict[str, Any]:
    """Rewrite ax^2+bx+c into vertex / a(x+m)^2+n form via completing the square."""
    rng = random.Random(f"{seed}|complete_square_to_vertex|{pt}")
    a = rng.choice([-3, -2, -1, 1, 2, 3])
    h = rng.choice([i for i in range(-5, 6) if i != 0])
    k = rng.randint(-6, 6)

    standard_raw = _quadratic_standard_form_from_vertex(a, h, k)
    vertex_raw = _quadratic_vertex_form(a, h, k)
    answer = _vertex_form_expression_answer(a, h, k)
    standard_display = _quadratic_standard_form_display(a, h, k)
    vertex_display = _quadratic_vertex_form_display(a, h, k)
    b = -2 * a * h
    c = a * h * h + k

    stem_templates = [
        f"請用配方法，將 {standard_display} 改寫為 $a(x+m)^2+n$／頂點式。",
        f"請利用配方法，把二次式 {standard_display} 化成頂點式 $a(x-h)^2+k$。",
        f"將 {standard_display} 配方成 $a(x+m)^2+n$ 的形式。",
    ]
    stem = rng.choice(stem_templates)
    explanation = (
        f"對 {standard_display} 配方："
        f"先整理一次項得頂點橫座標 $h={h}$，"
        f"再寫成 {vertex_display}。"
    )
    return {
        "skill_id": skill_id,
        "problem_type_id": pt,
        "question_text": stem,
        "question": stem,
        "choices": [],
        "answer": answer,
        "correct_answer": answer,
        "answer_type": "expression",
        "checker_type": "expression_checker",
        "checker": "expression_checker",
        "checker_key": "expression_checker",
        "equivalence_type": "algebraic_equivalent",
        "answer_contract": dict(get_answer_contract(spec)),
        "explanation": explanation,
        "diagnosis_tags": ["quadratic_complete_square", "completing_the_square", "quadratic_vertex_form"],
        "metadata": {
            "givens": [f"standard_form={standard_raw}", f"a={a}", f"b={b}", f"c={c}"],
            "target": "vertex_form_expression",
            "derivation": [
                f"h={h}",
                f"k={k}",
                f"complete_square:{standard_raw}->{vertex_raw}",
                f"expression_answer={answer}",
            ],
            "template_slot": "complete_square_to_vertex_expression",
            "problem_type_id": pt,
            "coefficients": {"a": a, "b": b, "c": c, "h": h, "k": k},
            "vertex_form": vertex_raw,
        },
        "source": "gencode_slot_generator",
    }


def _slot_quadratic_vertex_or_parameter_computation(
    skill_id: str, pt: str, spec: dict[str, Any], seed: int | None
) -> dict[str, Any]:
    ac = get_answer_contract(spec)
    is_choice = str(ac.get("answer_type", "")).strip() in {"single_choice", "choice"}
    require_integer = _requires_integer_vertex_answer(spec)
    templates = ["pq_from_minimum"] if require_integer else ["pq_from_minimum", "value_from_vertex_and_intercept"]

    stem = ""
    explanation = ""
    metadata: dict[str, Any] = {}
    answer_value: Any = 0
    for attempt in range(128):
        rng = random.Random(f"{seed}|quadratic_vertex_parameter|{pt}|{attempt}")
        template = rng.choice(templates)

        if template == "pq_from_minimum":
            h = rng.choice([i for i in range(-5, 6) if i != 0])
            k = rng.randint(-5, 6)
            p = -2 * h
            q = h * h + k
            answer_value = p + q
            stem = (
                f"已知二次函數 $y=f(x)=x^2+px+q$ 的圖形最低點為 $({h},{k})$，"
                "求 $p+q$ 的值。"
            )
            explanation = (
                f"$y=x^2+px+q=(x-{h})^2+{k}$，"
                f"所以 $p={p}$、$q={q}$，故 $p+q={answer_value}$。"
            )
            metadata = {
                "givens": [f"vertex=({h},{k})", "leading_coefficient=1"],
                "target": "p+q",
                "derivation": [f"p={p}", f"q={q}", f"p+q={answer_value}"],
                "template_slot": "quadratic_vertex_or_parameter_computation",
                "problem_type_id": pt,
                "source_pattern": "minimum_point_to_p_plus_q",
            }
        else:
            h = rng.choice([i for i in range(-4, 5) if i != 0])
            k = rng.randint(-4, 6)
            y0 = rng.randint(-6, 6)
            a_num = y0 - k
            if a_num == 0:
                a_num = rng.choice([-4, -3, -2, 2, 3, 4])
                y0 = k + a_num
            a = Fraction(a_num, h * h)
            query_x = 2 * h + rng.choice([-1, 1])
            answer_fraction = a * (query_x - h) * (query_x - h) + k
            if require_integer and answer_fraction.denominator != 1:
                continue
            answer_value = int(answer_fraction) if answer_fraction.denominator == 1 else answer_fraction
            a_text = str(a.numerator) if a.denominator == 1 else f"\\frac{{{a.numerator}}}{{{a.denominator}}}"
            ans_text = str(answer_value) if isinstance(answer_value, int) else f"{answer_value.numerator}/{answer_value.denominator}"
            stem = (
                f"設二次函數 $y=f(x)=ax^2+bx+c$ 的圖形頂點為 $({h},{k})$，"
                f"且交 $y$ 軸於 $(0,{y0})$，求 $f({query_x})$ 的值。"
            )
            explanation = (
                f"由頂點得 $f(x)=a(x-{h})^2+{k}$。"
                f"代入 $(0,{y0})$ 得 $a={a_text}$，"
                f"所以 $f({query_x})={ans_text}$。"
            )
            answer_value = answer_value if isinstance(answer_value, int) else ans_text
            metadata = {
                "givens": [f"vertex=({h},{k})", f"y_intercept=(0,{y0})"],
                "target": f"f({query_x})",
                "derivation": [f"a={a}", f"f({query_x})={ans_text}"],
                "template_slot": "quadratic_vertex_or_parameter_computation",
                "problem_type_id": pt,
                "source_pattern": "vertex_and_intercept_to_function_value",
            }
        if require_integer and isinstance(answer_value, str) and "/" in answer_value:
            continue
        break

    if is_choice:
        correct = str(answer_value)
        base = int(answer_value) if isinstance(answer_value, int) or str(answer_value).lstrip("-").isdigit() else 0
        wrongs: list[str] = []
        for delta in (-2, -1, 1, 2, 3, -3):
            cand = str(base + delta)
            if cand != correct and cand not in wrongs:
                wrongs.append(cand)
            if len(wrongs) == 3:
                break
        return _build_choice_payload(
            skill_id,
            pt,
            stem,
            correct,
            wrongs,
            answer_type="single_choice",
            checker_type="choice_label_checker",
            metadata=metadata,
            diagnosis_tags=["quadratic_vertex_form", "quadratic_parameter_computation"],
            explanation=explanation,
            seed=seed,
        )

    checker, answer_type, equivalence = _contract_checker_and_type(spec, {"answer": answer_value})
    if skill_id.startswith("vh_數學B1_") and checker in {"text_checker", "text_short_checker"}:
        # These questions ask for an exact number, not a prose label. Keep zero
        # and accept equivalent fractions/terminating decimals.
        checker, answer_type, equivalence = "rational_checker", "rational", "rational_equivalent"
        stem += "請以數值作答，可填整數或分數。"
        ac = {
            **ac, "answer_type": answer_type, "answer_shape": "rational",
            "answer_semantics": "numeric_exact", "answer_equivalence": equivalence,
            "equivalence_type": equivalence, "checker": checker, "checker_key": checker,
            "selected_checker": checker, "suppress_answer_format_example": True,
        }
    resolved_answer = answer_value if isinstance(answer_value, int) else str(answer_value)
    return {
        "skill_id": skill_id,
        "problem_type_id": pt,
        "question_text": stem,
        "question": stem,
        "choices": [],
        "answer": resolved_answer,
        "correct_answer": resolved_answer,
        "answer_type": answer_type,
        "checker_type": checker,
        "checker": checker,
        "checker_key": checker,
        "equivalence_type": equivalence,
        "answer_contract": dict(ac),
        "explanation": explanation,
        "diagnosis_tags": ["quadratic_vertex_form", "quadratic_parameter_computation"],
        "metadata": metadata,
        "source": "gencode_slot_generator",
    }


def _slot_quadratic_vertex_form_translation_to_new_function(
    skill_id: str, pt: str, spec: dict[str, Any], seed: int | None
) -> dict[str, Any]:
    rng = random.Random(f"{seed}|quadratic_new_vertex_function|{pt}")
    a = rng.choice([-3, -2, -1, 1, 2, 3])
    h = rng.choice([i for i in range(-4, 5) if i != 0])
    k = rng.randint(-5, 5)
    base_display = _display_math(f"y={a}x^2")
    vertex_display = _display_math(f"({h},{k})")
    answer = _quadratic_vertex_form(a, h, k)
    answer_display = _quadratic_vertex_form_display(a, h, k)
    stem = (
        f"將函數 {base_display} 的圖形平移到新頂點 {vertex_display} 後，"
        "寫出新的頂點式函數。"
    )
    explanation = (
        f"頂點式為 $y=a(x-h)^2+k$。新頂點是 $({h},{k})$，"
        f"且開口係數仍為 ${a}$，所以新函數為 {answer_display}。"
    )
    ac = get_answer_contract(spec)
    if skill_id == "vh_數學B1_VertexFormOfQuadraticFunction":
        ac = {**ac, "suppress_answer_format_example": True}
    return {
        "skill_id": skill_id,
        "problem_type_id": pt,
        "question_text": stem,
        "question": stem,
        "choices": [],
        "answer": answer,
        "correct_answer": answer,
        "answer_type": str(ac.get("answer_type") or "text_short"),
        "checker_type": str(ac.get("checker") or ac.get("checker_key") or "text_short_checker"),
        "checker": str(ac.get("checker") or ac.get("checker_key") or "text_short_checker"),
        "answer_contract": dict(ac),
        "explanation": explanation,
        "diagnosis_tags": ["quadratic_translation", "quadratic_vertex_form_new_function"],
        "metadata": {
            "givens": [f"base=y={a}x^2", f"new_vertex=({h},{k})"],
            "target": "new_vertex_form_function",
            "derivation": [f"a={a}", f"h={h}", f"k={k}", answer],
            "template_slot": "quadratic_vertex_form_translation_to_new_function",
            "problem_type_id": pt,
        },
        "source": "gencode_slot_generator",
    }


def _slot_function_value_numeric(skill_id: str, pt: str, spec: dict[str, Any], seed: int | None) -> dict[str, Any]:
    ac = get_answer_contract(spec)
    if _function_value_choice_requested(spec, ac):
        return _slot_linear_function_two_point_choice(skill_id, pt, spec, seed)
    if _function_value_application_requested(spec, ac):
        return _slot_linear_function_contextual_word_problem(skill_id, pt, spec, seed)

    rng = random.Random(seed)
    a = rng.choice([i for i in range(-5, 6) if i not in {0}])
    b = rng.randint(-8, 8)
    c = rng.randint(-6, 6)
    fn_name = rng.choice(["f", "g", "h"])
    use_note = rng.random() < 0.35

    value = a * c + b
    sign_b = "+" if b >= 0 else "-"
    abs_b = abs(b)
    if abs_b == 0:
        fx_latex = f"${fn_name}(x)={a}x$"
        substitute = f"{a}\\times {c}"
    else:
        fx_latex = f"${fn_name}(x)={a}x{sign_b}{abs_b}$"
        substitute = f"{a}\\times {c}{sign_b}{abs_b}"

    if use_note:
        stem = f"已知 {fx_latex}，則 ${fn_name}({c})$ 的值為何？"
    else:
        stem = f"若 {fx_latex}，求 ${fn_name}({c})$。"

    explanation = f"${fn_name}({c})={substitute}={value}$"
    return {
        "skill_id": skill_id,
        "problem_type_id": pt,
        "question_text": stem,
        "question": stem,
        "choices": [],
        "answer": str(value),
        "correct_answer": str(value),
        "answer_type": "numeric",
        "checker_type": "numeric_checker",
        "explanation": explanation,
        "diagnosis_tags": ["function_value_substitution", "linear_function_evaluation"],
        "metadata": {
            "givens": [f"{fn_name}(x)={a}x{sign_b}{abs_b}", f"x={c}"],
            "target": f"{fn_name}({c})",
            "derivation": [f"{fn_name}({c})={substitute}", f"{fn_name}({c})={value}"],
            "problem_type_id": pt,
            "template_slot": "function_value_numeric",
        },
        "source": "gencode_slot_generator",
    }


def _slot_parallel_lines_properties(skill_id: str, pt: str, spec: dict[str, Any], seed: int | None) -> dict[str, Any]:
    rng = random.Random(seed)
    m = rng.choice([-3, -2, -1, 1, 2, 3])
    
    x1 = rng.randint(-5, 5)
    y1 = rng.randint(-5, 5)
    dx1 = rng.choice([-3, -2, -1, 1, 2, 3])
    x2 = x1 + dx1
    y2 = y1 + m * dx1
    
    x3 = rng.randint(-5, 5)
    while x3 == x1 or x3 == x2:
        x3 = rng.randint(-5, 5)
    y3 = rng.randint(-5, 5)
    
    dx2 = rng.choice([-3, -2, -1, 1, 2, 3])
    x4 = x3 + dx2
    y4 = y3 + m * dx2
    
    template_type = rng.randint(1, 3)
    var_name = rng.choice(['x', 'a'])
    
    # Formatting helper for var_name - y3
    if y3 < 0:
        var_minus_y3 = f"{var_name} + {abs(y3)}"
    elif y3 > 0:
        var_minus_y3 = f"{var_name} - {y3}"
    else:
        var_minus_y3 = var_name

    # Formatting helper for y4 - var_name
    if y4 == 0:
        y4_minus_var = f"-{var_name}"
    else:
        y4_minus_var = f"{y4} - {var_name}"
        
    if template_type == 1:
        val = y4
        stem = f"設$A\\left( {x1},{y1} \\right)$、$B\\left( {x2},{y2} \\right)$、$C\\left( {x3},{y3} \\right)$、$D\\left( {x4},{var_name} \\right)$，若$\\overline{{AB}}$與$\\overline{{CD}}$平行，試求{var_name}之值。"
        explanation = f"因為$\\overline{{AB}}$與$\\overline{{CD}}$平行，所以它們的斜率相等。\n" \
                      f"直線AB的斜率為 $m_{{AB}} = \\frac{{{y2} - ({y1})}}{{{x2} - ({x1})}} = {m}$。\n" \
                      f"直線CD的斜率為 $m_{{CD}} = \\frac{{{var_minus_y3}}}{{{x4} - ({x3})}} = \\frac{{{var_minus_y3}}}{{{dx2}}}$。\n" \
                      f"由 $m_{{AB}} = m_{{CD}}$ 可得：$\\frac{{{var_minus_y3}}}{{{dx2}}} = {m}$，\n" \
                      f"所以 ${var_minus_y3} = {m * dx2}$，解得 {var_name} = {val}。"
    elif template_type == 2:
        val = y3
        stem = f"設$A\\left( {x1},{y1} \\right)$、$B\\left( {x2},{y2} \\right)$、$C\\left( {x3},{var_name} \\right)$、$D\\left( {x4},{y4} \\right)$，若$\\overline{{AB}}$與$\\overline{{CD}}$平行，試求{var_name}之值。"
        explanation = f"因為$\\overline{{AB}}$與$\\overline{{CD}}$平行，所以它們的斜率相等。\n" \
                      f"直線AB的斜率為 $m_{{AB}} = \\frac{{{y2} - ({y1})}}{{{x2} - ({x1})}} = {m}$。\n" \
                      f"直線CD的斜率為 $m_{{CD}} = \\frac{{{y4_minus_var}}}{{{x4} - ({x3})}} = \\frac{{{y4_minus_var}}}{{{dx2}}}$。\n" \
                      f"由 $m_{{AB}} = m_{{CD}}$ 可得：$\\frac{{{y4_minus_var}}}{{{dx2}}} = {m}$，\n" \
                      f"所以 ${y4_minus_var} = {m * dx2}$，解得 {var_name} = {val}。"
    else:
        val = y4
        stem = f"平面上過兩點$\\left( {x1},{y1} \\right)$、$\\left( {x2},{y2} \\right)$的直線和過另兩點$\\left( {x3},{y3} \\right)$、$\\left( {x4},{var_name} \\right)$的直線平行，則{var_name} = "
        explanation = f"因為兩直線平行，所以它們的斜率相等。\n" \
                      f"第一條直線的斜率為 $m_1 = \\frac{{{y2} - ({y1})}}{{{x2} - ({x1})}} = {m}$。\n" \
                      f"第二條直線的斜率為 $m_2 = \\frac{{{var_minus_y3}}}{{{x4} - ({x3})}} = \\frac{{{var_minus_y3}}}{{{dx2}}}$。\n" \
                      f"由 $m_1 = m_2$ 可得：$\\frac{{{var_minus_y3}}}{{{dx2}}} = {m}$，\n" \
                      f"所以 ${var_minus_y3} = {m * dx2}$，解得 {var_name} = {val}。"

    answer_contract = spec.get("answer_contract", {}) or spec.get("answer_contract_proposal", {}) or {}
    raw_answer_type = str(answer_contract.get("answer_type", "")).strip().lower()
    
    if raw_answer_type in {"choice", "single_choice", "multi_choice", "multiple_choice"}:
        wrong_vals = [val + 1, val - 1, val + 2]
        wrong_vals = list(set(wrong_vals) - {val})
        while len(wrong_vals) < 3:
            wrong_vals.append(val + len(wrong_vals) + 3)
        wrong_texts = [str(w) for w in wrong_vals]
        correct_text = str(val)
        
        return _build_choice_payload(
            skill_id,
            pt,
            stem,
            correct_text,
            wrong_texts,
            answer_type="single_choice",
            checker_type="choice_label_checker",
            metadata={
                "givens": [f"A({x1},{y1})", f"B({x2},{y2})", f"C({x3},{y3})", f"D({x4},{y4})"],
                "target": str(val),
                "derivation": [f"m_AB = {m}", f"m_CD = {m}", f"{var_name} = {val}"]
            },
            diagnosis_tags=["parallel_lines_slope_equality"],
            explanation=explanation,
            seed=seed
        )
    else:
        ans = str(val)
        return {
            "skill_id": skill_id,
            "problem_type_id": pt,
            "question_text": stem,
            "question": stem,
            "choices": [],
            "answer": ans,
            "correct_answer": ans,
            "answer_type": "integer",
            "checker_type": "integer_checker",
            "explanation": explanation,
            "diagnosis_tags": ["parallel_lines_slope_equality"],
            "metadata": {
                "givens": [f"A({x1},{y1})", f"B({x2},{y2})", f"C({x3},{y3})", f"D({x4},{y4})"],
                "target": ans,
                "derivation": [f"m_AB = {m}", f"m_CD = {m}", f"{var_name} = {val}"]
            },
            "source": "gencode_slot_generator",
        }


def _slot_frequency_distribution_chart_construction(
    skill_id: str,
    pt: str,
    spec: dict[str, Any],
    seed: int | None,
) -> dict[str, Any]:
    matrix = build_frequency_distribution_table_matrix(
        seed=seed,
        domain_operation="frequency_distribution_chart_construction",
        curriculum_profile="vocational_high_b",
        difficulty_profile="easy",
        constraints={},
    )
    payload = convert_domain_matrix_to_question_payload(
        matrix,
        presentation_mode="short_answer",
        answer_type="string",
        problem_type_id=pt,
        component_id=None,
        textbook_example_id=3826,
        answer_schema_key="",
        domain_operation="frequency_distribution_chart_construction",
    )
    payload["skill_id"] = skill_id
    payload["seed"] = seed
    payload.setdefault("question", payload.get("question_text", ""))
    return payload


SLOT_REGISTRY: dict[str, GeneratorFn] = {
    "frequency_distribution_chart_construction": _slot_frequency_distribution_chart_construction,
    "parallel_lines_properties": _slot_parallel_lines_properties,
    "point_quadrant": _slot_point_quadrant,
    "point_quadrant_choice": _slot_point_quadrant_choice,
    "symbolic_quadrant": _slot_symbolic_quadrant,
    "symbolic_quadrant_choice": _slot_symbolic_quadrant_choice,
    "axis_distance_choice": _slot_axis_distance_choice,
    "symbolic_quadrant_statement_choice": _slot_symbolic_quadrant_statement_choice,
    "two_point_distance_solution_set": _slot_two_point_distance_solution_set,
    "two_point_distance_compute": _slot_two_point_distance_compute,
    "line_equation_from_point_slope": _slot_line_equation_from_point_slope,
    "line_equation_from_two_points": _slot_line_equation_from_two_points,
    "perpendicular_bisector_from_two_points": _slot_perpendicular_bisector_from_two_points,
    "line_equation_from_slope_and_intercept": _slot_line_equation_from_slope_and_intercept,
    "triangle_median_line_from_vertices": _slot_triangle_median_line_from_vertices,
    "linear_triangle_median_compute": _slot_linear_triangle_median_compute,
    "function_value_numeric": _slot_function_value_numeric,
    "linear_function_two_point_choice": _slot_linear_function_two_point_choice,
    "linear_function_contextual_word_problem": _slot_linear_function_contextual_word_problem,
    "quadratic_graph_vertex_axis_choice": _slot_quadratic_graph_vertex_axis_choice,
    "quadratic_vertex_extremum_rational": _slot_quadratic_vertex_extremum_rational_runtime,
    "quadratic_graph_translation_fill_blank": _slot_quadratic_graph_translation_fill_blank,
    "quadratic_graph_translation_short_answer": _slot_quadratic_graph_translation_short_answer,
    "quadratic_vertex_form_properties": _slot_quadratic_vertex_form_properties,
    "quadratic_standard_to_vertex_properties": _slot_quadratic_standard_to_vertex_properties,
    "quadratic_vertex_or_parameter_computation": _slot_quadratic_vertex_or_parameter_computation,
    "quadratic_vertex_form_translation_to_new_function": _slot_quadratic_vertex_form_translation_to_new_function,
    "complete_square_to_vertex_expression": _slot_complete_square_to_vertex_expression,
    "completing_the_square": _slot_complete_square_to_vertex_expression,
    "quadratic_complete_square": _slot_complete_square_to_vertex_expression,
    "complete_square_to_vertex": _slot_complete_square_to_vertex_expression,
    "factor_quadratic_by_cross_multiplication": _slot_factor_quadratic_by_cross_multiplication,
    "solve_quadratic_inequality": _slot_solve_quadratic_inequality,
    "solve_quadratic_inequality_special_cases": _slot_solve_quadratic_inequality_special_cases,
    "solve_quadratic_inequality_parameter_range": _slot_solve_quadratic_inequality_parameter_range,
    "reverse_quadratic_inequality_coefficients": _slot_reverse_quadratic_inequality_coefficients,
    "applied_quadratic_inequality_problem": _slot_applied_quadratic_inequality_problem,
    DIVISION_POINT_SLOT: _slot_division_point_coordinates,
}

TARGET_TASK_GENERATOR_REGISTRY: dict[str, GeneratorFn] = {
    "compute_internal_division_point_coordinates": _slot_division_point_coordinates,
    "compute_section_point_distance_from_origin": _slot_division_point_coordinates,
    "compute_centroid_coordinates": _slot_division_point_coordinates,
    "compute_midpoint_coordinates": _slot_division_point_coordinates,
    "solve_point_from_section_ratio": _slot_division_point_coordinates,
    "factor_quadratic_by_cross_multiplication": _slot_factor_quadratic_by_cross_multiplication,
    "solve_quadratic_by_factoring": _slot_factor_quadratic_by_cross_multiplication,
    "complete_square_to_vertex_expression": _slot_complete_square_to_vertex_expression,
    "completing_the_square": _slot_complete_square_to_vertex_expression,
    "quadratic_complete_square": _slot_complete_square_to_vertex_expression,
    "complete_square_to_vertex": _slot_complete_square_to_vertex_expression,
    "solve_quadratic_inequality": _slot_solve_quadratic_inequality,
    "interpret_quadratic_inequality_solution_set": _slot_solve_quadratic_inequality,
    "solve_quadratic_inequality_special_cases": _slot_solve_quadratic_inequality_special_cases,
    "solve_quadratic_inequality_parameter_range": _slot_solve_quadratic_inequality_parameter_range,
    "reverse_quadratic_inequality_coefficients": _slot_reverse_quadratic_inequality_coefficients,
    "applied_quadratic_inequality_problem": _slot_applied_quadratic_inequality_problem,
    "write_line_equation_from_point_slope": _slot_line_equation_from_point_slope,
    "write_line_equation_from_two_points": _slot_line_equation_from_two_points,
    "write_perpendicular_bisector_from_two_points": _slot_perpendicular_bisector_from_two_points,
    "write_line_equation_from_slope_and_intercept": _slot_line_equation_from_slope_and_intercept,
    "write_triangle_median_line_from_vertices": _slot_triangle_median_line_from_vertices,
}


def _semantic_required_concepts(problem_type_spec: dict[str, Any]) -> list[str]:
    raw = get_semantic_contract(problem_type_spec).get("required_concepts", [])
    values = [raw] if isinstance(raw, str) else raw if isinstance(raw, list) else []
    concepts: list[str] = []
    for value in values:
        if isinstance(value, dict):
            value = value.get("token") or value.get("concept") or value.get("name") or ""
        concept = str(value or "").strip()
        if concept and concept not in concepts:
            concepts.append(concept)
    return concepts


def _reinforce_slot_question_text(
    payload: dict[str, Any],
    problem_type_spec: dict[str, Any],
) -> dict[str, Any]:
    question_text = str(payload.get("question_text") or payload.get("question") or "").strip()
    concepts = _semantic_required_concepts(problem_type_spec)
    missing = [concept for concept in concepts if concept not in question_text]
    additions: list[str] = []
    if missing:
        additions.append(f"解題時請運用{'、'.join(missing)}。")
    if additions:
        question_text = " ".join([question_text, *additions]).strip()
    payload["question_text"] = question_text
    payload["question"] = question_text
    metadata = dict(payload.get("metadata") or {})
    metadata["semantic_required_concepts"] = concepts
    payload["metadata"] = metadata
    return payload


def generate_from_problem_type_spec(
    skill_id: str,
    problem_type_spec: dict[str, Any],
    *,
    seed: int | None = None,
) -> dict[str, Any]:
    pt = str(problem_type_spec.get("problem_type_id", "")).strip()

    # ── SOP v0.3.3 最終發布防線：二次函數頂點計算（純數值 vs 素養應用題）雙軌分流 ──
    if pt == "integer_compute_quadratic_vertex":
        difficulty = _resolve_slot_difficulty(problem_type_spec)
        route_seed = seed if seed is not None else 0
        # Extremum textbook sources are applied word problems; do not dilute with
        # pure-formula stems when the skill/problem_type requires application fidelity.
        prefer_application = should_use_application_scenario(skill_id, pt)
        preferred_scenario = str(
            problem_type_spec.get("presentation_variant")
            or problem_type_spec.get("template_variant")
            or problem_type_spec.get("preferred_scenario")
            or ""
        ).strip()
        if prefer_application or route_seed % 2 == 1 or preferred_scenario:
            core_payload = generate_quadratic_extremum_application(
                route_seed,
                pt,
                require_integer=_requires_integer_vertex_answer(problem_type_spec),
                preferred_scenario=preferred_scenario or None,
            )
            payload = _finalize_quadratic_extremum_application_payload(
                core_payload,
                skill_id=skill_id,
                problem_type_id=pt,
                spec=problem_type_spec,
            )
        else:
            core_payload = _slot_quadratic_vertex_extremum_rational(
                route_seed,
                difficulty,
                require_integer=_requires_integer_vertex_answer(problem_type_spec),
            )
            payload = _finalize_quadratic_vertex_extremum_payload(
                core_payload,
                skill_id=skill_id,
                problem_type_id=pt,
                spec=problem_type_spec,
                seed=seed,
                force_direct_formula=True,
            )

        # Component-level presentation variants (e.g. multi-part group-buy) may
        # override the curated integer contract; prefer payload-embedded contract.
        if str(payload.get("answer_type") or "") == "multi_part" and isinstance(
            payload.get("answer_contract"), dict
        ):
            problem_type_spec = dict(problem_type_spec)
            problem_type_spec["answer_contract"] = dict(payload["answer_contract"])
        ac = get_answer_contract(problem_type_spec)
        if str(payload.get("answer_type") or "") == "multi_part" and isinstance(
            payload.get("answer_contract"), dict
        ):
            ac = dict(payload["answer_contract"])
        payload = apply_coordinate_pair_runtime_fields(payload, ac)
        payload = _reinforce_slot_question_text(payload, problem_type_spec)
        payload = finalize_question_text(payload, problem_type_spec)
        errors = validate_generator_payload(payload, skill_id=skill_id, problem_type_spec=problem_type_spec)
        if errors:
            raise RuntimeError(f"generator_semantically_unsafe:{','.join(errors)}")
        return payload

    target_task = str(problem_type_spec.get("target_task", "")).strip()
    inferred_target_task = infer_registered_task_token(problem_type_spec)
    if target_task not in TARGET_TASK_GENERATOR_REGISTRY and inferred_target_task in TARGET_TASK_GENERATOR_REGISTRY:
        problem_type_spec = dict(problem_type_spec)
        problem_type_spec["target_task"] = inferred_target_task
        target_task = inferred_target_task
    slot = resolve_template_slot(problem_type_spec, seed)
    if _requires_vertex_rational_compute(problem_type_spec, pt):
        fn: GeneratorFn | None = _slot_quadratic_vertex_extremum_rational_runtime
    else:
        fn = TARGET_TASK_GENERATOR_REGISTRY.get(target_task) or SLOT_REGISTRY.get(slot)
    if fn is None:
        if _requires_symbolic_coordinate(problem_type_spec):
            raise RuntimeError("pending_template:symbolic_coordinate_slot_required")
        ac = get_answer_contract(problem_type_spec)
        at = str(ac.get("answer_type", "")).strip()
        if at == "single_choice":
            fn = _slot_generic_single_choice
        elif at == "short_answer":
            fn = _slot_generic_short_answer
        elif answer_type_family(at) == "solution_set":
            fn = _slot_two_point_distance_solution_set
        elif answer_type_family(at) in {"numeric_or_radical", "numeric"}:
            fn = _slot_two_point_distance_compute
        else:
            raise RuntimeError(f"slot_generator_not_registered:{slot or at}")
    payload = fn(skill_id, pt, problem_type_spec, seed)
    ac = get_answer_contract(problem_type_spec)
    if isinstance(payload, dict):
        embedded = payload.get("answer_contract")
        if isinstance(ac, dict) and ac and not (
            isinstance(embedded, dict) and str(embedded.get("answer_type") or "").strip()
        ):
            payload["answer_contract"] = dict(ac)
        if isinstance(ac, dict) and ac:
            payload.setdefault("answer_type", ac.get("answer_type"))
            payload.setdefault("checker_key", ac.get("checker_key") or ac.get("checker"))
            payload.setdefault(
                "equivalence_type",
                ac.get("equivalence_type") or ac.get("answer_equivalence"),
            )
    payload = apply_coordinate_pair_runtime_fields(payload, ac)
    payload = _reinforce_slot_question_text(payload, problem_type_spec)
    payload = finalize_question_text(payload, problem_type_spec)
    errors = validate_generator_payload(payload, skill_id=skill_id, problem_type_spec=problem_type_spec)
    if errors:
        raise RuntimeError(f"generator_semantically_unsafe:{','.join(errors)}")
    return payload

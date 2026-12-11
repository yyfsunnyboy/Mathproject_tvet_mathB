# -*- coding: utf-8 -*-
"""Focused regression tests for B1 Ch3 classroom hotfixes."""

from __future__ import annotations

import re
import sympy as sp

from agent_skills_v3.vh_數學B1_PolynomialSyntheticDivision.components.src_4626.generate import (
    generate as gen_synthetic_4626,
)
from agent_skills_v3.vh_數學B1_PolynomialArithmeticOperations.components.src_4718.generate import (
    generate as gen_long_div_choice_4718,
)
from agent_skills_v3.vh_數學B1_PolynomialArithmeticOperations.components.src_4720.generate import (
    generate as gen_long_div_choice_4720,
)
from agent_skills_v3.vh_數學B1_PolynomialArithmeticOperations.components.src_4612.generate import (
    generate as gen_add_sub_mul_4612,
)
from agent_skills_v3.vh_數學B1_PolynomialBasicConcepts.components.src_4716.generate import (
    generate as gen_degree_4716,
)
from agent_skills_v3.vh_數學B1_PolynomialBasicConcepts.components.src_4609.generate import (
    generate as gen_desc_props_4609,
)
from agent_skills_v3.vh_數學B1_PolynomialBasicConcepts.components.src_4629.generate import (
    generate as gen_desc_table_4629,
)
from agent_skills_v3.vh_數學B1_PolynomialEquality.components.src_4611.generate import (
    generate as gen_equality_4611,
)
from core.handwriting_ai_check import (
    HandwritingCheckContext,
    build_handwriting_check_response,
    normalize_multi_part_handwriting_answer,
)


def _extract_poly_exponents_in_order(poly_tex: str) -> list[int]:
    """Extract exponents in the exact order terms appear in a LaTeX polynomial body."""
    body = poly_tex.split("=", 1)[-1].replace(" ", "")
    terms = re.findall(r"[+-]?[^+-]+", body)
    exps: list[int] = []
    for term in terms:
        if "x^" in term:
            m = re.search(r"x\^\{?(\d+)\}?", term)
            assert m is not None, f"unparsed term: {term}"
            exps.append(int(m.group(1)))
        elif "x" in term:
            exps.append(1)
        else:
            exps.append(0)
    return exps


def test_src_4629_emits_table_fill_and_non_descending_stems():
    for seed in range(1, 21):
        payload = gen_desc_table_4629(seed=seed)
        td = payload.get("table_data")
        assert isinstance(td, dict), f"seed={seed} missing table_data"
        assert td.get("type") == "table_fill"
        assert td.get("headers") == ["多項式", "依降冪排列", "次數", "首項係數"]
        blanks = td.get("blank_cells") or []
        assert len(blanks) == 6
        assert [b["field_key"] for b in blanks] == [f"part_{i}" for i in range(1, 7)]

        parts = (payload.get("answer_contract") or {}).get("parts") or []
        assert len(parts) == 6
        for part in parts:
            label = str(part.get("display_label") or part.get("label") or "")
            assert not label.startswith("part_"), f"raw key leaked: {label}"

        qt = str(payload.get("question_text") or "")
        math_spans = re.findall(r"\$([^$]+)\$", qt)
        assert len(math_spans) >= 2
        f_exps = _extract_poly_exponents_in_order(math_spans[0])
        g_exps = _extract_poly_exponents_in_order(math_spans[1])
        assert f_exps != sorted(f_exps, reverse=True), f"seed={seed} f(x) already descending: {math_spans[0]}"
        assert g_exps != sorted(g_exps, reverse=True), f"seed={seed} g(x) already descending: {math_spans[1]}"


def test_src_4609_non_descending_and_preserves_labels():
    for seed in range(1, 21):
        payload = gen_desc_props_4609(seed=seed)
        qt = str(payload.get("question_text") or "")
        m = re.search(r"設\$([^$]+)\$", qt)
        assert m is not None
        exps = _extract_poly_exponents_in_order(m.group(1))
        assert exps != sorted(exps, reverse=True), f"seed={seed} already descending: {m.group(1)}"
        parts = (payload.get("answer_contract") or {}).get("parts") or []
        assert len(parts) == 4
        assert any("降冪" in str(p.get("label") or "") for p in parts)


def test_long_division_choice_recover_quotient_identity_holds():
    x = sp.Symbol("x")
    for seed in range(60):
        payload = gen_long_div_choice_4720(seed=seed)
        qt = str(payload.get("question_text") or "")
        assert "設$f(x)$為多項式" in qt
        # Extract equation: $<lhs>=f(x)\left(<div\right)<rem_suffix>$
        m = re.search(r"且\$([^=]+)=f\(x\)\\left\(([^)]+)\\right\)([^$]*)\$", qt)
        assert m is not None, f"seed={seed} could not parse stem: {qt}"
        lhs_str, div_str, rem_str = m.group(1), m.group(2), m.group(3)
        correct_label = str(payload["answer"]).strip()
        choice_text = next(
            c["text"] for c in payload["choices"] if str(c["label"]).strip() == correct_label
        )

        def _parse(expr: str):
            s = expr.replace("^", "**")
            s = re.sub(r"(\d)(x)", r"\1*\2", s)
            return sp.sympify(s, locals={"x": x})

        lhs_expr = _parse(lhs_str)
        div_expr = _parse(div_str)
        q_expr = _parse(choice_text)
        rem_expr = _parse(rem_str) if rem_str.strip() else sp.Integer(0)
        assert sp.expand(lhs_expr - (q_expr * div_expr + rem_expr)) == 0, (
            f"seed={seed} equation mismatch: {qt} | answer={choice_text}"
        )

def test_3_1_sources_keep_their_mathematical_tasks_and_unique_answers():
    x = sp.Symbol("x")

    def parse(text: str):
        return sp.sympify(re.sub(r"(\d)(x)", r"\1*\2", text.replace("^", "**")), locals={"x": x})

    def marked_choice(payload):
        return next(c["text"] for c in payload["choices"] if c["label"] == payload["answer"])

    for seed in range(60):
        payload = gen_degree_4716(seed=seed)
        stem = payload["question_text"]
        deg_f, deg_g = map(int, re.findall(r"為(\d+)次多項式", stem))
        assert deg_f != deg_g
        assert "a-b=" in stem
        assert int(marked_choice(payload)) == min(deg_f, deg_g)

        payload = gen_long_div_choice_4718(seed=seed)
        stem = payload["question_text"]
        dividend, divisor = map(parse, re.search(r"多項式\$([^$]+)\$除以\$([^$]+)\$", stem).groups())
        assert "餘式為$ax+b$" in stem and "a+b=" in stem
        assert sp.degree(dividend, x) == 4 and sp.degree(divisor, x) == 2
        rem = sp.rem(dividend, divisor, x)
        assert sp.degree(rem, x) == 1
        assert int(marked_choice(payload)) == rem.subs(x, 1)

        payload = gen_add_sub_mul_4612(seed=seed)
        assert r"$f(x)\times g(x)$" in payload["question_text"]
        assert set(payload["answer"]) == {"part_1", "part_2", "part_3"}
        parts = payload["answer_contract"]["parts"]
        assert {part["key"] for part in parts} == set(payload["answer"])



def test_synthetic_division_and_equality_preserve_part_labels():
    syn = gen_synthetic_4626(seed=7)
    syn_parts = (syn.get("answer_contract") or {}).get("parts") or []
    assert any("商式" in str(p.get("label") or "") for p in syn_parts)
    assert any("餘式" in str(p.get("label") or "") for p in syn_parts)

    eq = gen_equality_4611(seed=7)
    eq_parts = (eq.get("answer_contract") or {}).get("parts") or []
    assert "$a$" in str(eq_parts[0].get("label") or "")
    assert "$b$" in str(eq_parts[1].get("label") or "")


def test_handwriting_multipart_named_assignment_and_unclear_mapping_feedback():
    ctx = HandwritingCheckContext(
        question_uid="q-eq-1",
        skill_id="vh_數學B1_PolynomialEquality",
        question_text="若對所有實數$x$皆有$(a+1)x^2+(b-2)x+3=-5x^2+3x+3$，試求實數$a$、$b$之值。",
        answer_type="multi_part",
        correct_answer={"part_1": "-6", "part_2": "5"},
        answer_contract={
            "answer_type": "multi_part",
            "checker": "multi_part_answer_checker",
            "parts": [
                {"key": "part_1", "label": "$a$ 之值", "checker": "integer_checker", "expected_answer": "-6"},
                {"key": "part_2", "label": "$b$ 之值", "checker": "integer_checker", "expected_answer": "5"},
            ],
        },
        checker="multi_part_answer_checker",
    )

    # Natural order: a=-6, b=5
    mapped = normalize_multi_part_handwriting_answer("a=-6, b=5", ctx)
    assert mapped == {"part_1": "-6", "part_2": "5"}

    # Reversed variable order: b=5, a=-6
    mapped_rev = normalize_multi_part_handwriting_answer("b=5, a=-6", ctx)
    assert mapped_rev == {"part_1": "-6", "part_2": "5"}

    # Non-blank payload string (same convention as test_handwriting_completion_runtime.py)
    tiny_png = "data:image/png;base64,Y29ycmVjdC0xNA=="

    # Full check response with a=-6, b=5 -> correct
    ok_res = build_handwriting_check_response(
        image_base64=tiny_png,
        ctx=ctx,
        ai_result={
            "mode": "solution_with_steps",
            "recognized_answer": "a=-6, b=5",
            "recognized_steps": ["a+1=-5 => a=-6", "b-2=3 => b=5"],
            "process_correct": True,
            "confidence": 0.99,
        },
        checker=lambda got, exp, **kw: got == exp,
    )
    assert ok_res["is_correct"] is True
    assert ok_res["final_answer_correct"] is True

    # Unmappable multipart string -> never mislead as "計算有誤"
    unclear_res = build_handwriting_check_response(
        image_base64=tiny_png,
        ctx=ctx,
        ai_result={
            "mode": "solution_with_steps",
            "recognized_answer": "-6 和 5",
            "recognized_steps": ["a+1=-5", "b-2=3"],
            "process_correct": True,
            "confidence": 0.95,
        },
        checker=lambda got, exp, **kw: False,
    )
    assert unclear_res["is_correct"] is False
    assert unclear_res["error_type"] == "multipart_mapping_unclear"
    assert "計算有誤" not in unclear_res["feedback"]
    assert "(1)" in unclear_res["feedback"]


def test_src_4629_table_fill_row_major_submission_passes_check_answer():
    from skills.vh_數學B1_PolynomialBasicConcepts import check as check_basic

    for seed in range(5):
        payload = gen_desc_table_4629(seed=seed)
        td = payload["table_data"]
        cells = td["blank_cells"]
        # Verify row-major cell order matches part_1..part_6 and wide polynomial inputs
        assert [(c["row"], c["col"], c["field_key"]) for c in cells] == [
            (0, 1, "part_1"),
            (0, 2, "part_2"),
            (0, 3, "part_3"),
            (1, 1, "part_4"),
            (1, 2, "part_5"),
            (1, 3, "part_6"),
        ]
        assert cells[0].get("wide") is True and cells[3].get("wide") is True
        assert all(c.get("input_type") == "text" for c in cells)

        # Simulate frontend row-major DOM collection into field_key dict
        ans = payload["answer"]
        submitted = {c["field_key"]: ans[c["field_key"]] for c in cells}
        verdict = check_basic(submitted, ans, question_payload=payload)
        is_ok = verdict.get("correct") if isinstance(verdict, dict) else bool(verdict)
        assert is_ok is True, f"seed {seed} row-major submission failed: {verdict}"


def test_src_4629_wide_flag_survives_table_contract_normalization():
    from core.gencode.table_question_contract import normalize_table_question_payload
    from skills.vh_數學B1_PolynomialBasicConcepts import check as check_basic

    for seed in range(5):
        payload = gen_desc_table_4629(seed=seed)
        normalized = normalize_table_question_payload(payload)
        cells = normalized["table_data"]["blank_cells"]
        wide_by_key = {c["field_key"]: c.get("wide") is True for c in cells}
        assert wide_by_key == {
            "part_1": True,
            "part_2": False,
            "part_3": False,
            "part_4": True,
            "part_5": False,
            "part_6": False,
        }, f"seed {seed} wide flags lost after normalization: {wide_by_key}"

        # Production path: normalized payload + row-major answer_order submission must grade correct.
        ans = normalized["answer"] if isinstance(normalized.get("answer"), dict) else payload["answer"]
        order = normalized["table_data"]["answer_order"]
        submitted = {key: ans[key] for key in order}
        verdict = check_basic(submitted, ans, question_payload=normalized)
        is_ok = verdict.get("correct") if isinstance(verdict, dict) else bool(verdict)
        assert is_ok is True, f"seed {seed} normalized row-major submission failed: {verdict}"


def test_synthetic_division_4_part_handwriting_pair_mapping():
    ctx = HandwritingCheckContext(
        question_uid="q-syn-1",
        skill_id="vh_數學B1_PolynomialSyntheticDivision",
        question_text="試利用綜合除法，求多項式除以 g(x) 的商式及餘式：(1) g(x)=x-2 (2) g(x)=x+1",
        answer_type="multi_part",
        correct_answer={
            "part_1": "-x^2-3x+6",
            "part_2": "-16",
            "part_3": "-x^2-7x-14",
            "part_4": "-32",
        },
        answer_contract={
            "answer_type": "multi_part",
            "parts": [
                {"key": "part_1", "label": "(1) 商式"},
                {"key": "part_2", "label": "(1) 餘式"},
                {"key": "part_3", "label": "(2) 商式"},
                {"key": "part_4", "label": "(2) 餘式"},
            ],
        },
        checker="multi_part_answer_checker",
    )
    mapped = normalize_multi_part_handwriting_answer(
        "(1) -x^2-3x+6, -16\n(2) -x^2-7x-14, -32", ctx
    )
    assert mapped == {
        "part_1": "-x^2-3x+6",
        "part_2": "-16",
        "part_3": "-x^2-7x-14",
        "part_4": "-32",
    }

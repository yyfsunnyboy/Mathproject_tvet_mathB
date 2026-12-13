# -*- coding: utf-8 -*-
"""Multi-field range/IQR answer contract for descriptive statistics."""

from __future__ import annotations

import importlib.util
import re
from statistics import median
import sys
from pathlib import Path

import pytest

from core.checkers.multi_part_answer_checker import check_multi_part_answer
from core.gencode.domain_matrix_adapter import convert_domain_matrix_to_question_payload
from core.domain.statistics.descriptive_statistics_domain import build_descriptive_statistics_matrix

REPO = Path(__file__).resolve().parents[2]


def _generate(component_id: str, seed: int = 3845) -> dict:
    path = REPO / f"agent_skills_v3/vh_數學B4_DispersionMeasures/components/{component_id}/generate.py"
    spec = importlib.util.spec_from_file_location(f"gen_{component_id}", path)
    mod = importlib.util.module_from_spec(spec)
    sys.path.insert(0, str(REPO))
    spec.loader.exec_module(mod)
    return mod.generate(seed=seed)


def test_3845_has_four_numeric_fields() -> None:
    payload = _generate("src_3845", seed=3845)
    ac = payload["answer_contract"]
    parts = ac["parts"]
    assert len(parts) == 4
    keys = [p["field_key"] for p in parts]
    assert keys == ["group_1_range", "group_1_iqr", "group_2_range", "group_2_iqr"]
    assert all(p["checker_key"] == "integer_checker" for p in parts)
    assert payload["answer"] == [75, 32, 24, 15]
    assert len(payload["subquestions"]) == 4
    assert payload["ui_contract"].get("field_groups")


def test_numeric_answers_accept_without_r_iqr_prefix() -> None:
    payload = _generate("src_3845", seed=3845)
    ac = payload["answer_contract"]
    good = check_multi_part_answer([75, 32, 24, 15], payload["answer"], answer_contract=ac, payload=payload)
    assert good["overall_correct"] is True
    bad = check_multi_part_answer(["R=75", "IQR=32", "R=24", "IQR=15"], payload["answer"], answer_contract=ac, payload=payload)
    assert bad["overall_correct"] is False


def test_compare_dispersion_3846_3847_four_fields() -> None:
    for component_id in ("src_3846", "src_3847"):
        payload = _generate(component_id, seed=3846)
        parts = payload["answer_contract"]["parts"]
        assert len(parts) == 4
        assert all(p["checker_key"] in {"integer_checker", "numeric_checker"} for p in parts)


def _oracle_from_visible_stem(stem: str) -> list[int | float]:
    # Use the independently parsed visible values and stdlib median, not the domain givens or checker.
    groups = re.findall(r"\([12]\)\s*(?:[^\d,，；。]+：)?(\d+(?:\s*[,，]\s*\d+)+)", stem)
    assert len(groups) == 2, stem
    answer: list[int | float] = []
    for group in groups:
        values = sorted(map(int, re.findall(r"\d+", group)))
        half = len(values) // 2
        answer.extend([values[-1] - values[0], median(values[-half:]) - median(values[:half])])
    return answer


@pytest.mark.parametrize(("component_id", "verified_source_answer"), [
    ("src_3845", [75, 32, 24, 15]),
    ("src_3846", [15, 9, 22, 13]),
    ("src_3847", [20, 9, 25, 12]),
])
@pytest.mark.parametrize("seed", [7, 19, 41])
def test_range_iqr_checker_matches_visible_source_values(component_id, verified_source_answer, seed) -> None:
    payload = _generate(component_id, seed)
    expected = _oracle_from_visible_stem(payload["question_text"])
    assert expected == verified_source_answer
    assert payload["answer"] == expected
    ac = payload["answer_contract"]
    assert check_multi_part_answer(expected, payload["answer"], answer_contract=ac, payload=payload)["overall_correct"]
    wrong = [expected[0] + 1, *expected[1:]]
    assert not check_multi_part_answer(wrong, payload["answer"], answer_contract=ac, payload=payload)["overall_correct"]


def test_generic_quartile_method_keeps_legacy_behavior_without_opt_in() -> None:
    from core.domain.statistics.descriptive_statistics_core import quartiles_from_values

    data = [5, 17, 18, 18, 27, 31, 32, 32, 50, 80, 80]
    assert quartiles_from_values(data) == (18, 41, 23)
    assert quartiles_from_values(data, method="median_halves_exclusive") == (18, 50, 32)


def test_table_fill_unaffected() -> None:
    matrix = build_descriptive_statistics_matrix(
        seed=42,
        domain_operation="complete_descriptive_statistics_table",
    )
    payload = convert_domain_matrix_to_question_payload(matrix, domain_operation="complete_descriptive_statistics_table")
    assert payload["presentation_mode"] == "table_fill"
    assert payload["answer_contract"]["checker_key"] == "multi_part_answer_checker"

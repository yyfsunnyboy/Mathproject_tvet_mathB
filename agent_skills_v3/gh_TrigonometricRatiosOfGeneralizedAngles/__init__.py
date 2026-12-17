from __future__ import annotations

import importlib.util
from pathlib import Path
from typing import Any

SKILL_ID = 'gh_TrigonometricRatiosOfGeneralizedAngles'
GENERATOR_KEYS = ['src_2101255', 'src_2101257', 'src_2101259', 'src_2101260', 'src_2101261', 'src_2101262', 'src_2101263', 'src_2101264', 'src_2101265', 'src_2101266', 'src_2101267', 'src_2101268', 'src_2101269', 'src_2101270', 'src_2101271', 'src_2101272', 'src_2101273', 'src_2101274', 'src_2101275', 'src_2101276', 'src_2101277', 'src_2101278', 'src_2101279', 'src_2101280']
GENERATOR_SPECS = [{'textbook_example_id': 2101255, 'component_id': 'src_2101255', 'generator_key': 'src_2101255', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'example', 'line_type': 'two_points_trig_ratios', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'two_points_trig_ratios', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 2101255, 'source_order': 2101255, 'sampling_weight': 10.0}, {'textbook_example_id': 2101257, 'component_id': 'src_2101257', 'generator_key': 'src_2101257', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'example', 'line_type': 'cosine_from_sine_and_quadrant', 'answer_type': 'numeric_or_radical', 'answer_value_type': 'numeric_or_radical', 'problem_type_id': 'cosine_from_sine_and_quadrant', 'checker_key': 'expression_checker', 'equivalence_type': None, 'display_order': 2101257, 'source_order': 2101257, 'sampling_weight': 10.0}, {'textbook_example_id': 2101259, 'component_id': 'src_2101259', 'generator_key': 'src_2101259', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'example', 'line_type': 'trig_ratios_from_point', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'trig_ratios_from_point', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 2101259, 'source_order': 2101259, 'sampling_weight': 10.0}, {'textbook_example_id': 2101260, 'component_id': 'src_2101260', 'generator_key': 'src_2101260', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'example', 'line_type': 'exact_positive_reference_angle', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'exact_positive_reference_angle', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 2101260, 'source_order': 2101260, 'sampling_weight': 10.0}, {'textbook_example_id': 2101261, 'component_id': 'src_2101261', 'generator_key': 'src_2101261', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'example', 'line_type': 'exact_negative_reference_angle', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'exact_negative_reference_angle', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 2101261, 'source_order': 2101261, 'sampling_weight': 10.0}, {'textbook_example_id': 2101262, 'component_id': 'src_2101262', 'generator_key': 'src_2101262', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'example', 'line_type': 'trig_axis_values', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'trig_axis_values', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 2101262, 'source_order': 2101262, 'sampling_weight': 10.0}, {'textbook_example_id': 2101263, 'component_id': 'src_2101263', 'generator_key': 'src_2101263', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'example', 'line_type': 'exact_revolution_reduction', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'exact_revolution_reduction', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 2101263, 'source_order': 2101263, 'sampling_weight': 10.0}, {'textbook_example_id': 2101264, 'component_id': 'src_2101264', 'generator_key': 'src_2101264', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'example', 'line_type': 'calculator_sine_cosine_pair', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'calculator_sine_cosine_pair', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 2101264, 'source_order': 2101264, 'sampling_weight': 10.0}, {'textbook_example_id': 2101265, 'component_id': 'src_2101265', 'generator_key': 'src_2101265', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'example', 'line_type': 'remaining_trig_ratios', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'remaining_trig_ratios', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 2101265, 'source_order': 2101265, 'sampling_weight': 10.0}, {'textbook_example_id': 2101266, 'component_id': 'src_2101266', 'generator_key': 'src_2101266', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'example', 'line_type': 'exact_trig_conversion', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'exact_trig_conversion', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 2101266, 'source_order': 2101266, 'sampling_weight': 10.0}, {'textbook_example_id': 2101267, 'component_id': 'src_2101267', 'generator_key': 'src_2101267', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'quiz', 'line_type': 'two_points_trig_ratios', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'two_points_trig_ratios', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 2101267, 'source_order': 2101267, 'sampling_weight': 10.0}, {'textbook_example_id': 2101268, 'component_id': 'src_2101268', 'generator_key': 'src_2101268', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'quiz', 'line_type': 'exact_positive_reference_angle', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'exact_positive_reference_angle', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 2101268, 'source_order': 2101268, 'sampling_weight': 10.0}, {'textbook_example_id': 2101269, 'component_id': 'src_2101269', 'generator_key': 'src_2101269', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'quiz', 'line_type': 'exact_negative_reference_angle', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'exact_negative_reference_angle', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 2101269, 'source_order': 2101269, 'sampling_weight': 10.0}, {'textbook_example_id': 2101270, 'component_id': 'src_2101270', 'generator_key': 'src_2101270', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'quiz', 'line_type': 'axis_trig_table', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'axis_trig_table', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 2101270, 'source_order': 2101270, 'sampling_weight': 10.0}, {'textbook_example_id': 2101271, 'component_id': 'src_2101271', 'generator_key': 'src_2101271', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'quiz', 'line_type': 'exact_revolution_reduction', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'exact_revolution_reduction', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 2101271, 'source_order': 2101271, 'sampling_weight': 10.0}, {'textbook_example_id': 2101272, 'component_id': 'src_2101272', 'generator_key': 'src_2101272', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'quiz', 'line_type': 'calculator_trig_rounding', 'answer_type': 'rational', 'answer_value_type': 'rational', 'problem_type_id': 'calculator_trig_rounding', 'checker_key': 'rational_checker', 'equivalence_type': None, 'display_order': 2101272, 'source_order': 2101272, 'sampling_weight': 10.0}, {'textbook_example_id': 2101273, 'component_id': 'src_2101273', 'generator_key': 'src_2101273', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'quiz', 'line_type': 'quadrant_from_sign_pair', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'quadrant_from_sign_pair', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 2101273, 'source_order': 2101273, 'sampling_weight': 10.0}, {'textbook_example_id': 2101274, 'component_id': 'src_2101274', 'generator_key': 'src_2101274', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'quiz', 'line_type': 'remaining_trig_given_sine', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'remaining_trig_given_sine', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 2101274, 'source_order': 2101274, 'sampling_weight': 10.0}, {'textbook_example_id': 2101275, 'component_id': 'src_2101275', 'generator_key': 'src_2101275', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'example', 'line_type': 'exact_mixed_angle_four', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'exact_mixed_angle_four', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 2101275, 'source_order': 2101275, 'sampling_weight': 10.0}, {'textbook_example_id': 2101276, 'component_id': 'src_2101276', 'generator_key': 'src_2101276', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'example', 'line_type': 'compound_exact_trig_subexpressions', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'compound_exact_trig_subexpressions', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 2101276, 'source_order': 2101276, 'sampling_weight': 10.0}, {'textbook_example_id': 2101277, 'component_id': 'src_2101277', 'generator_key': 'src_2101277', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'example', 'line_type': 'compare_sine_with_ties', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'compare_sine_with_ties', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 2101277, 'source_order': 2101277, 'sampling_weight': 10.0}, {'textbook_example_id': 2101278, 'component_id': 'src_2101278', 'generator_key': 'src_2101278', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'example', 'line_type': 'trig_equality_given_linear_combination', 'answer_type': 'rational', 'answer_value_type': 'rational', 'problem_type_id': 'trig_equality_given_linear_combination', 'checker_key': 'rational_checker', 'equivalence_type': None, 'display_order': 2101278, 'source_order': 2101278, 'sampling_weight': 10.0}, {'textbook_example_id': 2101279, 'component_id': 'src_2101279', 'generator_key': 'src_2101279', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'example', 'line_type': 'shifted_ratios_from_known_sine', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'shifted_ratios_from_known_sine', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 2101279, 'source_order': 2101279, 'sampling_weight': 10.0}, {'textbook_example_id': 2101280, 'component_id': 'src_2101280', 'generator_key': 'src_2101280', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'example', 'line_type': 'obtuse_projection_diagram', 'answer_type': 'solution_set', 'answer_value_type': 'solution_set', 'problem_type_id': 'obtuse_projection_diagram', 'checker_key': 'solution_set_checker', 'equivalence_type': None, 'display_order': 2101280, 'source_order': 2101280, 'sampling_weight': 10.0}]
_COMPONENT_DISPATCH = {'src_2101255': 'components/src_2101255/generate.py', 'src_2101257': 'components/src_2101257/generate.py', 'src_2101259': 'components/src_2101259/generate.py', 'src_2101260': 'components/src_2101260/generate.py', 'src_2101261': 'components/src_2101261/generate.py', 'src_2101262': 'components/src_2101262/generate.py', 'src_2101263': 'components/src_2101263/generate.py', 'src_2101264': 'components/src_2101264/generate.py', 'src_2101265': 'components/src_2101265/generate.py', 'src_2101266': 'components/src_2101266/generate.py', 'src_2101267': 'components/src_2101267/generate.py', 'src_2101268': 'components/src_2101268/generate.py', 'src_2101269': 'components/src_2101269/generate.py', 'src_2101270': 'components/src_2101270/generate.py', 'src_2101271': 'components/src_2101271/generate.py', 'src_2101272': 'components/src_2101272/generate.py', 'src_2101273': 'components/src_2101273/generate.py', 'src_2101274': 'components/src_2101274/generate.py', 'src_2101275': 'components/src_2101275/generate.py', 'src_2101276': 'components/src_2101276/generate.py', 'src_2101277': 'components/src_2101277/generate.py', 'src_2101278': 'components/src_2101278/generate.py', 'src_2101279': 'components/src_2101279/generate.py', 'src_2101280': 'components/src_2101280/generate.py'}
_V3_ROOT = Path(__file__).resolve().parent
_RR_CURSOR = 0
_SHUFFLED_CYCLE = None


def _component_sampling_weight(component_id: str) -> float:
    for row in GENERATOR_SPECS:
        if isinstance(row, dict) and str(row.get("component_id") or "") == component_id:
            return float(row.get("sampling_weight", 1) or 1)
    return 1.0


def _ordered_generator_keys() -> list[str]:
    specs_by_id = {
        str(row.get("component_id") or ""): row
        for row in GENERATOR_SPECS
        if isinstance(row, dict) and str(row.get("component_id") or "")
    }
    return sorted(
        GENERATOR_KEYS,
        key=lambda key: (
            int((specs_by_id.get(key) or {}).get("display_order", 0)),
            int((specs_by_id.get(key) or {}).get("textbook_example_id", 0)),
            key,
        ),
    )


def _load_component_module(component_id: str, module_filename: str) -> Any:
    path = _V3_ROOT / "components" / component_id / module_filename
    module_name = f"v3_{SKILL_ID}_{component_id}_{module_filename.replace('.py', '')}"
    spec = importlib.util.spec_from_file_location(module_name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"component_module_not_found:{component_id}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _pick_component_id(
    seed: int | None = None,
    component_id: str | None = None,
) -> str:
    if component_id and component_id in _COMPONENT_DISPATCH:
        return component_id
    ordered_keys = _ordered_generator_keys()
    if not ordered_keys:
        raise RuntimeError("generator_keys_empty")

    import math
    from functools import reduce

    raw_weights = []
    for key in ordered_keys:
        w = int(_component_sampling_weight(key) or 1)
        raw_weights.append(max(1, w))

    g = reduce(math.gcd, raw_weights) if raw_weights else 1
    normalized_weights = [w // g for w in raw_weights]

    cycle = []
    for key, w in zip(ordered_keys, normalized_weights):
        cycle.extend([key] * w)

    if seed is None:
        global _RR_CURSOR, _SHUFFLED_CYCLE
        if _SHUFFLED_CYCLE is None or _RR_CURSOR >= len(_SHUFFLED_CYCLE):
            import random
            _SHUFFLED_CYCLE = list(cycle)
            random.shuffle(_SHUFFLED_CYCLE)
            _RR_CURSOR = 0
        picked = _SHUFFLED_CYCLE[_RR_CURSOR]
        _RR_CURSOR += 1
        return picked
    else:
        import random
        cycle_len = len(cycle)
        cycle_seed = int(seed) // cycle_len
        shuffled = list(cycle)
        random.Random(cycle_seed).shuffle(shuffled)
        return shuffled[int(seed) % cycle_len]



def _spec_for_component(component_id: str) -> dict[str, Any]:
    for row in GENERATOR_SPECS:
        if isinstance(row, dict) and str(row.get("component_id") or "") == component_id:
            return dict(row)
    return {}


def _minimal_answer_contract(payload: dict[str, Any], spec: dict[str, Any]) -> dict[str, Any]:
    embedded = payload.get("answer_contract")
    if isinstance(embedded, dict) and embedded.get("answer_type"):
        return dict(embedded)
    presentation_mode = str(
        payload.get("presentation_mode")
        or spec.get("presentation_mode")
        or (payload.get("metadata") or {}).get("presentation_mode")
        or "short_answer"
    ).strip()
    answer_type = str(
        payload.get("answer_type")
        or payload.get("answer_value_type")
        or spec.get("answer_type")
        or spec.get("answer_value_type")
        or (payload.get("metadata") or {}).get("answer_type")
        or ("single_choice" if presentation_mode == "single_choice" else "expression")
    ).strip()
    semantic_answer = str(
        payload.get("semantic_answer")
        or (payload.get("metadata") or {}).get("semantic_answer")
        or payload.get("display_answer")
        or payload.get("correct_answer")
        or payload.get("answer")
        or ""
    ).strip()
    if presentation_mode == "single_choice" or answer_type in {"single_choice", "choice", "choice_label"}:
        return {
            "presentation_mode": "single_choice",
            "answer_type": "single_choice",
            "checker": "choice_label_checker",
            "checker_key": "choice_label_checker",
            "answer_equivalence": "choice_label",
            "equivalence": "choice_label",
            "semantic_answer": semantic_answer,
        }
    checker = str(
        spec.get("checker_key")
        or payload.get("checker_key")
        or payload.get("checker_type")
        or payload.get("checker")
        or (payload.get("metadata") or {}).get("checker_key")
        or ""
    ).strip()
    equivalence = str(
        spec.get("equivalence_type")
        or payload.get("equivalence_type")
        or payload.get("answer_equivalence")
        or payload.get("equivalence")
        or (payload.get("metadata") or {}).get("equivalence_type")
        or ""
    ).strip()
    try:
        from core.gencode.answer_contract_gate import _DEFAULT_CONTRACT_BY_ANSWER_TYPE

        default_eq, default_ck = _DEFAULT_CONTRACT_BY_ANSWER_TYPE.get(answer_type, ("", ""))
    except Exception:
        default_eq, default_ck = ("", "")
    if not equivalence:
        equivalence = str(default_eq or "").strip() or "exact_string"
    if not checker:
        checker = str(default_ck or "").strip() or "text_short_checker"
    # Guard: never keep equation checker for non-equation answer types.
    if checker == "linear_equation_equivalent_checker" and answer_type not in {
        "equation",
        "linear_equation",
        "expression",
    }:
        checker = str(default_ck or "").strip() or "text_short_checker"
        equivalence = str(default_eq or "").strip() or equivalence
    return {
        "presentation_mode": presentation_mode or "short_answer",
        "answer_type": answer_type,
        "checker": checker,
        "checker_key": checker,
        "answer_equivalence": equivalence,
        "equivalence": equivalence,
        "semantic_answer": semantic_answer,
    }


def _merge_generator_spec(payload: dict[str, Any], component_id: str) -> dict[str, Any]:
    if not isinstance(payload, dict):
        return payload
    spec = _spec_for_component(component_id)
    out = dict(payload)
    identity_keys = (
        "textbook_example_id",
        "component_id",
        "generator_key",
        "presentation_mode",
        "problem_type_id",
        "source_kind",
        "line_type",
        "display_order",
        "source_order",
        "sampling_weight",
    )
    contract_keys = (
        "answer_type",
        "answer_value_type",
        "checker_key",
        "equivalence_type",
    )
    for key in identity_keys:
        if spec.get(key) is not None:
            out[key] = spec[key]
    for key in contract_keys:
        if spec.get(key) is not None:
            out.setdefault(key, spec[key])
    out.setdefault("component_id", component_id)
    out.setdefault("generator_key", component_id)
    meta = dict(out.get("metadata") or {}) if isinstance(out.get("metadata"), dict) else {}
    for key in (
        "textbook_example_id",
        "component_id",
        "presentation_mode",
        "answer_type",
        "problem_type_id",
        "source_kind",
        "line_type",
        "semantic_answer",
        "checker_key",
        "equivalence_type",
    ):
        if out.get(key) is not None:
            meta.setdefault(key, out.get(key))
        elif spec.get(key) is not None:
            meta.setdefault(key, spec.get(key))
    if out.get("semantic_answer") is not None:
        meta.setdefault("semantic_answer", out.get("semantic_answer"))
    out["metadata"] = meta
    if not isinstance(out.get("answer_contract"), dict) or not out.get("answer_contract"):
        out["answer_contract"] = _minimal_answer_contract(out, spec)
    if out["answer_contract"].get("checker"):
        out["checker"] = out["answer_contract"].get("checker")
        out.setdefault("checker_type", out["answer_contract"].get("checker"))
    if out["answer_contract"].get("answer_equivalence"):
        out["equivalence"] = out["answer_contract"].get("answer_equivalence")
    return out


def generate(
    level: int = 1,
    seed: int | None = None,
    component_id: str | None = None,
    **kwargs: Any,
) -> dict[str, Any]:
    picked = _pick_component_id(seed=seed, component_id=component_id)
    module = _load_component_module(picked, "generate.py")
    generate_fn = getattr(module, "generate", None)
    if not callable(generate_fn):
        raise RuntimeError(f"component_generate_missing:{picked}")
    payload = generate_fn(level=level, seed=seed, component_id=picked, **kwargs)
    if isinstance(payload, dict):
        if not payload.get("component_id"):
            payload["component_id"] = picked
        return _merge_generator_spec(payload, picked)
    return payload


def check(
    user_answer: Any,
    correct_answer: Any,
    question_payload: dict[str, Any] | None = None,
) -> Any:
    payload = dict(question_payload or {})
    component_id = str(payload.get("component_id") or "")
    if component_id and component_id in _COMPONENT_DISPATCH:
        module = _load_component_module(component_id, "generate.py")
        check_fn = getattr(module, "check", None)
        if callable(check_fn):
            return check_fn(user_answer, correct_answer, payload)
    from core.gencode.runtime_skill_wrapper import check_answer

    return check_answer(user_answer, correct_answer, payload=payload)


def get_hint(step: int, question_payload: dict[str, Any] | None = None) -> str:
    payload = dict(question_payload or {})
    component_id = str(payload.get("component_id") or "")
    if component_id and component_id in _COMPONENT_DISPATCH:
        module = _load_component_module(component_id, "get_hint.py")
        hint_fn = getattr(module, "get_hint", None)
        if callable(hint_fn):
            from inspect import signature

            parameters = signature(hint_fn).parameters
            if "stage" in parameters and "question_payload" not in parameters:
                return str(hint_fn(payload, stage=step) or "")
            return str(hint_fn(step, payload) or "")
    return ""

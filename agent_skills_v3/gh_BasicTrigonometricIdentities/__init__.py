from __future__ import annotations

import importlib.util
from pathlib import Path
from typing import Any

SKILL_ID = 'gh_BasicTrigonometricIdentities'
GENERATOR_KEYS = ['src_2101227', 'src_2101228', 'src_2101229', 'src_2101230', 'src_2101231', 'src_2101232', 'src_2101233', 'src_2101234', 'src_2101235', 'src_2101236', 'src_2101237', 'src_2101238', 'src_2101239', 'src_2101240', 'src_2101241', 'src_2101242', 'src_2101243', 'src_2101244', 'src_2101245']
GENERATOR_SPECS = [{'textbook_example_id': 2101227, 'component_id': 'src_2101227', 'generator_key': 'src_2101227', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'example', 'line_type': 'gh_math2_acute_cofunction_and_reciprocal_identities', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'gh_math2_acute_cofunction_and_reciprocal_identities', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 2101227, 'source_order': 2101227, 'sampling_weight': 10.0}, {'textbook_example_id': 2101228, 'component_id': 'src_2101228', 'generator_key': 'src_2101228', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'example', 'line_type': 'gh_math2_acute_sum_to_product_and_cube_sum', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'gh_math2_acute_sum_to_product_and_cube_sum', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 2101228, 'source_order': 2101228, 'sampling_weight': 10.0}, {'textbook_example_id': 2101229, 'component_id': 'src_2101229', 'generator_key': 'src_2101229', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'example', 'line_type': 'gh_math2_parallel_sun_rays_shadow_height', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'gh_math2_parallel_sun_rays_shadow_height', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 2101229, 'source_order': 2101229, 'sampling_weight': 10.0}, {'textbook_example_id': 2101230, 'component_id': 'src_2101230', 'generator_key': 'src_2101230', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'example', 'line_type': 'gh_math2_sign_top_bottom_elevations', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'gh_math2_sign_top_bottom_elevations', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 2101230, 'source_order': 2101230, 'sampling_weight': 10.0}, {'textbook_example_id': 2101231, 'component_id': 'src_2101231', 'generator_key': 'src_2101231', 'presentation_mode': 'multi_choice', 'response_mode': 'multi_choice', 'interaction_type': 'multi_choice', 'source_kind': 'quiz', 'line_type': 'gh_math2_trig_complement_identity_select', 'answer_type': 'multi_choice', 'answer_value_type': 'multi_choice', 'problem_type_id': 'gh_math2_trig_complement_identity_select', 'checker_key': 'choice_label_checker', 'equivalence_type': None, 'display_order': 2101231, 'source_order': 2101231, 'sampling_weight': 10.0}, {'textbook_example_id': 2101232, 'component_id': 'src_2101232', 'generator_key': 'src_2101232', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'quiz', 'line_type': 'gh_math2_paired_complement_and_reciprocal_squares', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'gh_math2_paired_complement_and_reciprocal_squares', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 2101232, 'source_order': 2101232, 'sampling_weight': 10.0}, {'textbook_example_id': 2101233, 'component_id': 'src_2101233', 'generator_key': 'src_2101233', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'quiz', 'line_type': 'gh_math2_acute_difference_to_product_sum_and_cube_difference', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'gh_math2_acute_difference_to_product_sum_and_cube_difference', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 2101233, 'source_order': 2101233, 'sampling_weight': 10.0}, {'textbook_example_id': 2101234, 'component_id': 'src_2101234', 'generator_key': 'src_2101234', 'presentation_mode': 'single_choice', 'response_mode': 'single_choice', 'interaction_type': 'single_choice', 'source_kind': 'quiz', 'line_type': 'gh_math2_slope_rise_floor_choice', 'answer_type': 'choice_label', 'answer_value_type': 'choice_label', 'problem_type_id': 'gh_math2_slope_rise_floor_choice', 'checker_key': 'choice_label_checker', 'equivalence_type': None, 'display_order': 2101234, 'source_order': 2101234, 'sampling_weight': 10.0}, {'textbook_example_id': 2101235, 'component_id': 'src_2101235', 'generator_key': 'src_2101235', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'quiz', 'line_type': 'gh_math2_two_observation_positions_height', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'gh_math2_two_observation_positions_height', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 2101235, 'source_order': 2101235, 'sampling_weight': 10.0}, {'textbook_example_id': 2101236, 'component_id': 'src_2101236', 'generator_key': 'src_2101236', 'presentation_mode': 'single_choice', 'response_mode': 'single_choice', 'interaction_type': 'single_choice', 'source_kind': 'example', 'line_type': 'gh_math2_acute_sin_cos_square_statement', 'answer_type': 'choice_label', 'answer_value_type': 'choice_label', 'problem_type_id': 'gh_math2_acute_sin_cos_square_statement', 'checker_key': 'choice_label_checker', 'equivalence_type': None, 'display_order': 2101236, 'source_order': 2101236, 'sampling_weight': 10.0}, {'textbook_example_id': 2101237, 'component_id': 'src_2101237', 'generator_key': 'src_2101237', 'presentation_mode': 'single_choice', 'response_mode': 'single_choice', 'interaction_type': 'single_choice', 'source_kind': 'example', 'line_type': 'gh_math2_acute_complementary_sine_square_statement', 'answer_type': 'choice_label', 'answer_value_type': 'choice_label', 'problem_type_id': 'gh_math2_acute_complementary_sine_square_statement', 'checker_key': 'choice_label_checker', 'equivalence_type': None, 'display_order': 2101237, 'source_order': 2101237, 'sampling_weight': 10.0}, {'textbook_example_id': 2101238, 'component_id': 'src_2101238', 'generator_key': 'src_2101238', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'example', 'line_type': 'gh_math2_acute_ratios_from_cosine', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'gh_math2_acute_ratios_from_cosine', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 2101238, 'source_order': 2101238, 'sampling_weight': 10.0}, {'textbook_example_id': 2101239, 'component_id': 'src_2101239', 'generator_key': 'src_2101239', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'example', 'line_type': 'gh_math2_binomial_cancellation_and_cofunction_product', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'gh_math2_binomial_cancellation_and_cofunction_product', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 2101239, 'source_order': 2101239, 'sampling_weight': 10.0}, {'textbook_example_id': 2101240, 'component_id': 'src_2101240', 'generator_key': 'src_2101240', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'example', 'line_type': 'gh_math2_acute_sum_to_reciprocal_ratios', 'answer_type': 'rational', 'answer_value_type': 'rational', 'problem_type_id': 'gh_math2_acute_sum_to_reciprocal_ratios', 'checker_key': 'rational_checker', 'equivalence_type': None, 'display_order': 2101240, 'source_order': 2101240, 'sampling_weight': 10.0}, {'textbook_example_id': 2101241, 'component_id': 'src_2101241', 'generator_key': 'src_2101241', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'example', 'line_type': 'gh_math2_reverse_bridge_horizontal_extension', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'gh_math2_reverse_bridge_horizontal_extension', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 2101241, 'source_order': 2101241, 'sampling_weight': 10.0}, {'textbook_example_id': 2101242, 'component_id': 'src_2101242', 'generator_key': 'src_2101242', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'example', 'line_type': 'gh_math2_trig_altitude_two_sines', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'gh_math2_trig_altitude_two_sines', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 2101242, 'source_order': 2101242, 'sampling_weight': 10.0}, {'textbook_example_id': 2101243, 'component_id': 'src_2101243', 'generator_key': 'src_2101243', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'example', 'line_type': 'gh_math2_trig_angle_bisector_construction', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'gh_math2_trig_angle_bisector_construction', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 2101243, 'source_order': 2101243, 'sampling_weight': 10.0}, {'textbook_example_id': 2101244, 'component_id': 'src_2101244', 'generator_key': 'src_2101244', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'example', 'line_type': 'gh_math2_symbolic_acute_sine_to_cosine_tangent', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'gh_math2_symbolic_acute_sine_to_cosine_tangent', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 2101244, 'source_order': 2101244, 'sampling_weight': 10.0}, {'textbook_example_id': 2101245, 'component_id': 'src_2101245', 'generator_key': 'src_2101245', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'example', 'line_type': 'gh_math2_from_two_depressions_tree_height', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'gh_math2_from_two_depressions_tree_height', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 2101245, 'source_order': 2101245, 'sampling_weight': 10.0}]
_COMPONENT_DISPATCH = {'src_2101227': 'components/src_2101227/generate.py', 'src_2101228': 'components/src_2101228/generate.py', 'src_2101229': 'components/src_2101229/generate.py', 'src_2101230': 'components/src_2101230/generate.py', 'src_2101231': 'components/src_2101231/generate.py', 'src_2101232': 'components/src_2101232/generate.py', 'src_2101233': 'components/src_2101233/generate.py', 'src_2101234': 'components/src_2101234/generate.py', 'src_2101235': 'components/src_2101235/generate.py', 'src_2101236': 'components/src_2101236/generate.py', 'src_2101237': 'components/src_2101237/generate.py', 'src_2101238': 'components/src_2101238/generate.py', 'src_2101239': 'components/src_2101239/generate.py', 'src_2101240': 'components/src_2101240/generate.py', 'src_2101241': 'components/src_2101241/generate.py', 'src_2101242': 'components/src_2101242/generate.py', 'src_2101243': 'components/src_2101243/generate.py', 'src_2101244': 'components/src_2101244/generate.py', 'src_2101245': 'components/src_2101245/generate.py'}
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

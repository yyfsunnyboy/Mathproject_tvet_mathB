from __future__ import annotations

import importlib.util
from pathlib import Path
from typing import Any

SKILL_ID = 'gh_CosineRule'
GENERATOR_KEYS = ['src_2101306', 'src_2101307', 'src_2101308', 'src_2101309', 'src_2101310', 'src_2101311', 'src_2101312', 'src_2101313', 'src_2101314', 'src_2101315', 'src_2101316', 'src_2101317', 'src_2101318', 'src_2101319', 'src_2101320', 'src_2101329', 'src_2101330', 'src_2101332']
GENERATOR_SPECS = [{'textbook_example_id': 2101306, 'component_id': 'src_2101306', 'generator_key': 'src_2101306', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'example', 'line_type': 'sas_missing_side', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'sas_missing_side', 'checker_key': 'expression_checker', 'equivalence_type': 'algebraic_equivalent', 'display_order': 2101306, 'source_order': 2101306, 'sampling_weight': 1.0}, {'textbook_example_id': 2101307, 'component_id': 'src_2101307', 'generator_key': 'src_2101307', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'example', 'line_type': 'sss_prescribed_and_largest_angle', 'answer_type': 'multi_part', 'answer_value_type': 'multi_part', 'problem_type_id': 'sss_prescribed_and_largest_angle', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': 'multi_part_answer', 'display_order': 2101307, 'source_order': 2101307, 'sampling_weight': 1.0}, {'textbook_example_id': 2101308, 'component_id': 'src_2101308', 'generator_key': 'src_2101308', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'example', 'line_type': 'shared_angle_nested_triangles', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'shared_angle_nested_triangles', 'checker_key': 'expression_checker', 'equivalence_type': 'algebraic_equivalent', 'display_order': 2101308, 'source_order': 2101308, 'sampling_weight': 1.0}, {'textbook_example_id': 2101309, 'component_id': 'src_2101309', 'generator_key': 'src_2101309', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'example', 'line_type': 'aperture_hexagon_forward', 'answer_type': 'multi_part', 'answer_value_type': 'multi_part', 'problem_type_id': 'aperture_hexagon_forward', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': 'multi_part_answer', 'display_order': 2101309, 'source_order': 2101309, 'sampling_weight': 1.0}, {'textbook_example_id': 2101310, 'component_id': 'src_2101310', 'generator_key': 'src_2101310', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'example', 'line_type': 'survey_lake_sas_integer', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'survey_lake_sas_integer', 'checker_key': 'expression_checker', 'equivalence_type': 'algebraic_equivalent', 'display_order': 2101310, 'source_order': 2101310, 'sampling_weight': 1.0}, {'textbook_example_id': 2101311, 'component_id': 'src_2101311', 'generator_key': 'src_2101311', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'example', 'line_type': 'tower_tangents_and_second_point', 'answer_type': 'multi_part', 'answer_value_type': 'multi_part', 'problem_type_id': 'tower_tangents_and_second_point', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': 'multi_part_answer', 'display_order': 2101311, 'source_order': 2101311, 'sampling_weight': 1.0}, {'textbook_example_id': 2101312, 'component_id': 'src_2101312', 'generator_key': 'src_2101312', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'quiz', 'line_type': 'sas_missing_side', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'sas_missing_side', 'checker_key': 'expression_checker', 'equivalence_type': 'algebraic_equivalent', 'display_order': 2101312, 'source_order': 2101312, 'sampling_weight': 1.0}, {'textbook_example_id': 2101313, 'component_id': 'src_2101313', 'generator_key': 'src_2101313', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'quiz', 'line_type': 'sss_prescribed_and_smallest_angle', 'answer_type': 'multi_part', 'answer_value_type': 'multi_part', 'problem_type_id': 'sss_prescribed_and_smallest_angle', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': 'multi_part_answer', 'display_order': 2101313, 'source_order': 2101313, 'sampling_weight': 1.0}, {'textbook_example_id': 2101314, 'component_id': 'src_2101314', 'generator_key': 'src_2101314', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'quiz', 'line_type': 'sss_median_only', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'sss_median_only', 'checker_key': 'expression_checker', 'equivalence_type': 'algebraic_equivalent', 'display_order': 2101314, 'source_order': 2101314, 'sampling_weight': 1.0}, {'textbook_example_id': 2101315, 'component_id': 'src_2101315', 'generator_key': 'src_2101315', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'quiz', 'line_type': 'aperture_triangle_inverse', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'aperture_triangle_inverse', 'checker_key': 'expression_checker', 'equivalence_type': 'algebraic_equivalent', 'display_order': 2101315, 'source_order': 2101315, 'sampling_weight': 1.0}, {'textbook_example_id': 2101316, 'component_id': 'src_2101316', 'generator_key': 'src_2101316', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'quiz', 'line_type': 'survey_hill_sas_integer', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'survey_hill_sas_integer', 'checker_key': 'expression_checker', 'equivalence_type': 'algebraic_equivalent', 'display_order': 2101316, 'source_order': 2101316, 'sampling_weight': 1.0}, {'textbook_example_id': 2101317, 'component_id': 'src_2101317', 'generator_key': 'src_2101317', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'quiz', 'line_type': 'helicopter_orthogonal_ground_range', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'helicopter_orthogonal_ground_range', 'checker_key': 'expression_checker', 'equivalence_type': 'algebraic_equivalent', 'display_order': 2101317, 'source_order': 2101317, 'sampling_weight': 1.0}, {'textbook_example_id': 2101318, 'component_id': 'src_2101318', 'generator_key': 'src_2101318', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'exercise', 'line_type': 'sas_area_and_bisector', 'answer_type': 'multi_part', 'answer_value_type': 'multi_part', 'problem_type_id': 'sas_area_and_bisector', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': 'multi_part_answer', 'display_order': 2101318, 'source_order': 2101318, 'sampling_weight': 1.0}, {'textbook_example_id': 2101319, 'component_id': 'src_2101319', 'generator_key': 'src_2101319', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'exercise', 'line_type': 'sas_missing_side_given_cosine', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'sas_missing_side_given_cosine', 'checker_key': 'expression_checker', 'equivalence_type': 'algebraic_equivalent', 'display_order': 2101319, 'source_order': 2101319, 'sampling_weight': 1.0}, {'textbook_example_id': 2101320, 'component_id': 'src_2101320', 'generator_key': 'src_2101320', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'exercise', 'line_type': 'sss_angle_and_median', 'answer_type': 'multi_part', 'answer_value_type': 'multi_part', 'problem_type_id': 'sss_angle_and_median', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': 'multi_part_answer', 'display_order': 2101320, 'source_order': 2101320, 'sampling_weight': 1.0}, {'textbook_example_id': 2101329, 'component_id': 'src_2101329', 'generator_key': 'src_2101329', 'presentation_mode': 'single_choice', 'response_mode': 'single_choice', 'interaction_type': 'single_choice', 'source_kind': 'exercise', 'line_type': 'tf_obtuse_opposite_square', 'answer_type': 'single_choice', 'answer_value_type': 'single_choice', 'problem_type_id': 'tf_obtuse_opposite_square', 'checker_key': 'choice_label_checker', 'equivalence_type': 'choice_label', 'display_order': 2101329, 'source_order': 2101329, 'sampling_weight': 1.0}, {'textbook_example_id': 2101330, 'component_id': 'src_2101330', 'generator_key': 'src_2101330', 'presentation_mode': 'single_choice', 'response_mode': 'single_choice', 'interaction_type': 'single_choice', 'source_kind': 'exercise', 'line_type': 'tf_acute_from_three_sides', 'answer_type': 'single_choice', 'answer_value_type': 'single_choice', 'problem_type_id': 'tf_acute_from_three_sides', 'checker_key': 'choice_label_checker', 'equivalence_type': 'choice_label', 'display_order': 2101330, 'source_order': 2101330, 'sampling_weight': 1.0}, {'textbook_example_id': 2101332, 'component_id': 'src_2101332', 'generator_key': 'src_2101332', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'exercise', 'line_type': 'finger_two_cosine_directions', 'answer_type': 'multi_part', 'answer_value_type': 'multi_part', 'problem_type_id': 'finger_two_cosine_directions', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': 'multi_part_answer', 'display_order': 2101332, 'source_order': 2101332, 'sampling_weight': 1.0}]
_COMPONENT_DISPATCH = {'src_2101306': 'components/src_2101306/generate.py', 'src_2101307': 'components/src_2101307/generate.py', 'src_2101308': 'components/src_2101308/generate.py', 'src_2101309': 'components/src_2101309/generate.py', 'src_2101310': 'components/src_2101310/generate.py', 'src_2101311': 'components/src_2101311/generate.py', 'src_2101312': 'components/src_2101312/generate.py', 'src_2101313': 'components/src_2101313/generate.py', 'src_2101314': 'components/src_2101314/generate.py', 'src_2101315': 'components/src_2101315/generate.py', 'src_2101316': 'components/src_2101316/generate.py', 'src_2101317': 'components/src_2101317/generate.py', 'src_2101318': 'components/src_2101318/generate.py', 'src_2101319': 'components/src_2101319/generate.py', 'src_2101320': 'components/src_2101320/generate.py', 'src_2101329': 'components/src_2101329/generate.py', 'src_2101330': 'components/src_2101330/generate.py', 'src_2101332': 'components/src_2101332/generate.py'}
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

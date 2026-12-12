from __future__ import annotations

import importlib.util
from pathlib import Path
from typing import Any

SKILL_ID = 'vh_數學B2_SubSection_4_2_2'
GENERATOR_KEYS = ['src_11853', 'src_11854', 'src_11855', 'src_11856', 'src_11857', 'src_11858', 'src_11865', 'src_11867', 'src_11868', 'src_11869', 'src_11870', 'src_11874', 'src_11878', 'src_11879', 'src_11880', 'src_11881', 'src_11882', 'src_11883']
GENERATOR_SPECS = [{'textbook_example_id': 11853, 'component_id': 'src_11853', 'generator_key': 'src_11853', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'example', 'line_type': 'classify_line_circle_relation', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'classify_line_circle_relation_written', 'checker_key': 'expression_checker', 'equivalence_type': 'algebraic_equivalent', 'display_order': 11853, 'source_order': 11853, 'sampling_weight': 10.0, 'generator_readiness': 'draft'}, {'textbook_example_id': 11854, 'component_id': 'src_11854', 'generator_key': 'src_11854', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'quiz', 'line_type': 'classify_lines_vs_circle_multipart', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'classify_line_circle_relation_written', 'checker_key': 'expression_checker', 'equivalence_type': 'algebraic_equivalent', 'display_order': 11854, 'source_order': 11854, 'sampling_weight': 20.0, 'generator_readiness': 'draft'}, {'textbook_example_id': 11855, 'component_id': 'src_11855', 'generator_key': 'src_11855', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'example', 'line_type': 'solve_line_circle_parameter_range', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'solve_line_circle_parameter_range', 'checker_key': 'expression_checker', 'equivalence_type': 'algebraic_equivalent', 'display_order': 11855, 'source_order': 11855, 'sampling_weight': 10.0, 'generator_readiness': 'draft'}, {'textbook_example_id': 11856, 'component_id': 'src_11856', 'generator_key': 'src_11856', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'quiz', 'line_type': 'solve_line_circle_tangent_parameter', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'solve_line_circle_tangent_parameter_written', 'checker_key': 'expression_checker', 'equivalence_type': 'algebraic_equivalent', 'display_order': 11856, 'source_order': 11856, 'sampling_weight': 20.0, 'generator_readiness': 'draft'}, {'textbook_example_id': 11857, 'component_id': 'src_11857', 'generator_key': 'src_11857', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'example', 'line_type': 'compute_chord_length', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'compute_chord_length', 'checker_key': 'expression_checker', 'equivalence_type': 'algebraic_equivalent', 'display_order': 11857, 'source_order': 11857, 'sampling_weight': 10.0, 'generator_readiness': 'draft'}, {'textbook_example_id': 11858, 'component_id': 'src_11858', 'generator_key': 'src_11858', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'quiz', 'line_type': 'compute_chord_length', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'compute_chord_length', 'checker_key': 'expression_checker', 'equivalence_type': 'algebraic_equivalent', 'display_order': 11858, 'source_order': 11858, 'sampling_weight': 20.0, 'generator_readiness': 'draft'}, {'textbook_example_id': 11865, 'component_id': 'src_11865', 'generator_key': 'src_11865', 'presentation_mode': 'single_choice', 'response_mode': 'single_choice', 'interaction_type': 'single_choice', 'source_kind': 'example', 'line_type': 'count_line_vs_two_circles_intersections', 'answer_type': 'choice', 'answer_value_type': 'choice', 'problem_type_id': 'count_line_vs_two_circles_intersections', 'checker_key': 'choice_label_checker', 'equivalence_type': 'choice_label', 'display_order': 11865, 'source_order': 11865, 'sampling_weight': 10.0, 'generator_readiness': 'draft'}, {'textbook_example_id': 11867, 'component_id': 'src_11867', 'generator_key': 'src_11867', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'example', 'line_type': 'classify_lines_vs_circle_multipart', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'classify_line_circle_relation_written', 'checker_key': 'expression_checker', 'equivalence_type': 'algebraic_equivalent', 'display_order': 11867, 'source_order': 11867, 'sampling_weight': 10.0, 'generator_readiness': 'draft'}, {'textbook_example_id': 11868, 'component_id': 'src_11868', 'generator_key': 'src_11868', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'example', 'line_type': 'solve_line_circle_relation_ranges_multipart', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'solve_line_circle_relation_ranges_multipart', 'checker_key': 'expression_checker', 'equivalence_type': 'algebraic_equivalent', 'display_order': 11868, 'source_order': 11868, 'sampling_weight': 10.0, 'generator_readiness': 'draft'}, {'textbook_example_id': 11869, 'component_id': 'src_11869', 'generator_key': 'src_11869', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'example', 'line_type': 'count_line_circle_intersections', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'count_line_circle_intersections', 'checker_key': 'expression_checker', 'equivalence_type': 'algebraic_equivalent', 'display_order': 11869, 'source_order': 11869, 'sampling_weight': 10.0, 'generator_readiness': 'draft'}, {'textbook_example_id': 11870, 'component_id': 'src_11870', 'generator_key': 'src_11870', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'example', 'line_type': 'compute_chord_length', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'compute_chord_length', 'checker_key': 'expression_checker', 'equivalence_type': 'algebraic_equivalent', 'display_order': 11870, 'source_order': 11870, 'sampling_weight': 10.0, 'generator_readiness': 'draft'}, {'textbook_example_id': 11874, 'component_id': 'src_11874', 'generator_key': 'src_11874', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'example', 'line_type': 'compute_storm_path_length_in_circle', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'compute_storm_path_length_in_circle', 'checker_key': 'expression_checker', 'equivalence_type': 'algebraic_equivalent', 'display_order': 11874, 'source_order': 11874, 'sampling_weight': 10.0, 'generator_readiness': 'draft'}, {'textbook_example_id': 11878, 'component_id': 'src_11878', 'generator_key': 'src_11878', 'presentation_mode': 'single_choice', 'response_mode': 'single_choice', 'interaction_type': 'single_choice', 'source_kind': 'test', 'line_type': 'classify_line_circle_relation_mcq', 'answer_type': 'choice', 'answer_value_type': 'choice', 'problem_type_id': 'classify_line_circle_relation_mcq', 'checker_key': 'choice_label_checker', 'equivalence_type': 'choice_label', 'display_order': 11878, 'source_order': 11878, 'sampling_weight': 30.0, 'generator_readiness': 'draft'}, {'textbook_example_id': 11879, 'component_id': 'src_11879', 'generator_key': 'src_11879', 'presentation_mode': 'single_choice', 'response_mode': 'single_choice', 'interaction_type': 'single_choice', 'source_kind': 'test', 'line_type': 'solve_diameter_chord_parameter_mcq', 'answer_type': 'choice', 'answer_value_type': 'choice', 'problem_type_id': 'solve_diameter_chord_parameter_mcq', 'checker_key': 'choice_label_checker', 'equivalence_type': 'choice_label', 'display_order': 11879, 'source_order': 11879, 'sampling_weight': 30.0, 'generator_readiness': 'draft'}, {'textbook_example_id': 11880, 'component_id': 'src_11880', 'generator_key': 'src_11880', 'presentation_mode': 'single_choice', 'response_mode': 'single_choice', 'interaction_type': 'single_choice', 'source_kind': 'test', 'line_type': 'solve_line_circle_tangent_parameter', 'answer_type': 'choice', 'answer_value_type': 'choice', 'problem_type_id': 'solve_line_circle_tangent_parameter_choice', 'checker_key': 'choice_label_checker', 'equivalence_type': 'choice_label', 'display_order': 11880, 'source_order': 11880, 'sampling_weight': 30.0, 'generator_readiness': 'draft'}, {'textbook_example_id': 11881, 'component_id': 'src_11881', 'generator_key': 'src_11881', 'presentation_mode': 'single_choice', 'response_mode': 'single_choice', 'interaction_type': 'single_choice', 'source_kind': 'test', 'line_type': 'compute_triangle_center_chord_area', 'answer_type': 'choice', 'answer_value_type': 'choice', 'problem_type_id': 'compute_triangle_center_chord_area', 'checker_key': 'choice_label_checker', 'equivalence_type': 'choice_label', 'display_order': 11881, 'source_order': 11881, 'sampling_weight': 30.0, 'generator_readiness': 'draft'}, {'textbook_example_id': 11882, 'component_id': 'src_11882', 'generator_key': 'src_11882', 'presentation_mode': 'single_choice', 'response_mode': 'single_choice', 'interaction_type': 'single_choice', 'source_kind': 'test', 'line_type': 'classify_line_circle_relation_mcq', 'answer_type': 'choice', 'answer_value_type': 'choice', 'problem_type_id': 'classify_line_circle_relation_mcq', 'checker_key': 'choice_label_checker', 'equivalence_type': 'choice_label', 'display_order': 11882, 'source_order': 11882, 'sampling_weight': 30.0, 'generator_readiness': 'draft'}, {'textbook_example_id': 11883, 'component_id': 'src_11883', 'generator_key': 'src_11883', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'test', 'line_type': 'solve_axis_tangent_parameter', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'solve_axis_tangent_parameter', 'checker_key': 'expression_checker', 'equivalence_type': 'algebraic_equivalent', 'display_order': 11883, 'source_order': 11883, 'sampling_weight': 30.0, 'generator_readiness': 'draft'}]
_COMPONENT_DISPATCH = {'src_11853': 'components/src_11853/generate.py', 'src_11854': 'components/src_11854/generate.py', 'src_11855': 'components/src_11855/generate.py', 'src_11856': 'components/src_11856/generate.py', 'src_11857': 'components/src_11857/generate.py', 'src_11858': 'components/src_11858/generate.py', 'src_11865': 'components/src_11865/generate.py', 'src_11867': 'components/src_11867/generate.py', 'src_11868': 'components/src_11868/generate.py', 'src_11869': 'components/src_11869/generate.py', 'src_11870': 'components/src_11870/generate.py', 'src_11874': 'components/src_11874/generate.py', 'src_11878': 'components/src_11878/generate.py', 'src_11879': 'components/src_11879/generate.py', 'src_11880': 'components/src_11880/generate.py', 'src_11881': 'components/src_11881/generate.py', 'src_11882': 'components/src_11882/generate.py', 'src_11883': 'components/src_11883/generate.py'}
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

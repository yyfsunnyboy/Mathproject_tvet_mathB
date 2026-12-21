from __future__ import annotations

import importlib.util
from pathlib import Path
from typing import Any

SKILL_ID = 'gh_ApplicationsOfExponentialFunctions'
GENERATOR_KEYS = ['src_2101505', 'src_2101510', 'src_2101506', 'src_2101511', 'src_2101507', 'src_2101512', 'src_2101508', 'src_2101513', 'src_2101509', 'src_2101514', 'src_2101515', 'src_2101516', 'src_2101517', 'src_2101518', 'src_2101519', 'src_2101520', 'src_2101521', 'src_2101522']
GENERATOR_SPECS = [{'textbook_example_id': 2101505, 'component_id': 'src_2101505', 'generator_key': 'src_2101505', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u05_solve_common_base_and_positive_substitution', 'checker_key': 'math3a_u05_verified_answer_checker', 'equivalence_type': 'math3a_u05_verified', 'display_order': 8, 'source_order': 8, 'sampling_weight': 1.0}, {'textbook_example_id': 2101510, 'component_id': 'src_2101510', 'generator_key': 'src_2101510', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u05_solve_quadratic_exponent_and_two_positive_roots', 'checker_key': 'math3a_u05_verified_answer_checker', 'equivalence_type': 'math3a_u05_verified', 'display_order': 9, 'source_order': 9, 'sampling_weight': 1.0}, {'textbook_example_id': 2101506, 'component_id': 'src_2101506', 'generator_key': 'src_2101506', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u05_compare_values_decreasing_base', 'checker_key': 'math3a_u05_verified_answer_checker', 'equivalence_type': 'math3a_u05_verified', 'display_order': 10, 'source_order': 10, 'sampling_weight': 1.0}, {'textbook_example_id': 2101511, 'component_id': 'src_2101511', 'generator_key': 'src_2101511', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u05_compare_radicals_with_common_base', 'checker_key': 'math3a_u05_verified_answer_checker', 'equivalence_type': 'math3a_u05_verified', 'display_order': 11, 'source_order': 11, 'sampling_weight': 1.0}, {'textbook_example_id': 2101507, 'component_id': 'src_2101507', 'generator_key': 'src_2101507', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u05_solve_strict_exponential_inequality', 'checker_key': 'math3a_u05_verified_answer_checker', 'equivalence_type': 'math3a_u05_verified', 'display_order': 12, 'source_order': 12, 'sampling_weight': 1.0}, {'textbook_example_id': 2101512, 'component_id': 'src_2101512', 'generator_key': 'src_2101512', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u05_solve_mixed_endpoint_exponential_inequalities', 'checker_key': 'math3a_u05_verified_answer_checker', 'equivalence_type': 'math3a_u05_verified', 'display_order': 13, 'source_order': 13, 'sampling_weight': 1.0}, {'textbook_example_id': 2101508, 'component_id': 'src_2101508', 'generator_key': 'src_2101508', 'presentation_mode': 'single_choice', 'response_mode': 'single_choice', 'interaction_type': 'single_choice', 'source_kind': 'example', 'line_type': None, 'answer_type': 'choice_label', 'answer_value_type': 'choice_label', 'problem_type_id': 'm3a_u05_estimate_strict_decay_age', 'checker_key': 'math3a_u05_verified_answer_checker', 'equivalence_type': 'math3a_u05_verified', 'display_order': 14, 'source_order': 14, 'sampling_weight': 1.0}, {'textbook_example_id': 2101513, 'component_id': 'src_2101513', 'generator_key': 'src_2101513', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u05_derive_strict_decay_threshold', 'checker_key': 'math3a_u05_verified_answer_checker', 'equivalence_type': 'math3a_u05_verified', 'display_order': 15, 'source_order': 15, 'sampling_weight': 1.0}, {'textbook_example_id': 2101509, 'component_id': 'src_2101509', 'generator_key': 'src_2101509', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u05_simple_and_compound_interest', 'checker_key': 'math3a_u05_verified_answer_checker', 'equivalence_type': 'math3a_u05_verified', 'display_order': 16, 'source_order': 16, 'sampling_weight': 1.0}, {'textbook_example_id': 2101514, 'component_id': 'src_2101514', 'generator_key': 'src_2101514', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u05_compare_rounded_interest_difference', 'checker_key': 'math3a_u05_verified_answer_checker', 'equivalence_type': 'math3a_u05_verified', 'display_order': 17, 'source_order': 17, 'sampling_weight': 1.0}, {'textbook_example_id': 2101515, 'component_id': 'src_2101515', 'generator_key': 'src_2101515', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u05_worksheet_08_task', 'checker_key': 'math3a_u05_verified_answer_checker', 'equivalence_type': 'math3a_u05_verified', 'display_order': 25, 'source_order': 25, 'sampling_weight': 1.0}, {'textbook_example_id': 2101516, 'component_id': 'src_2101516', 'generator_key': 'src_2101516', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u05_worksheet_09_task', 'checker_key': 'math3a_u05_verified_answer_checker', 'equivalence_type': 'math3a_u05_verified', 'display_order': 26, 'source_order': 26, 'sampling_weight': 1.0}, {'textbook_example_id': 2101517, 'component_id': 'src_2101517', 'generator_key': 'src_2101517', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u05_worksheet_10_task', 'checker_key': 'math3a_u05_verified_answer_checker', 'equivalence_type': 'math3a_u05_verified', 'display_order': 27, 'source_order': 27, 'sampling_weight': 1.0}, {'textbook_example_id': 2101518, 'component_id': 'src_2101518', 'generator_key': 'src_2101518', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u05_worksheet_11_task', 'checker_key': 'math3a_u05_verified_answer_checker', 'equivalence_type': 'math3a_u05_verified', 'display_order': 28, 'source_order': 28, 'sampling_weight': 1.0}, {'textbook_example_id': 2101519, 'component_id': 'src_2101519', 'generator_key': 'src_2101519', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u05_worksheet_12_task', 'checker_key': 'math3a_u05_verified_answer_checker', 'equivalence_type': 'math3a_u05_verified', 'display_order': 29, 'source_order': 29, 'sampling_weight': 1.0}, {'textbook_example_id': 2101520, 'component_id': 'src_2101520', 'generator_key': 'src_2101520', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u05_worksheet_13_task', 'checker_key': 'math3a_u05_verified_answer_checker', 'equivalence_type': 'math3a_u05_verified', 'display_order': 30, 'source_order': 30, 'sampling_weight': 1.0}, {'textbook_example_id': 2101521, 'component_id': 'src_2101521', 'generator_key': 'src_2101521', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u05_worksheet_14_task', 'checker_key': 'math3a_u05_verified_answer_checker', 'equivalence_type': 'math3a_u05_verified', 'display_order': 31, 'source_order': 31, 'sampling_weight': 1.0}, {'textbook_example_id': 2101522, 'component_id': 'src_2101522', 'generator_key': 'src_2101522', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u05_worksheet_15_task', 'checker_key': 'math3a_u05_verified_answer_checker', 'equivalence_type': 'math3a_u05_verified', 'display_order': 32, 'source_order': 32, 'sampling_weight': 1.0}]
_COMPONENT_DISPATCH = {'src_2101505': 'components/src_2101505/generate.py', 'src_2101510': 'components/src_2101510/generate.py', 'src_2101506': 'components/src_2101506/generate.py', 'src_2101511': 'components/src_2101511/generate.py', 'src_2101507': 'components/src_2101507/generate.py', 'src_2101512': 'components/src_2101512/generate.py', 'src_2101508': 'components/src_2101508/generate.py', 'src_2101513': 'components/src_2101513/generate.py', 'src_2101509': 'components/src_2101509/generate.py', 'src_2101514': 'components/src_2101514/generate.py', 'src_2101515': 'components/src_2101515/generate.py', 'src_2101516': 'components/src_2101516/generate.py', 'src_2101517': 'components/src_2101517/generate.py', 'src_2101518': 'components/src_2101518/generate.py', 'src_2101519': 'components/src_2101519/generate.py', 'src_2101520': 'components/src_2101520/generate.py', 'src_2101521': 'components/src_2101521/generate.py', 'src_2101522': 'components/src_2101522/generate.py'}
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
    return False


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

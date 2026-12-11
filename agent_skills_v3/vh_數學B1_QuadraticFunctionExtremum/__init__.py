from __future__ import annotations



import importlib.util

from pathlib import Path

from typing import Any



SKILL_ID = 'vh_數學B1_QuadraticFunctionExtremum'

GENERATOR_KEYS = ['src_4454', 'src_4455', 'src_4457', 'src_4458', 'src_4459', 'src_4463', 'src_4464', 'src_4465', 'src_4469', 'src_4470', 'src_4471', 'src_4472', 'src_4502']

GENERATOR_SPECS = [{'textbook_example_id': 4454, 'component_id': 'src_4454', 'generator_key': 'src_4454', 'presentation_mode': 'short_answer', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': 'quadratic_graph_features_from_standard_form', 'answer_type': 'multi_part', 'answer_value_type': 'multi_part', 'problem_type_id': 'quadratic_graph_features_from_standard_form', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': 'numeric_exact', 'display_order': 4454, 'source_order': 4454, 'sampling_weight': 10.0, 'generator_readiness': 'runtime_ready'}, {'textbook_example_id': 4455, 'component_id': 'src_4455', 'generator_key': 'src_4455', 'presentation_mode': 'short_answer', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': 'quadratic_graph_features_from_standard_form', 'answer_type': 'multi_part', 'answer_value_type': 'multi_part', 'problem_type_id': 'quadratic_graph_features_from_standard_form', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': 'numeric_exact', 'display_order': 4455, 'source_order': 4455, 'sampling_weight': 10.0, 'generator_readiness': 'runtime_ready'}, {'textbook_example_id': 4457, 'component_id': 'src_4457', 'generator_key': 'src_4457', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'example', 'line_type': 'compute_quadratic_vertex', 'answer_type': 'integer', 'answer_value_type': 'integer', 'problem_type_id': 'quadratic_extremum_build_model', 'checker_key': 'integer_checker', 'equivalence_type': 'numeric_exact', 'display_order': 4457, 'source_order': 4457, 'sampling_weight': 10.0, 'generator_readiness': 'runtime_ready'}, {'textbook_example_id': 4458, 'component_id': 'src_4458', 'generator_key': 'src_4458', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'example', 'line_type': 'integer_quadratic_vertex_or_parameter_computation', 'answer_type': 'integer', 'answer_value_type': 'integer', 'problem_type_id': 'integer_quadratic_vertex_or_parameter_computation_written', 'checker_key': 'integer_checker', 'equivalence_type': 'numeric_exact', 'display_order': 4458, 'source_order': 4458, 'sampling_weight': 10.0, 'generator_readiness': 'runtime_ready'}, {'textbook_example_id': 4459, 'component_id': 'src_4459', 'generator_key': 'src_4459', 'presentation_mode': 'short_answer', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': 'integer_compute_quadratic_vertex', 'answer_type': 'multi_part', 'answer_value_type': 'multi_part', 'problem_type_id': 'integer_compute_quadratic_vertex_written', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': 'numeric_exact', 'display_order': 4459, 'source_order': 4459, 'sampling_weight': 10.0, 'generator_readiness': 'runtime_ready'}, {'textbook_example_id': 4463, 'component_id': 'src_4463', 'generator_key': 'src_4463', 'presentation_mode': 'short_answer', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': 'quadratic_graph_features_from_standard_form', 'answer_type': 'multi_part', 'answer_value_type': 'multi_part', 'problem_type_id': 'quadratic_graph_features_from_standard_form', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': 'numeric_exact', 'display_order': 4463, 'source_order': 4463, 'sampling_weight': 10.0, 'generator_readiness': 'runtime_ready'}, {'textbook_example_id': 4464, 'component_id': 'src_4464', 'generator_key': 'src_4464', 'presentation_mode': 'short_answer', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': 'integer_quadratic_vertex_or_parameter_computation', 'answer_type': 'multi_part', 'answer_value_type': 'multi_part', 'problem_type_id': 'integer_quadratic_vertex_or_parameter_computation_written', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': 'rational_equivalent', 'display_order': 4464, 'source_order': 4464, 'sampling_weight': 10.0, 'generator_readiness': 'runtime_ready'}, {'textbook_example_id': 4465, 'component_id': 'src_4465', 'generator_key': 'src_4465', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'example', 'line_type': 'compute_quadratic_vertex', 'answer_type': 'integer', 'answer_value_type': 'integer', 'problem_type_id': 'quadratic_extremum_build_model', 'checker_key': 'integer_checker', 'equivalence_type': 'numeric_exact', 'display_order': 4465, 'source_order': 4465, 'sampling_weight': 10.0, 'generator_readiness': 'runtime_ready'}, {'textbook_example_id': 4469, 'component_id': 'src_4469', 'generator_key': 'src_4469', 'presentation_mode': 'short_answer', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': 'quadratic_graph_features_from_standard_form', 'answer_type': 'multi_part', 'answer_value_type': 'multi_part', 'problem_type_id': 'quadratic_graph_features_from_standard_form', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': 'numeric_exact', 'display_order': 4469, 'source_order': 4469, 'sampling_weight': 10.0, 'generator_readiness': 'runtime_ready'}, {'textbook_example_id': 4470, 'component_id': 'src_4470', 'generator_key': 'src_4470', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'example', 'line_type': 'integer_quadratic_vertex_or_parameter_computation', 'answer_type': 'integer', 'answer_value_type': 'integer', 'problem_type_id': 'integer_quadratic_vertex_or_parameter_computation_written', 'checker_key': 'integer_checker', 'equivalence_type': 'rational_equivalent', 'display_order': 4470, 'source_order': 4470, 'sampling_weight': 10.0, 'generator_readiness': 'runtime_ready'}, {'textbook_example_id': 4471, 'component_id': 'src_4471', 'generator_key': 'src_4471', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'example', 'line_type': 'compute_quadratic_vertex', 'answer_type': 'integer', 'answer_value_type': 'integer', 'problem_type_id': 'quadratic_extremum_build_model', 'checker_key': 'integer_checker', 'equivalence_type': 'numeric_exact', 'display_order': 4471, 'source_order': 4471, 'sampling_weight': 10.0, 'generator_readiness': 'runtime_ready'}, {'textbook_example_id': 4472, 'component_id': 'src_4472', 'generator_key': 'src_4472', 'presentation_mode': 'single_choice', 'response_mode': 'choice', 'interaction_type': 'choice', 'source_kind': 'example', 'line_type': 'integer_quadratic_vertex_or_parameter_computation', 'answer_type': 'single_choice', 'answer_value_type': 'choice_label', 'problem_type_id': 'integer_quadratic_vertex_or_parameter_computation_multiple_choice', 'checker_key': 'choice_label_checker', 'equivalence_type': 'numeric_exact', 'display_order': 4472, 'source_order': 4472, 'sampling_weight': 10.0, 'generator_readiness': 'runtime_ready'}, {'textbook_example_id': 4502, 'component_id': 'src_4502', 'generator_key': 'src_4502', 'presentation_mode': 'single_choice', 'response_mode': 'choice', 'interaction_type': 'choice', 'source_kind': 'example', 'line_type': 'integer_compute_quadratic_vertex', 'answer_type': 'single_choice', 'answer_value_type': 'choice_label', 'problem_type_id': 'integer_compute_quadratic_vertex_multiple_choice', 'checker_key': 'choice_label_checker', 'equivalence_type': 'numeric_exact', 'display_order': 4502, 'source_order': 4502, 'sampling_weight': 10.0, 'generator_readiness': 'runtime_ready'}]

_COMPONENT_DISPATCH = {'src_4454': 'components/src_4454/generate.py', 'src_4455': 'components/src_4455/generate.py', 'src_4457': 'components/src_4457/generate.py', 'src_4458': 'components/src_4458/generate.py', 'src_4459': 'components/src_4459/generate.py', 'src_4463': 'components/src_4463/generate.py', 'src_4464': 'components/src_4464/generate.py', 'src_4465': 'components/src_4465/generate.py', 'src_4469': 'components/src_4469/generate.py', 'src_4470': 'components/src_4470/generate.py', 'src_4471': 'components/src_4471/generate.py', 'src_4472': 'components/src_4472/generate.py', 'src_4502': 'components/src_4502/generate.py'}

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

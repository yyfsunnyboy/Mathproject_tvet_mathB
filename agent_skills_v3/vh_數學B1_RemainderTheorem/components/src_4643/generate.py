from __future__ import annotations

from typing import Any

from core.domain.polynomial_domain import build_polynomial_matrix
from core.gencode.domain_matrix_adapter import convert_domain_matrix_to_question_payload

PRESENTATION_MODE = "short_answer"
ANSWER_TYPE = "multi_part"
PROBLEM_TYPE_ID = "remainder_theorem_high_deg_value_written"
TEXTBOOK_EXAMPLE_ID = 4643
DEFAULT_COMPONENT_ID = "src_4643" if TEXTBOOK_EXAMPLE_ID else ""

SOURCE_PROBLEM_TEXT = "多項式$f\\left( x \\right)=7{{x}^{6}}-50{{x}^{5}}+10{{x}^{4}}-22{{x}^{3}}+10{{x}^{2}}-20x+2$，試求：(1)$f\\left( 7 \\right)$的值。(2)$f\\left( x \\right)$除以x − 7的餘式。"




def generate(level: int = 1, seed: int | None = None, **kwargs: Any) -> dict[str, Any]:
    from core.gencode.pipeline_orchestrator import _v3_invoke_domain_entrypoint
    from core.gencode.domain_matrix_adapter import normalize_domain_payload_to_v3_matrix

    norm_context = {
        "skill_id": "vh_數學B1_RemainderTheorem",
        "problem_type_id": PROBLEM_TYPE_ID,
        "seed": seed,
        "curriculum_profile": "vocational_high_b",
        "difficulty_profile": "easy",
        "answer_schema_key": "",
        "presentation_mode": PRESENTATION_MODE,
        "answer_type": ANSWER_TYPE,
        "fixed_domain_key": "algebra.polynomial",
    }

    constraints = dict({'v3_induced_spec': {'classification_status': 'resolved', 'skill_id': 'vh_數學B1_RemainderTheorem', 'source_example_id': 4643, 'textbook_example_id': 4643, 'source_hash': 'c5f8a1bd8e0c5a11fcdf1aa764e8d899', 'problem_type_id': 'remainder_theorem_high_deg_value_written', 'required_capabilities': ['remainder_theorem_evaluate'], 'classification_source': 'phase1_rule_pack', 'presentation_mode': 'short_answer', 'answer_contract': {'answer_type': 'expression', 'checker_key': 'expression_checker', 'equivalence_type': 'algebraic_equivalent'}, 'answer_type': 'expression'}, 'phase1_classification': {'classification_status': 'resolved', 'skill_id': 'vh_數學B1_RemainderTheorem', 'source_example_id': 4643, 'textbook_example_id': 4643, 'source_hash': 'c5f8a1bd8e0c5a11fcdf1aa764e8d899', 'problem_type_id': 'remainder_theorem_high_deg_value_written', 'required_capabilities': ['remainder_theorem_evaluate'], 'classification_source': 'phase1_rule_pack', 'presentation_mode': 'short_answer', 'answer_contract': {'answer_type': 'expression', 'checker_key': 'expression_checker', 'equivalence_type': 'algebraic_equivalent'}, 'answer_type': 'expression'}, 'problem_type_id': 'remainder_theorem_high_deg_value_written', 'required_capabilities': ['remainder_theorem_evaluate'], 'classification_source': 'phase1_rule_pack', 'source_hash': 'c5f8a1bd8e0c5a11fcdf1aa764e8d899', 'presentation_mode': 'short_answer', 'answer_contract': {'answer_type': 'expression', 'checker_key': 'expression_checker', 'equivalence_type': 'algebraic_equivalent'}, 'source_example_id': 4643, 'answer_type': 'expression', 'exact_task_operation': '', 'domain_resolution': {'skill_id': 'vh_數學B1_RemainderTheorem', 'fixed_domain_key': 'algebra.polynomial', 'resolution_source': 'confirmed_binding', 'binding_status': 'confirmed', 'required_capabilities': ['remainder_theorem_evaluate'], 'matched_capabilities': ['remainder_theorem_evaluate'], 'selected_operation': 'remainder_theorem_evaluate', 'registry_revision': '2026-06-23-v1.8', 'domain_module': 'core.domain.polynomial_domain', 'entrypoint': 'build_polynomial_matrix', 'allowed_operations': ['remainder_theorem_evaluate'], 'curriculum_profile': 'vocational_high_b'}, 'skill_id': 'vh_數學B1_RemainderTheorem'})

    constraints["source_problem_text"] = SOURCE_PROBLEM_TEXT
    constraints["source_question_text"] = SOURCE_PROBLEM_TEXT
    constraints["presentation_mode"] = PRESENTATION_MODE
    constraints["skill_id"] = "vh_數學B1_RemainderTheorem"

    matrix = _v3_invoke_domain_entrypoint(
        build_polynomial_matrix,
        entrypoint_name="build_polynomial_matrix",
        domain_operation="remainder_theorem_evaluate",
        seed=seed,
        curriculum_profile="vocational_high_b",
        difficulty_profile="easy",
        constraints=constraints,
    )
    matrix = normalize_domain_payload_to_v3_matrix(matrix, norm_context)

    component_id = str(kwargs.get("component_id") or DEFAULT_COMPONENT_ID or "")
    payload = convert_domain_matrix_to_question_payload(
        matrix,
        presentation_mode=PRESENTATION_MODE,
        answer_type=ANSWER_TYPE,
        problem_type_id=PROBLEM_TYPE_ID,
        component_id=component_id or None,
        textbook_example_id=TEXTBOOK_EXAMPLE_ID or None,
        answer_schema_key="",
        domain_operation="remainder_theorem_evaluate",
        seed=seed,
    )

    # v1.12 topology alignment: ensure multi_part answer_contract.parts (preserve semantic labels)
    if isinstance(payload.get("answer"), dict):
        _ans = payload["answer"]
        _existing_parts = {
            str(p.get("key") or p.get("field_key") or ""): p
            for p in ((payload.get("answer_contract") or {}).get("parts") or [])
            if isinstance(p, dict)
        }
        _parts = []
        for _k, _v in sorted(_ans.items(), key=lambda kv: str(kv[0])):
            _chk = "integer_checker" if str(_v).strip().lstrip("+-").isdigit() else "expression_checker"
            _prev = _existing_parts.get(str(_k)) or {}
            _lbl = str(_prev.get("display_label") or _prev.get("label") or _k)
            _parts.append({
                "key": str(_k),
                "label": _lbl,
                "display_label": _lbl,
                "checker": _chk,
                "checker_key": _chk,
                "equivalence_type": "numeric_exact" if _chk == "integer_checker" else "algebraic_equivalent",
                "expected_answer": _v,
            })
        _ac = dict(payload.get("answer_contract") or {})
        _ac.update({
            "answer_type": "multi_part",
            "checker": "multi_part_answer_checker",
            "checker_key": "multi_part_answer_checker",
            "equivalence_type": "multi_part_answer",
            "parts": _parts,
        })
        payload["answer_type"] = "multi_part"
        payload["answer_contract"] = _ac
        payload["checker"] = "multi_part_answer_checker"
        payload["checker_key"] = "multi_part_answer_checker"
    if component_id:
        payload["component_id"] = component_id
    payload["seed"] = seed
    return payload

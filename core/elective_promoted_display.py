def restore_promoted_elective_display_contract(generated, prefix):
    """Use only reviewed, pinned promoted source payloads for elective UI metadata.

    The candidate runtime intentionally rejects a promoted checker.  Its
    serializer gates must therefore also recognize the approved domain
    payload, rather than silently dropping keyboard/graded/figure metadata.
    """
    from importlib import import_module

    domains = {'elective_a1_u01': 'elective_a1_u01_sequence_limits', 'elective_a1_u02': 'elective_a1_u02_function_limits', 'elective_a1_u03': 'elective_a1_u03_differentiation', 'elective_a1_u04': 'elective_a1_u04_function_properties', 'elective_a1_u05': 'elective_a1_u05_integration', 'elective_a1_u06': 'elective_a1_u06_integral_applications', 'elective_a2_u01': 'elective_a2_u01_discrete_random_variables', 'elective_a2_u02': 'elective_a2_u02_binomial_geometric', 'elective_a2_u03': 'elective_a2_u03_complex_polynomial_roots', 'elective_a2_u04': 'elective_a2_u04_complex_geometry', 'elective_a2_u05': 'elective_a2_u05_parabola', 'elective_a2_u06': 'elective_a2_u06_ellipse', 'elective_a2_u07': 'elective_a2_u07_hyperbola'}
    name = domains.get(prefix)
    if not name or not isinstance(generated, dict):
        return False
    contract = generated.get("answer_contract") or {}
    if contract.get("checker_key") != prefix + "_verified_answer_checker":
        return False
    domain = import_module("core.domain.promoted." + name + ".domain")
    sid = generated.get("textbook_example_id")
    pin = domain.PINS["sources"].get(str(sid))
    if not isinstance(sid, int) or not pin:
        return False
    if (generated.get("component_id") != f"src_{sid}"
            or generated.get("skill_id") != pin["skill"]
            or generated.get("problem_type_id") != pin["operation"]
            or generated.get("source_anchor_id") != pin["anchor_id"]
            or contract.get("source_checker") != prefix + "_source_contract"):
        return False
    generated["source_kind"] = "gencode_promoted"
    # The published generator uses the same reviewed group as its binding.
    group = {
        "elective_a1_u01": "elective_a1_u01_limit",
        "elective_a1_u02": "elective_a1_u02_function",
        "elective_a1_u03": "elective_a1_u03_derivative",
    }.get(prefix, name)
    if not generated.get("keyboard_groups"):
        generated["keyboard_groups"] = [group]
    return True



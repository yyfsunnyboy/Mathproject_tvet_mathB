"""Grade server-owned promoted elective payloads only through their approved source pin."""
from importlib import import_module


def verified_domain(question, *, package_name, source_checker, source_key, released):
    # Callers already checked the unit's current DB/source binding and release hashes.
    # Do not infer a domain from student-supplied data or accept a candidate rubric
    # in the promoted-domain branch.
    if not released or not source_key or question.get("source_kind") != "gencode_promoted":
        return None
    sid = question.get("textbook_example_id")
    if type(sid) is not int:
        return None
    domain = import_module(f"core.domain.promoted.{package_name}.domain")
    contract = question.get("answer_contract") or {}
    pin = domain.PINS["sources"].get(str(sid))
    if not pin or not (
        domain.SOURCE_CHECKER == source_checker
        and contract.get("checker") == domain.CHECKER
        and contract.get("checker_key") == domain.CHECKER
        and contract.get("source_checker") == source_checker
        and pin["builder_key"] == source_key
        and question.get("component_id") == f"src_{sid}"
        and question.get("skill_id") == pin["skill"]
        and question.get("problem_type_id") == pin["operation"]
        and question.get("source_anchor_id") == pin["anchor_id"]
    ):
        return None
    return domain

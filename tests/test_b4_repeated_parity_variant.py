"""B4 1-3 digit parity: vary inputs without merging the mastery type."""
import itertools

from _practice_served_question import stored_question
from test_b4_staged_practice import _grade, _session, staged_app


SKILL = "vh_數學B4_RepeatedPermutation"
TYPE = "repeated_digit_parity_written"


def test_reported_textbook_style_variants_match_independent_enumeration():
    from core.vocational_math_b4.services.question_router import generate_for_skill

    result_vectors = set()
    for seed in range(120):
        q = generate_for_skill(skill_id=SKILL, problem_type_id=TYPE, seed=seed)
        digits = q["parameters"]["digits"]
        assert 0 in digits and tuple(digits) != tuple(range(6))
        all_numbers = [a for a in itertools.product(digits, repeat=4) if a[0] != 0]
        counts = {
            "total": len(all_numbers),
            "odd": sum(a[-1] % 2 for a in all_numbers),
            "even": sum(a[-1] % 2 == 0 for a in all_numbers),
        }
        assert q["correct_answer"] == counts
        assert not q["choices"] and q["answer_type"] == "multi_part"
        result_vectors.add(tuple(counts.values()))
    assert len(result_vectors) > 8


def test_student_staged_route_changes_digits_and_checks_all_three_parts(staged_app):
    app, uid = staged_app
    client = _session(app, uid)
    path = "/get_next_question"
    params = {"skill": SKILL, "mode": "type_rotation", "level": 1}
    first = client.get(path, query_string={**params, "gen_seed": 7}).get_json()
    assert first["mastery_problem_type_id"] == "repeated_permutation_digits"
    item = client.get(path, query_string={**params, "gen_seed": 19}).get_json()
    assert item["mastery_problem_type_id"] == TYPE and item["practice_stage"] == "basic"
    assert item.get("fixed_textbook_practice") is None
    assert set(part["key"] for part in item["answer_contract"]["parts"]) == {"total", "odd", "even"}
    answers = stored_question(item)["correct_answer"]
    wrong = dict(answers)
    wrong["even"] = str(int(wrong["even"]) + 1)
    failed = _grade(client, SKILL, item, wrong)
    assert not failed["correct"] and failed["mastered_types"] == 0
    alternate = client.get(path, query_string={**params, "resume": 1, "gen_seed": 29}).get_json()
    assert alternate["mastery_problem_type_id"] == TYPE
    assert alternate["question_text"] != item["question_text"]
    ok = _grade(client, SKILL, alternate, stored_question(alternate)["correct_answer"])
    assert ok["correct"] and ok["mastered_types"] == 1
    assert ok["total_types"] == 2  # scratch only: no reviewed catalog is activated

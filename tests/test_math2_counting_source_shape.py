from itertools import product
import re

from skills import gh_CountingPrinciples, gh_SampleSpace


def test_coin_questions_require_ordered_outcomes_and_total_number_of_heads():
    for route in ("src_12849", "src_12851"):
        for seed in range(20):
            q = gh_SampleSpace.generate(seed=seed, component_id=route)
            n = int(re.search(r"(\d+) \u6b21", q["question"])[1])
            assert "\u6b63\u9762\u51fa\u73fe\u7684\u6b21\u6578" in q["question"]
            outcomes = list(product("01", repeat=n))
            exact = q["correct_answer"]
            assert set(exact["part_1"]) == {int("".join(o), 2) for o in outcomes}
            assert int(exact["part_2"]) == len(outcomes)
            assert set(exact["part_3"]) == {o.count("1") for o in outcomes}
            assert int(exact["part_4"]) == len(set(exact["part_3"]))


def test_l_shape_asks_for_all_tilings_and_keeps_original_figure():
    # On the source L, the six cells form a path; a matching determines
    # where dominoes go and every unmatched cell gets a monomer.
    matchings = [{j for j in range(5) if mask & (1 << j)} for mask in range(32)]
    expected = sum(not any(j+1 in js for j in js) for js in matchings)
    for seed in range(20):
        q = gh_CountingPrinciples.generate(seed=seed, component_id="src_12773")
        assert "\u53ef\u4ee5\u53ea\u4f7f\u7528\u4e00\u7a2e\u78c1\u78da" in q["question"]
        assert q["reuse_textbook_image"] is True
        assert int(q["correct_answer"]) == expected

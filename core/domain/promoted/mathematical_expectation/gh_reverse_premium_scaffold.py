"""Guided inverse-premium practice derived from U7 lesson example 5."""
from fractions import Fraction
import random

from core.gencode.registered_operation_dispatch import dispatch_registered_operation

COMPONENT = "src_12895_reverse_premium"
OPERATION = "insurance_expectation"
SKILL = "gh_MathematicalExpectation"


def generate_reverse_premium(seed=None):
    rng = random.Random(seed)
    denominator = 10000
    numerator = rng.choice((2, 3, 4, 5, 8))
    payout, profit = rng.choice((800000, 1200000, 1500000)), rng.randrange(300, 1500, 100)
    survival = f"{(denominator-numerator)/denominator:.4f}"
    _, issued = dispatch_registered_operation(
        "discrete.mathematical_expectation", OPERATION, seed=seed,
        constraints={"stated_prob":survival, "prob_kind":"survive", "payout":payout, "ask":"premium",
                     "profit":profit, "age":50, "skill_id":SKILL},
    )
    expected_payout = Fraction(numerator * payout, denominator)
    expected = {"part_1":str(expected_payout),"part_2":str(issued["correct_answer"])}
    parts = [{"key":key,"label":label,"answer_type":"rational","checker":"rational_checker",
              "checker_key":"rational_checker","expected_answer":expected[key]}
             for key,label in zip(expected,("平均理賠金額（元）","保費（元）"),strict=True)]
    stem = (f"某公司的一年期保單在投保人一年內身故時給付 {payout} 元，否則不給付。"
            f"投保人一年後仍存活的機率是 {survival}。公司希望每份保單平均獲利 {profit} 元。"
            "\n先求每份保單的平均理賠金額，再用「平均利潤＝保費－平均理賠」求保費。")
    return {"skill_id":SKILL,"component_id":COMPONENT,"textbook_example_id":12895,"seed":seed,
            "problem_type_id":OPERATION,"domain_operation":OPERATION,
            "question_text":stem,"answer":expected,"correct_answer":expected,
            "answer_type":"multi_part","presentation_mode":"multiple_inputs","checker":"multi_part_answer_checker",
            "answer_contract":{"answer_type":"multi_part","checker":"multi_part_answer_checker",
                               "checker_key":"multi_part_answer_checker","parts":parts},
            "explanation":(f"身故機率為 1−{survival}，所以每份保單平均理賠 {expected_payout} 元。"
                           f"保費需等於平均理賠加上期望利潤：{expected_payout}+{profit}={expected['part_2']} 元。")}

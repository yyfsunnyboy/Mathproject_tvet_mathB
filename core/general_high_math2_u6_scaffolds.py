"""Separate U6 observable and prior-reasoning tasks, outside the released Domain."""
from fractions import Fraction
from math import comb, factorial
import random

from core.gencode.registered_operation_dispatch import dispatch_registered_operation
from core.domain.promoted.classical_probability.classical_probability_domain import password_guess, solve_urn_count

SPECS={
    "src_12849_count_heads": ("gh_SampleSpace",12849,"coin_outcome_space"),
    "src_12851_count_heads": ("gh_SampleSpace",12851,"coin_outcome_space"),
    "src_12849_toss_position": ("gh_SampleSpace",12849,"coin_outcome_space"),
    "src_12864_inverse_urn": ("gh_DefinitionOfClassicalProbability",12864,"solve_urn_count"),
    "src_12860_ordered_guesses": ("gh_DefinitionOfClassicalProbability",12860,"password_guess"),
}


def generate(skill,component,seed=None):
    owner,src,op=SPECS[component]
    if owner!=skill:
        raise ValueError("u6_scaffold_skill_mismatch")
    rng=random.Random(seed)
    if op=="coin_outcome_space":
        n=rng.choice((2,3,4))
        observable={"kind":"head_count"} if component.endswith("_count_heads") else {
            "kind":"toss","index":rng.randrange(n)}
        _,payload=dispatch_registered_operation("discrete.classical_probability",op,seed=seed,
            constraints={"n":n,"observable":observable,"skill_id":skill})
        lines=payload["question_text"].splitlines()
        lines.insert(1,"把 0、1 串當成二進位再換成十進位整數，例如 10 代表十進位的 2。"
                       "這題依轉換後的整數填集合；與要求固定長度的二進位作答題不同。")
        payload.update(question_text="\n".join(lines))
    else:
        if op=="password_guess":
            n=rng.choice((3,4,5))
            tries=rng.randrange(2,5)
            canonical=password_guess(symbols=n,wrong_limit=tries)
            total=factorial(n)
            p=Fraction(total-tries,total)
            stem=f"遊戲將 {n} 張不同顏色的卡片各用一次排成隱藏順序。玩家連猜 {tries} 次，每次猜不同的順序，且沒有其他線索。先求共有多少種順序，再求全部猜錯的機率。"
            labels=("全部順序的種數","全部猜錯的機率")
            values=(total,canonical["parts"][1]["value"])
            explanation=f"全部順序有 {n}!= {total} 種；{tries} 種互不重複的猜法會猜中其中 {tries} 種，全部猜錯的機率為 1−{tries}/{total}＝{p}。"
        else:
            white,total=rng.choice(((3,9),(4,10),(4,11),(5,12),(5,14)))
            p=Fraction(comb(white,2),comb(total,2))
            canonical=solve_urn_count(white=white,target=str(p))
            stem=f"盒內白籤有 {white} 張、藍籤有 n 張；同時等機率抽出兩張籤，兩張皆白的機率為 {p}。先求全部抽法的種數，再求藍籤有幾張。"
            labels=("全部抽法的種數","藍籤張數")
            values=(comb(total,2),canonical["parts"][0]["value"])
            explanation=f"兩白有 C({white},2)={comb(white,2)} 種；用它除以兩白機率可得全部抽法 {comb(total,2)} 種。由 C(n+{white},2)={comb(total,2)} 解得 n={total-white}。"
        expected={f"part_{i}":str(v) for i,v in enumerate(values,1)}
        parts=[{"key":key,"label":label,"answer_type":"rational","checker":"rational_checker",
                "checker_key":"rational_checker","expected_answer":expected[key]}
               for key,label in zip(expected,labels,strict=True)]
        payload={"question_text":stem,"answer":expected,"correct_answer":expected,
                 "answer_type":"multi_part","presentation_mode":"multiple_inputs","checker":"multi_part_answer_checker",
                 "answer_contract":{"answer_type":"multi_part","checker":"multi_part_answer_checker",
                                    "checker_key":"multi_part_answer_checker","parts":parts},
                 "explanation":explanation}
    payload.update(skill_id=skill,component_id=component,textbook_example_id=src,
                   problem_type_id=op,domain_operation=op,seed=seed)
    return payload

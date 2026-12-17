from importlib import import_module
import re

from core.gencode.answer_grading import grade_answer_for_current_question

MODULE = import_module(
    "agent_skills_v3.gh_TrigonometricRatiosOfGeneralizedAngles.components.src_2101273.generate"
)
SIGNS = {
    1: ("+", "+", "+"), 2: ("+", "-", "-"),
    3: ("-", "-", "+"), 4: ("-", "+", "-"),
}
COLUMN = {"sin":0, "cos":1, "tan":2}


def _independently_grade_printed_case(trig, symbol, second, second_symbol):
    matches = [
        str(q) for q, signs in SIGNS.items()
        if signs[COLUMN[trig]] == {">":"+", "<":"-"}[symbol]
        and signs[COLUMN[second]] == {">":"+", "<":"-"}[second_symbol]
    ]
    assert len(matches) == 1
    return matches[0]


def test_quadrant_subparts_vary_and_grade_from_visible_signs():
    variants = set()
    targets = set()
    for seed in [None,*range(128)]:
        q=MODULE.generate(seed=seed)
        assert q["seed"] == seed
        stem=q["question_text"]
        cases=re.findall(r"(sin|cos|tan) θ ([<>]) 0\s+且\s+(sin|cos|tan) θ ([<>]) 0",stem)
        assert len(cases)==2 and cases[0]!=cases[1],stem
        answers={f"part_{i}":_independently_grade_printed_case(*case) for i,case in enumerate(cases,1)}
        assert answers["part_1"] != answers["part_2"]
        assert grade_answer_for_current_question(answers,q,MODULE.SKILL_ID)["correct"]
        wrong={**answers,"part_2":answers["part_1"]}
        result=grade_answer_for_current_question(wrong,q,MODULE.SKILL_ID)
        assert not result["correct"]
        assert result["failed_parts"] == ["part_2"]
        if seed == 0:
            assert cases == [("sin","<","cos",">"),("tan",">","cos","<")]
            assert answers == {"part_1":"4","part_2":"3"}
        else:
            variants.add(tuple(cases))
            targets.update(answers.values())
    assert len(variants) >= 50 and targets=={"1","2","3","4"}

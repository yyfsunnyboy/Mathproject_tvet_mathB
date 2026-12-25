from core.practice_student_payload import student_question_payload


PREFIX = "vh_數學B3_"


def groups(skill, answer, **fields):
    public = student_question_payload(
        {"skill_id": PREFIX + skill, "question_text": fields.pop("question_text", "")},
        keyboard_source={"answer": answer, **fields},
    )
    assert "answer" not in public and "correct_answer" not in public
    return public["keyboard_groups"]


def test_same_unit_can_change_palette_per_question():
    assert groups("SubSection_1_1_4", "41") == []
    assert "parameters" in groups("SubSection_1_1_4", "5*n-7")


def test_inequality_direction_and_coefficients_do_not_select_individual_keys():
    a = groups("SubSection_2_1_2", {"(1)": "x<=2026", "(2)": "x>-110"})
    b = groups("SubSection_2_1_2", {"(1)": "x>=99", "(2)": "x<3"})
    assert a == b
    assert {"relation", "coordinates"} <= set(a)
    assert all(g.isidentifier() for g in a)


def test_domain_family_keeps_both_angle_units_and_planning_operands_available():
    assert "angle" in groups("SubSection_4_2_1", "pi/6")
    assert "angle" in groups("SubSection_4_2_1", "30°")
    assert {"log", "coordinates", "interval"} <= set(
        groups("SubSection_4_4_1", {"(1)": "x=0", "(2)": "(-oo,oo)"})
    )
    assert {"relation", "coordinates"} <= set(groups("SubSection_3_3_3", "12"))


def test_choice_and_untrusted_keyboard_groups_never_supply_a_palette():
    payload = {"skill_id": PREFIX+"SubSection_4_2_1", "keyboard_groups": ["123-secret"]}
    result = student_question_payload(payload, keyboard_source={
        "presentation_mode": "single_choice", "correct_answer": "A", "answer": "B",
    })
    assert result["keyboard_groups"] == []
    assert "answer" not in result


def test_keyboard_keeps_related_keys_together_and_preserves_explicit_space():
    import json
    from pathlib import Path
    import shutil
    import subprocess

    import pytest
    node = shutil.which("node")
    if not node:
        pytest.skip("Node is required to test the production MathLive bridge")
    bridge = Path(__file__).resolve().parents[1] / "static/js/mathlive_input.js"
    code = r"""
    const k = require(process.argv[1]);
    const groups = ['relation', 'coordinates', 'angle', 'trig', 'units', 'interval'];
    const labels = a => a.map(item => item.label);
    const parts = k.splitQuestionShortcuts('vh_test', groups).map(labels);
    console.log(JSON.stringify({
        parts, all: labels(k.getQuestionShortcuts('vh_test', groups)),
        trigRanking: k.splitQuestionShortcuts('gh_SineAndCosineFunctionGraphs', ['relation', 'coefficients'])[0]
            .map(key => [key.label, key.plain, k.mathliveLatexToPlain(key.latex)]),
        fractions: ['\\frac27','\\frac2{17}','\\frac{12}7','\\frac{12}{17}'].map(k.mathliveLatexToPlain),
        binomial: k.splitQuestionShortcuts('vh_test', ['binomial']).map(labels),
        percent: k.getQuestionShortcuts('vh_test', ['percent']).map(k1 => [k1.label, k.mathliveLatexToPlain('75'+k1.latex)]),
        spaces: [k.mathliveLatexToPlain('2,\\enspace 7'),
                 k.mathliveLatexToPlain(k.plainToMathliveLatex('2, 7')),
                 k.mathliveLatexToPlain('2 , 7'),
                 k.mathliveLatexToPlain(k.plainToMathliveLatex('2, '))]
    }));
    """
    output = json.loads(subprocess.check_output([node, "-e", code, str(bridge)], encoding="utf8"))
    primary, extra = map(set, output["parts"])
    assert len(primary) <= 8 and extra
    assert primary.isdisjoint(extra) and primary | extra == set(output["all"])
    assert {"<", ">", "≤", "≥"} <= primary
    assert output["trigRanking"] == [
        ["<", "<", "<"], [">", ">", ">"], ["≤", "<=", "<="], ["≥", ">=", ">="],
        ["a", "a", "a"], ["b", "b", "b"], ["c", "c", "c"], ["d", "d", "d"],
    ]
    assert output["spaces"] == ["2, 7", "2, 7", "2,7", "2, "]
    assert output["binomial"] == [["x", "y", "x²", "y²", "x³", "x⁴", "x⁵", "(　)²"], []]
    assert output["percent"] == [["%", "75%"]]
    assert output["fractions"] == ["2/7", "2/17", "12/7", "12/17"]


def test_same_input_accepts_a_comma_separated_solution_pair():
    from core.checkers.solution_set_checker import EXACT_RATIONAL_MEMBERS, check_solution_set_answer

    contract = {"solution_members": EXACT_RATIONAL_MEMBERS, "expected_variable": "x"}
    expected = "x=1 或 x=7"
    assert check_solution_set_answer("7, 1", expected, answer_contract=contract)
    assert not check_solution_set_answer("7", expected, answer_contract=contract)
    assert not check_solution_set_answer("7 1", expected, answer_contract=contract)


def test_b4_keeps_numeric_and_drawing_prompts_free_of_irrelevant_shortcuts():
    def b4(skill, **trusted):
        return student_question_payload(
            {"skill_id": "vh_數學B4_" + skill}, keyboard_source=trusted
        )

    expected = b4("BinomialTheorem",
                  problem_type_id="binomial_full_expansion_written", answer="x^4-4x^3+6x^2-4x+1")
    assert expected["keyboard_groups"] == ["binomial"]
    assert b4("BinomialTheorem", problem_type_id="binomial_specific_term_coefficient",
              question_text="求 (x+2)^4 中 x^3 的係數", answer="8")["keyboard_groups"] == []
    assert b4("ConditionalProbability", question_text="求機率", answer="1/3")["keyboard_groups"] == []
    assert b4("StatisticalChartReading", answer="75%")["keyboard_groups"] == ["percent"]
    assert b4("StatisticalChartReading", answer="38", question_text="圖中 A 組 80% 的人數")["keyboard_groups"] == []
    for mode in ("single_choice", "drawing", "handwriting"):
        assert b4("BinomialTheorem", answer="x^2-2x+1",
                  answer_contract={"answer_type": mode, "required_form": "expanded"})["keyboard_groups"] == []
    assert "answer" not in expected


def test_math3a_angle_palette_is_scoped_and_serializes_pi_on_primary_row():
    import json
    from pathlib import Path
    import shutil
    import subprocess
    import pytest

    from core.domain.promoted.math3a_u01_radians.domain import build_source, planned_type

    def actual(source_id):
        return build_source(
            seed=0, domain_operation=planned_type(source_id), constraints={"source_id": source_id}
        )["payload"]

    for source_id in (2101343, 2101358, 2101347, 2101362, 2101360, 2101365):
        q = actual(source_id)
        public = student_question_payload(q)
        assert public["keyboard_groups"] == ["angle"]
        assert "answer" not in public and "reference_solution" not in public
        assert "keyboard_groups" not in student_question_payload({**q, "problem_type_id": "other_volume"})
        assert "keyboard_groups" not in student_question_payload({**q, "skill_id": "gh_AnotherSkill"})

    for source_id in (2101346, 2101348, 2101354):
        assert student_question_payload(actual(source_id))["keyboard_groups"] == []
    q = actual(2101343)
    assert student_question_payload({**q, "answer_type": "drawing", "answer_contract": {}})["keyboard_groups"] == []
    groups = student_question_payload(q)["keyboard_groups"]
    node = shutil.which("node")
    if not node:
        pytest.skip("Node is required to test the production MathLive bridge")
    bridge = Path(__file__).resolve().parents[1] / "static/js/mathlive_input.js"
    code = r"""
    const k = require(process.argv[1]);
    const primary = k.splitQuestionShortcuts('gh_DefinitionOfRadianMeasure', JSON.parse(process.argv[2]))[0];
    console.log(JSON.stringify(primary.map(key => [key.label, key.plain, k.mathliveLatexToPlain(key.latex)])));
    """
    result = json.loads(subprocess.check_output([node, "-e", code, str(bridge), json.dumps(groups)], encoding="utf8"))
    assert ["π", "pi", "pi"] in result


def test_math3a_u02_ranking_has_relation_and_letter_keys_without_leaking_order(monkeypatch):
    from core import math3a_u02_candidate_runtime as runtime
    from core.checkers.ordered_inequality_checker import check_ordered_inequality_answer

    monkeypatch.setattr(runtime, "catalog", lambda: {"reviewed_math3a_u02_release": True})
    question = {
        "skill_id": "gh_SineAndCosineFunctionGraphs",
        "problem_type_id": "m3a_u02_cosine_order",
        "answer_contract": {"checker": "ordered_inequality_checker"},
        "correct_answer": "b>a>d>c",
    }
    for answer in ("b>a>d>c", "c<d<a<b"):
        assert check_ordered_inequality_answer(answer, question["correct_answer"])
        public = student_question_payload({**question, "correct_answer": answer})
        assert public["keyboard_groups"] == ["relation", "coefficients"]
        assert "correct_answer" not in public
    assert not check_ordered_inequality_answer("a>b>d>c", question["correct_answer"])
    assert student_question_payload({**question, "answer_type": "single_choice"})["keyboard_groups"] == []
    assert student_question_payload({**question, "answer_contract": {"checker": "pi_interval_checker"}})[
        "keyboard_groups"] == ["angle", "relation", "interval"]
    assert student_question_payload({**question, "answer_contract": {"checker": "pi_set_checker"}})[
        "keyboard_groups"] == ["angle", "set_braces"]


def test_mathlive_single_token_roots_and_division():
    import json, subprocess
    from pathlib import Path
    js = Path(__file__).resolve().parents[1] / 'static/js/mathlive_input.js'
    samples = [r'3\sqrt3i', r'3\sqrt{3}i', r'\sqrt12', r'\sqrt{12}', r'\sqrt[3]8', r'4\div5', r'\sqrtfoo']
    script = 'const m=require('+json.dumps(js.as_posix())+');console.log(JSON.stringify('+json.dumps(samples)+'.map(m.mathliveLatexToPlain)))'
    result = json.loads(subprocess.check_output(['node','-e',script], text=True))
    assert result == ['3sqrt(3)i','3sqrt(3)i','sqrt(1)2','sqrt(12)','(8)^(1/3)','4/5',r'\sqrtfoo']



def test_junior_context_and_solution_pair_shortcut_groups_are_value_independent():
    import json
    import shutil
    import subprocess
    from pathlib import Path
    import pytest
    node=shutil.which("node")
    if not node: pytest.skip("Node is required for MathLive bridge")
    bridge=Path(__file__).resolve().parents[1]/"static/js/mathlive_input.js"
    code=r"""
    const k=require(process.argv[1]);
    const labels=g=>k.splitQuestionShortcuts('jh_數學1下_ApplicationProblems',[g])[0].map(x=>[x.label,x.plain]);
    console.log(JSON.stringify({age:labels('junior_context_age'),date:labels('junior_context_date'),pair:labels('junior_solution_pairs'),plain:k.mathliveLatexToPlain('1\\text{月}12\\text{日}'),mixed:k.mathliveLatexToPlain('-1\\enspace\\frac{1}{2}')}));
    """
    out=json.loads(subprocess.check_output([node,"-e",code,str(bridge)],encoding="utf8"))
    assert out["age"]==[["無解","無解"]]
    assert out["date"]==[["月","月"],["日","日"],["無解","無解"]]
    assert out["pair"]==[["數對 ( , )","(,)"]]
    assert out["plain"]=="1月12日" and out["mixed"]=="-1 1/2"

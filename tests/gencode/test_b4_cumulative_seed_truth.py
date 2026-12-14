import importlib

import pytest


@pytest.mark.parametrize(("component", "direction", "second"), [
    ("src_3830", "below", 70), ("src_3832", "above", 80), ("src_3833", "below", 80),
])
def test_b4_cumulative_graph_answers_follow_visible_points(component, direction, second):
    gen = importlib.import_module("skills.vh_數學B4_CumulativeFrequencyTablesAndGraphs").generate
    graphs = set()
    for seed in range(1, 13):
        candidate = gen(level=1, seed=seed, component_id=component,
                        problem_type_id="cumulative_frequency_graph_reading")
        facts = candidate["validation_facts"]
        points = {point["x"]: point["y"] for point in facts["graph_points"]}
        visible = candidate["visual_spec"]
        assert {point["x"]: point["y"] for point in visible["data_points"]} == points
        graphs.add(tuple(points.items()))
        total = max(points.values())
        expected = ([points[60], total - points[second]] if direction == "below"
                    else [total - points[60], points[second]])
        assert candidate["correct_answer"] == expected
        assert [q["expected_answer"] for q in candidate["subquestions"]] == expected
    assert len(graphs) >= 10


@pytest.mark.parametrize("src,p", [(3845,"compute_quartiles_and_iqr"),(3846,"compare_dispersion"),(3847,"compare_dispersion")])
def test_b4_quartile_seeded_figure_matches_prompt(src,p):
    import re
    from statistics import median
    gen=importlib.import_module("skills.vh_數學B4_DispersionMeasures").generate
    prompts=set()
    for seed in range(1,25):
        q=gen(level=1,seed=seed,component_id=f"src_{src}",problem_type_id=p)
        prompts.add(q["question_text"])
        grids=re.findall(r"\d+(?:, \d+){4,}",q["question_text"])
        assert len(grids)==2
        expected=[]
        for grid in grids:
            values=sorted(map(int,grid.split(", ")))
            n=len(values)
            expected.extend([values[-1]-values[0],median(values[(n+1)//2:])-median(values[:n//2])])
        assert q["correct_answer"] == expected
    assert len(prompts)>=20


@pytest.mark.parametrize("src", [3856,3857,3858,3897,3898])
def test_b4_empirical_rule_varies_visible_values_and_preserves_math(src):
    import re
    from fractions import Fraction
    gen=importlib.import_module("skills.vh_數學B4_NormalDistributionAndEmpiricalRule").generate
    prompts=set()
    for seed in range(1,25):
        q=gen(level=1,seed=seed,component_id=f"src_{src}",problem_type_id="empirical_rule_population_count")
        stem=q["question_text"]
        prompts.add(stem)
        n,mu,sd,*bounds=map(int,re.findall(r"\d+",stem.split("求：")[0] if src < 3890 else stem))
        if src < 3890:
            weights={3856: [Fraction(68,100),Fraction(16,100),Fraction(15,10000)],
                     3857: [Fraction(1,2),Fraction(16,100),Fraction(68,100)],
                     3858: [Fraction(95,100),Fraction(16,100)]}[src]
            assert q["correct_answer"] == [int(n*w) for w in weights]
            if src==3856:
                assert f"{mu-sd}~{mu+sd}" in stem and f"低於 {mu-3*sd}" in stem
        else:
            assert bounds == ([mu-sd,mu+sd] if src==3897 else [mu+sd])
            selected=next(c["text"] for c in q["choices"] if c["key"]==q["correct_answer"])
            if src==3897:
                assert int(selected) == n*Fraction(68,100)
            else:
                lo,hi=map(int,re.findall(r"\d+",selected))
                assert lo <= n*Fraction(84,100) <= hi
    assert len(prompts)>=20


@pytest.mark.parametrize("src",[3895,3896])
def test_b4_affine_sd_choice_follows_visible_scale(src):
    import re
    from fractions import Fraction
    function=importlib.import_module("skills.vh_數學B4_LinearTransformationOfData").generate
    prompts=set(); answers=set()
    for seed in range(1,25):
        q=function(level=1,seed=seed,component_id=f"src_{src}",problem_type_id="compute_population_standard_deviation")
        stem=q["question_text"]
        prompts.add(stem)
        factor=Fraction(re.search(r"乘以 ([0-9.]+)" if src==3895 else r"y_i=(-?\d+)x_i",stem)[1])
        given=Fraction(re.search(r"標準差為 (\d+)",stem)[1])
        expected=given / abs(factor) if src==3895 else given * abs(factor)
        marked=next(o["text"] for o in q["choices"] if o["key"]==q["correct_answer"])
        assert Fraction(marked)==expected
        assert len({o["text"] for o in q["choices"]}) == 4
        answers.add(expected)
    assert len(prompts)>=20 and len(answers)>=4


def test_b4_normal_curves_vary_and_the_wider_curve_matches_the_choice():
    import hashlib
    from core.domain.statistics.descriptive_statistics_domain import build_descriptive_statistics_matrix
    gen=importlib.import_module("skills.vh_數學B4_NormalDistributionAndEmpiricalRule").generate
    images=set(); answers=set()
    for seed in range(1,13):
        q=gen(level=1,seed=seed,component_id="src_3859",problem_type_id="compare_distribution_spread")
        dom=build_descriptive_statistics_matrix(seed=seed,domain_operation="compare_distribution_spread",
            constraints={"vary_distribution_spread":True})
        a,b=dom["validation_facts"]["curve_standard_deviations"]
        expected="C" if a>b else "D"
        assert q["correct_answer"] == expected
        assert ("甲班" if a>b else "乙班") in q["explanation"]
        image=q["image_base64"]
        images.add(hashlib.sha256(image.encode()).hexdigest()); answers.add(expected)
    assert len(images)>=10 and answers=={"C","D"}

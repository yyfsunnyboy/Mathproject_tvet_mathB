import json,re
from pathlib import Path
from core.recovered_chapter_assessment_variants import generate
from core.gencode.answer_grading import grade_answer_for_current_question

def test_recovered_generators_keep_four_distinct_options_and_recompute():
    kinds=re.findall(r'"([a-z0-9_]+_choice)"',Path("core/recovered_chapter_assessment_variants.py").read_text(encoding="utf8"))
    kinds=sorted(set(kinds)-{'single_choice'})
    assert len(kinds)==20
    for kind in kinds:
        stems=set()
        labels=set()
        for seed in range(50):
            data=generate("vh_數學B2_Example",kind,seed)
            assert data["problem_type_id"]==kind
            labels.add(data["correct_answer"])
            stems.add(data["question_text"]+data.get("image_base64","")+str(sorted(c["text"] for c in data["choices"])))
            assert len({i["text"] for i in data["choices"]})==4
            result=grade_answer_for_current_question(data["correct_answer"],data,data["skill_id"])
            assert result["status"]=="correct",(kind,seed,result)
            result=grade_answer_for_current_question(next(i["key"] for i in data["choices"] if i["key"]!=data["correct_answer"]),
                                                     data,data["skill_id"])
            assert result["status"]=="incorrect",(kind,seed,result)
        assert len(stems)>=4
        assert len(labels)==4



def test_new_b4_and_legacy_fixed_sources_vary_and_grade():
    from core.b4_chapter_assessment_variants import KINDS,generate as b4
    from core.legacy_chapter_source_variants import FIXED,generate as legacy
    factories={f"B4/{ch}/{pos}": lambda seed,ch=ch,pos=pos: b4("vh_數學B4_Test",ch,pos,seed)
               for ch,entries in KINDS.items() for pos in entries}
    factories.update({f"legacy/{source}":lambda seed,source=source: legacy("vh_數學B3_Test","test_assessment",source,seed)
                      for source in FIXED})
    for name,factory in factories.items():
        stems=set()
        order=set()
        for seed in range(24):
            data=factory(seed)
            assert data and data.get("question_text"),name
            stems.add(data["question_text"]+data.get("image_base64","")+str(sorted(c["text"] for c in data["choices"])))
            order.add(data["correct_answer"])
            choices=data["choices"]
            assert len({i["text"] for i in choices})==4,name
            result=grade_answer_for_current_question(data["correct_answer"], data, data["skill_id"])
            assert result["status"]=="correct",(name,seed,result)
            if data["answer_type"]=="multi_choice":
                wrong=data["correct_answer"]+" , "+data["correct_answer"].split(",")[0]
            else:
                wrong=next(i["label"] for i in choices if i["label"]!=data["correct_answer"])
            assert grade_answer_for_current_question(wrong,data,data["skill_id"])["status"]!="correct",name
        assert len(stems)>1,name
        assert len(order)>2,name


def test_generated_equations_have_unique_stated_solutions():
    from core.legacy_chapter_source_variants import algebra
    from random import Random
    for seed in range(150):
        stem,expected,_,_=algebra(12022,Random(seed))
        a,c,b,d,e,f,z=map(int,re.search(r"(\d+)\(x\+(\d+)\)\+(\d+)=(\d+)x\+(\d+)\(-2x\+(\d+)\)\+\((-?\d+)\)",stem).groups())
        slope=a-d+2*e
        assert slope!=0
        assert slope*expected==e*f+z-a*c-b
        stem,expected,_,_=algebra(12122,Random(seed))
        a,b,d,e,f=map(int,re.search(r"kx\+(\d+)y=(\d+).*?\((-?\d+)x\+(\d+)ky=(-?\d+)",stem).groups())
        assert f*expected==b*d
        assert f*a==b*e*expected



def test_vector_exam_assessment_compares_exact_projections():
    from core.domain.vector_plane_domain import build_vector_plane_matrix

    seen = set()
    for seed in range(60):
        q = build_vector_plane_matrix(operation="classify_dot_sign_from_diagram_mcq", seed=seed)
        assert r"\(\angle AOD>90^\circ\)" in q["question_text"]
        assert r"\(\overrightarrow{OD}\)" in q["question_text"]
        coords = {p["label"]: (int(p["x"]), int(p["y"])) for p in q["visual_spec"]["points"]}
        dx, dy = coords["D"]
        a, b, c, d = [dx*coords[pt][0] + dy*coords[pt][1] for pt in "ABCD"]
        assert 0 < b == c and a < 0 and b != d
        expected = "d>b=c>a" if d > b else "b=c>d>a"
        assert q["semantic_answer"] == expected
        seen.add(expected)
    assert len(seen) == 2


def test_shared_b4_exam_variants_recompute_from_their_givens():
    from fractions import Fraction
    from itertools import combinations, product
    from core.b4_curriculum_variants import generate

    skills = {
        "mult_principle_singles_doubles_choice": "MultiplicationPrinciple",
        "repeated_forbidden_pattern_choice": "RepeatedPermutation",
        "expectation_discount_distribution_choice": "ApplicationsOfExpectation",
        "sampling_systematic_cyclic_probability_choice": "SamplingMethods",
        "statistical_bar_pie_difference_choice": "StatisticalChartReading",
    }
    for kind, suffix in skills.items():
        for seed in range(24):
            q = generate("vh_數學B4_" + suffix, kind, seed)
            params = q["parameters"]
            if kind == "mult_principle_singles_doubles_choice":
                n, = params
                expected = sum(one not in pair for one in range(n) for pair in combinations(range(n),2))
            elif kind == "repeated_forbidden_pattern_choice":
                n, pattern = params
                expected = sum(pattern not in "".join(options) for options in product("ABCD", repeat=n))
            elif kind == "expectation_discount_distribution_choice":
                folds, counts = params
                tickets = [fold for fold, count in zip(folds,counts) for _ in range(count)]
                expected = Fraction(sum(tickets),len(tickets))
            elif kind == "sampling_systematic_cyclic_probability_choice":
                n, k, step, target = params
                assert n % step != 0
                expected = Fraction(sum(
                    any((target - first - offset*step) % n == 0 for offset in range(k))
                    for first in range(1,step+1)
                ),step)
            else:
                totals, parts = params
                assert sum(parts) == 100
                expected = Fraction(totals[-1],100)*(sorted(parts)[-1] - sorted(parts)[-2])
                assert q["image_base64"].startswith("data:image/svg+xml,")
            assert len({o["value"] for o in q["choices"]}) == 4
            value = next(o["value"] for o in q["choices"] if o["label"] == q["correct_answer"])
            assert Fraction(value) == expected

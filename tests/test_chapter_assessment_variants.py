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

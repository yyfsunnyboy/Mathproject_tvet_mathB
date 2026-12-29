"""Check actual existing promoted runtime checker for mapped target fields.
Tests isolated; no real student session and no modification to production.
"""
from pathlib import Path
from collections import defaultdict
import json,sys
OUT=Path(__file__).resolve().parent
sys.path.insert(0,str(OUT.parents[1]))
from core.domain.promoted.junior_kangxuan_12_integer_add_subtract import domain as d
from core.checkers.multi_part_answer_checker import check_multi_part_answer
from core.checkers.choice_label_checker import check_choice_label
from core.gencode.checker_registry import CHECKER_CAPABILITIES
from diagnostic_items import build,TYPES
rows=[json.loads(x) for x in (OUT/"item_kc_map.jsonl").read_text(encoding="utf8").splitlines()]
by_op=defaultdict(list)
for r in rows:by_op[r["problem_type_id"]].append(r["answer_field"])
def grade(q,a):return check_multi_part_answer(a,q["answer"],answer_contract=q["answer_contract"],payload=q)
tests=defaultdict(int)
for op,fields in by_op.items():
    for seed in range(80):
        q=d.adapt(d.build(seed=seed,domain_operation=op),domain_operation=op)
        correct=q["answer"]
        assert grade(q,correct)["overall_correct"],(op,seed)
        tests["all_correct"]+=1
        for f in fields:
            expected=int(correct[f])
            for form in (f"{expected}.0",f"{expected*2}/2"):
                a=dict(correct,**{f:form});g=grade(q,a)
                assert g["overall_correct"],(op,seed,f,form)
                tests["equivalent_form"]+=1
            a=dict(correct,**{f:str(expected+1)});g=grade(q,a)
            assert not g["overall_correct"] and f in g["failed_parts"];tests["wrong_field"]+=1
            a=dict(correct);a.pop(f);g=grade(q,a)
            assert not g["overall_correct"] and f in g["failed_parts"];tests["missing_field"]+=1
            a[f]=str(expected);assert grade(q,a)["overall_correct"];tests["completed_after_missing"]+=1
# Standalone original diagnosis checks: use the actual production multipart field
# checker contract for numeric fields until confirmed top-level route integration.
for typ in TYPES:
    for seed in range(80):
        i=build(typ,seed);v=i["answer"]
        cap=CHECKER_CAPABILITIES[i["answer_contract"]["checker"]]
        assert i["answer_contract"]["answer_type"] in cap["answer_types"],(typ,i["answer_contract"])
        if "choices" in i:
            wrong=next(x["label"] for x in i["choices"] if x["label"]!=v)
            assert check_choice_label(v,v,i["choices"])
            assert not check_choice_label(wrong,v,i["choices"])
            assert not check_choice_label("",v,i["choices"])
            tests["diagnostic_choice_actual_checker"]+=3
        else:
            q={"answer":{"part_1":v},"answer_contract":{"answer_type":"multi_part","checker":"multi_part_answer_checker","parts":[{"key":"part_1","checker":"rational_checker","equivalence_type":"numeric_exact"}]}}
            for a in (v,v+".0",str(int(v)*2)+"/2"):
                assert grade(q,{"part_1":a})["overall_correct"]
                tests["diagnostic_numeric_actual_checker"]+=1
            assert not grade(q,{"part_1":str(int(v)+1)})["overall_correct"]
            assert not grade(q,{})["overall_correct"]
            tests["diagnostic_numeric_actual_checker"]+=2
report=dict(check_counts=dict(tests),total_assertions=sum(tests.values()),operations=len(by_op),mapped_fields=len(rows),scope="actual runtime multipart field & choice checkers; no production or UI; diagnostic top-level numeric endpoint not yet tested")
(OUT/"runtime_checker_qa.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
print(json.dumps(report,ensure_ascii=False))
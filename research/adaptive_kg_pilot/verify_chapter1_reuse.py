"""Verify reuse through the actual shared grading + student payload paths.
Prior Gencode verification is not replaced: this catches adaptive integration.
"""
from pathlib import Path
from collections import Counter
import json,sys
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
from core.gencode.registered_operation_dispatch import dispatch_registered_operation
from research.adaptive_kg_pilot.chapter1_grade import grade_existing
from core.practice_student_payload import student_question_payload
OUT=Path(__file__).resolve().parent
rows=[json.loads(x) for x in (OUT/"chapter1_item_map_candidates.jsonl").read_text(encoding="utf8").splitlines()]
counts=Counter();fail=[]
def wrong(q,a):
    c=q.get("answer_contract") or {}
    if isinstance(a,dict):
        k=next(iter(a));v=a[k]
        part=next((p for p in c.get("parts",[]) if p.get("key")==k),{})
        opts=part.get("choices") or []
        labels=[str(o.get("label",o.get("value",""))) if isinstance(o,dict) else str(o) for o in opts]
        bad=next((x for x in labels if x and x!=str(v)),None)
        if bad is None:bad="999999999999"
        return {**a,k:bad}
    opts=q.get("choices") or c.get("choices") or []
    labels=[str(o.get("label",o.get("value",""))) if isinstance(o,dict) else str(o) for o in opts]
    if c.get("answer_type")=="single_choice":
        return next((x for x in labels if x and x!=str(a)),"INVALID")
    if c.get("answer_type")=="multi_choice":
        if isinstance(a,list):return a[:-1] or [next((x for x in labels if x not in a),"INVALID")]
        return "INVALID"
    return "999999999999"
for row in rows:
    for seed in range(10):
        op=row["problem_type_id"]
        try:
            _,q=dispatch_registered_operation(row["domain_key"],op,seed=seed)
            q["skill_id"]=row["skill_id"];q["question_uid"]="test-"+op+"-"+str(seed)
            a=q.get("correct_answer",q.get("answer"))
            grade=lambda x:grade_existing(x,q,row["skill_id"])
            r=grade(a)
            if r is None or r.get("correct") is not True:raise AssertionError("canonical not accepted "+str(r and r.get("status")))
            counts["canonical_correct"]+=1
            r=grade(wrong(q,a))
            if r and r.get("correct") is True:raise AssertionError("wrong accepted")
            counts["wrong_or_invalid_rejected"]+=1
            if r and r.get("status")=="incorrect":counts["valid_wrong_rejected"]+=1
            if isinstance(a,dict):
                incomplete=dict(a);incomplete.pop(next(iter(a)))
                r=grade(incomplete)
                if r and r.get("correct") is True:raise AssertionError("missing field accepted")
                counts["missing_rejected"]+=1
            visible=student_question_payload(q)
            if set(visible)&{"answer","correct_answer","reference_solution","reference_image","junior_reference_solution"}:raise AssertionError("answer leak")
            assert visible.get("question_uid")==q["question_uid"]
            counts["safe_public_payload"]+=1
        except Exception as e:
            fail.append(dict(op=op,seed=seed,kind=type(e).__name__,reason=str(e)[:200]))
report=dict(operations=len(rows),seeds_per_operation=10,results=counts,failures=fail,status="PASS" if not fail else "FAIL",scope="shared checker + safe payload, source V3 gates remain separate")
(OUT/"chapter1_reuse_checker_qa.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
print(json.dumps(report,ensure_ascii=False)[:5000])
if fail:raise SystemExit(1)

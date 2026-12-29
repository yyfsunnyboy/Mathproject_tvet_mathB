"""Separate mathematical oracle and invariant checks for synthetic diagnostics."""
from pathlib import Path
import json
from collections import Counter,defaultdict
from diagnostic_items import build,check,TYPES
OUT=Path(__file__).resolve().parent
def oracle(q):
    g=q["givens"];t=q["item_type"]
    def choice(text):
        choices=[x["label"] for x in q["choices"] if x["text"]==text]
        assert len(choices)==1
        return choices[0]
    if t=="sign":return choice("零" if not g["x"] else "正數" if g["x"]>0 else "負數")
    if t=="opposite":return str(0-g["x"])
    if t in ("magnitude","magnitude-distance"):return str(max(g["x"],-g["x"]))
    if t=="magnitude-compare":return choice("兩數相等" if g["a"]==g["b"] else "前面的數" if g["a"]>g["b"] else "後面的數")
    if t=="natural-sub":return str(g["a"]-g["b"])
    if t=="line-locate":
        points=[p for p in q["visual_spec"]["points"] if p["label"]=="P"]
        assert len(points)==1 and points[0]["x"] not in (-9,0,9)
        return str(points[0]["x"])
    if t=="line-place":
        points=[p for p in q["visual_spec"]["points"] if p["x"]==g["x"] and p["label"] in ("P","Q","R")]
        assert len(points)==1
        return choice(points[0]["label"]+" 點")
    if t=="result-sign":
        assert g["a"]*g["b"]<0
        z=g["a"]+g["b"]
        return choice("正數" if z>0 else "負數" if z<0 else "零")
    if t=="line-direction":return choice("向右" if g["x"]>0 else "向左")
    if t=="line-move":
        stops=list(range(g["start"],g["start"]+g["steps"]+1)) if g["direction"]=="右" else list(range(g["start"],g["start"]-g["steps"]-1,-1))
        return str(stops[-1])
    if t=="cancel-pair":
        opts=[x["label"] for x in q["choices"] if "+1" in x["text"] and "−1" in x["text"]]
        assert len(opts)==1
        return opts[0]
    if t=="cancel-count":
        assert g["paired"]==min(g["positive"],g["negative"])
        return str((g["positive"]-g["paired"])+(g["negative"]-g["paired"]))
    if t=="cancel-sign":return choice(("正數","負數","零")[g["relation"]])
    assert g["a"]*g["b"]<0
    return str(sum([g["a"],g["b"]]))
tested=0;grading=0;signs=Counter();strata=Counter();choice_labels=Counter();outcomes=defaultdict(set)
for typ in TYPES:
    for seed in range(80):
        q=build(typ,seed); orig=oracle(q); assert orig==q["answer"],(typ,seed)
        assert q==build(typ,seed) and not q["routing_enabled"]
        assert check(q,orig) is True and check(q,"") is None and check(q,"not an answer") is None;grading+=3
        if "choices" in q:
            assert len({x["text"] for x in q["choices"]})==len(q["choices"])
            assert len({x["label"] for x in q["choices"]})==len(q["choices"])
            choice_labels[orig]+=1
            wrong=next(x["label"] for x in q["choices"] if x["label"]!=orig)
            assert check(q,wrong) is False and check(q,"A,B") is None;grading+=2
        else:
            assert check(q,str(int(orig)+1)) is False and check(q,orig+".0") is True and check(q,"1/0") is None;grading+=3
        if typ.startswith("unlike-add"):
            k=int(orig); sg="+1" if k>0 else "-1" if k<0 else "0"; signs[sg]+=1
            strata[sg+":"+("positive_first" if q["givens"]["a"]>0 else "negative_first")]+=1
        outcomes[typ].add(orig);tested+=1
assert len(strata)==6 and set(strata.values())=={40}
report=dict(target_order_sign_strata=dict(strata),choice_correct_label_counts=dict(choice_labels),item_types=len(TYPES),unique_candidate_KCs=len({v[0] for v in TYPES.values()}),seeds_per_type=80,independent_oracle_checks=tested,prototype_checker_assertions=grading,target_sign_coverage=dict(signs),answer_diversity={k:len(v) for k,v in outcomes.items()},limitations="mathematical oracle is separately coded by same builder, not another model; actual browser/production checker and empirical KC attribution unverified; all candidate routing disabled")
(OUT/"diagnostic_qa_report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
catalog=[dict(item_id="pilot.diag."+t,primary_kc_ids=["mathb.kc.integer."+v[0]],title=v[1],answer_kind=v[2],attribution_status="candidate_single_objective",source_ref="mathb-original-math",routing_enabled=False) for t,v in TYPES.items()]
(OUT/"diagnostic_catalog.jsonl").write_text("".join(json.dumps(x,ensure_ascii=False,sort_keys=True)+"\n" for x in catalog),encoding="utf8")
print(json.dumps(report,ensure_ascii=False))
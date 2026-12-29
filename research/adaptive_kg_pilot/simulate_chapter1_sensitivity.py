"""Synthetic sensitivity and coverage, not empirical efficacy."""
from pathlib import Path
from collections import Counter
from itertools import product
from random import Random
import json,sys
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from research.adaptive_kg_pilot.chapter1_policy import Graph,EvidenceBook,ChapterPlanner,P
from research.adaptive_kg_pilot.chapter1_session import actual_format,actual_stratum,dispatch
g=Graph.load();ops=set(g.items);formats={};strata={}
for i in g.items.values():
 q=dispatch(i,0);formats[i.operation]=actual_format(q);strata[i.operation]=actual_stratum(i,i.unique_goal_kc())
by_skill={};unavailable=Counter()
for skill,items in g.by_skill.items():
    c=Counter()
    for i in items:
        plan=ChapterPlanner(g,EvidenceBook(),ops)
        actual,reason=plan.diagnosis(i.operation,formats=formats,strata=strata)
        c["target"]+=1;c["optional_diagnostic_available" if actual else "unknown"]+=1
        if not actual:unavailable[reason]+=1
    by_skill[skill]=dict(c)
# Outcomes for three independent sign observations with 3 different
# existing representations. Actual student guess/slip unknown.
tot=Counter();weak=Counter()
for truth in ("mastered","unmastered"):
 for gval,sval in product((.05,.20,.35),(.05,.10,.20)):
  for seed in range(250):
   rng=Random(seed+10000*int(gval*100)+100*int(sval*100))
   book=EvidenceBook();k=P+"signed-context"
   for j,op in enumerate(("junior_kx_11_src04","junior_kx_11_src05","junior_kx_wb_1up_11_b01")):
    correct=rng.random()<((1-sval) if truth=="mastered" else gval)
    book.record(event_id=str(j),signature=f"s{j}",operation=op,focus=k,fmt="numeric",stratum="integer",verdict=correct,independent=True,complete=True,attribution="direct")
   tot[truth]+=1
   if book.status(k,"integer")=="candidate_weak":weak[truth]+=1
report=dict(scope="synthetic sensitivity; not learning effect or true student calibration",operations=207,skills=len(by_skill),diagnostic_coverage=by_skill,unknown_reasons=unavailable,simulated_profiles=tot,recommend_weak_counts=weak,recommend_weak_rate={k:round(weak[k]/v,4) for k,v in tot.items()},note="A missing suitable candidate is unknown, no forced detour. Some roots use existing generic hints or await legitimate elementary gap coverage.")
(Path(__file__).resolve().parent/"chapter1_sensitivity_qa.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
print(json.dumps(report,ensure_ascii=False)[:3500])

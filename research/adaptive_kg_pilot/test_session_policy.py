"""Deterministic synthetic behavior replays: engineering safety, not efficacy."""
from dataclasses import replace
from itertools import product
from pathlib import Path
from random import Random
import json
from session_policy import Session,CATALOG,TARGET,TARGET_TYPES,CONFIG,STRATEGIES
from bkt_reference import Parameters
P=Path(__file__).resolve().parent
grid=json.loads((P/"simulation_preregistration.json").read_text(encoding="utf8"))["prior_grid"]
def params(l=.5,s=.1,t=.15,g=.2,g2=.55,g3=.4):
    return {"numeric":Parameters(l,g,s,t),"choice_2":Parameters(l,g2,s,t),"choice_3":Parameters(l,g3,s,t)}
def wrong(q):
    if "choices" in q:return next(x["label"] for x in q["choices"] if x["label"]!=q["answer"])
    return str(int(q["answer"])+1)
def submit(s,q,correct=True,**kw):
    return s.submit(q["instance_id"],f"event-{s.serial}",1,q["answer"] if correct else wrong(q),**kw)
checks=0
def verify(condition):
    global checks
    assert condition
    checks+=1
s=Session(params(),1)
q=s.next();verify(s.next()==q)
verify(not s.submit(q["instance_id"],"missing",1,"")["updated"])
verify(s.current==q and s.serial==1)
verify(not s.submit(q["instance_id"],"technical",2,q["answer"],technical_error=True)["updated"])
verify(not s.submit(q["instance_id"],"interrupt",3,q["answer"],interrupted=True)["updated"])
s.pause();verify(s.next() is None and not submit(s,q)["updated"])
s.resume();verify(s.next()==q)
verify(submit(s,q,False)["updated"] and set(s.tracker.probabilities)=={TARGET})
verify(not submit(s,q)["updated"])
q=s.next();verify(q["item_type"]=="sign" and q["phase"]=="diagnosis")
verify(submit(s,q,False)["updated"]);verify(s.next() is None and s.phase=="offer")
p=dict(s.tracker.probabilities);verify(s.resolve_offer(True) is not None and s.tracker.probabilities==p)
q=s.next();verify(q["phase"]=="verification" and q["item_type"] in TARGET_TYPES)
s.hint();verify(not submit(s,q)["updated"])
q=s.next();verify(not submit(s,q,joint_unknown=True)["updated"])
verify(s.tracker.observations=={TARGET:1,"mathb.kc.integer.sign":1})
# No candidate information at this provisional threshold.
s=Session(params(),2,min_ig=1.1);submit(s,s.next(),False);verify(s.next() is None and s.phase=="offer");verify(s.resolve_offer(False) is None)
verify(s.next()["phase"]=="verification")
# Strategy scope and cap, always declining optional support.
for strategy in [None,*sorted(STRATEGIES)]:
    s=Session(params(),3,observed_strategy=strategy)
    submit(s,s.next(),False)
    while s.phase=="diagnosis":
        q=s.next()
        if q is None:break
        verify(CATALOG[q["item_type"]] in s.eligible())
        submit(s,q,False)
    verify(s.phase=="offer" and s.diag_count<=3)
    verify(s.resolve_offer(False) is None)
    verify(s.next()["phase"]=="verification")
# Complete a fully successful sequence without any diagnostic.
s=Session(params(),4)
while s.phase!="done":submit(s,s.next())
verify(s.serial==3 and s.max_diag_seen==0 and len(s.verified_strata)==3)
# Synthetic profiles include correct, persistent error, alternating/slip,
# observed strategy-specific miss, unknown strategy, no independent evidence,
# accepted/declined support, no learning from steps that aren't observed.
profiles=[
 ("mastered",None,None,"always_correct",False),
 ("persistent",None,None,"always_wrong",False),
 ("slip",None,None,"slip",False),
 ("unknown_misconception",None,"result-sign","target_wrong",False),
 ("sign_magnitude","sign-magnitude","result-sign","target_wrong",True),
 ("magnitude","sign-magnitude","magnitude","target_wrong",False),
 ("number_line","number-line","line-direction","target_wrong",True),
 ("zero_pair","zero-pair","cancel-sign","target_wrong",True),
 ("hinted",None,None,"hinted",True),
 ("joint",None,None,"joint",False),
 ("mixed_errors","zero-pair","cancel-count","alternating",False),
]
def behavior(q,profile,idx,r):
    _,strategy,missing,kind,accept=profile
    if kind=="always_correct":return True
    if kind=="always_wrong":return False
    if kind=="slip":return idx!=1
    if kind=="alternating":return idx%2==0
    if kind in ("hinted","joint"):return True
    if q["item_type"] in TARGET_TYPES:return False
    return CATALOG[q["item_type"]].observable_kc.split(".")[-1]!=missing
def replay(profile,pars,seed):
    s=Session(pars,seed,observed_strategy=profile[1])
    r=Random(seed);steps=0
    while s.phase!="done":
        steps+=1;verify(steps<=50)
        if s.phase=="offer":
            s.resolve_offer(profile[-1]);continue
        q=s.next()
        if q is None:continue
        if profile[3]=="hinted":s.hint()
        submit(s,q,behavior(q,profile,s.serial,r),joint_unknown=profile[3]=="joint")
    verify(s.serial<=12 and s.max_diag_seen<=3)
    verify(len(s.used_questions)==s.serial)
    diag_types=[e["type"] for e in s.log if e["kind"]=="issue" and e.get("phase")=="diagnosis"]
    verify(len(diag_types)==len(set(diag_types)))
    verify(len({e["instance"] for e in s.log if e["kind"]=="issue"})==s.serial)
    verify(not any(e.get("phase")=="diagnosis" and e.get("type") in TARGET_TYPES for e in s.log))
    if profile[1] is None:verify(all(e.get("type")=="sign" for e in s.log if e.get("phase")=="diagnosis"))
    if profile[3] in ("hinted","joint"):verify(not s.tracker.probabilities)
    return dict(items=s.serial,diag=sum(e.get("phase")=="diagnosis" for e in s.log if e["kind"]=="issue"),offers=sum(e["kind"]=="offer" for e in s.log),reason=s.reason,evidence=sum(s.tracker.observations.values()),strata=len(s.verified_strata))
# 81 shared hyperparameter settings; aligned format G assumptions varied together,
# not the Cartesian product across three formats. All hypotheses synthetic.
totals={p[0]:dict(sessions=0,items=0,diag=0,offers=0,three_strata=0,evidence=0,baseline_items=0,wrong_count_baseline_items=0,wrong_count_baseline_diag=0) for p in profiles}
for l,s,t,gi in product(grid["L0"],grid["S"],grid["T"],range(3)):
    pars=params(l,s,t,grid["G_numeric"][gi],grid["G_choice_2"][gi],grid["G_choice_3"][gi])
    for profile in profiles:
        for seed in (11,24,39):
            a=replay(profile,pars,seed);b=replay(profile,pars,seed);verify(a==b)
            row=totals[profile[0]];row["sessions"]+=1
            for k in ("items","diag","offers","evidence"):row[k]+=a[k]
            row["three_strata"]+=a["reason"]=="three_sign_strata_observed_not_mastery"
            # Nonpersonalized baseline: same 12 item budget, target-only, no
            # teaching. Descriptive workload comparison, not learning effect.
            seen=set();baseline_items=0
            for i in range(12):
                q={"item_type":TARGET_TYPES[i%3]};baseline_items+=1
                if behavior(q,profile,i+1,Random(seed)) and profile[3] not in ("hinted","joint"):seen.add(q["item_type"])
                else:seen.clear()
                if len(seen)==3:break
            row["baseline_items"]+=baseline_items
            # Contrasting two-wrong heuristic; not actual deployed logic.
            seen=set();misses=0;target_i=0;diag_due=False
            for i in range(12):
                row["wrong_count_baseline_items"]+=1
                if diag_due:
                    row["wrong_count_baseline_diag"]+=1;diag_due=False;misses=0
                    continue
                q={"item_type":TARGET_TYPES[target_i%3]};target_i+=1
                if profile[3] in ("hinted","joint"):continue
                if behavior(q,profile,i+1,Random(seed)):
                    seen.add(q["item_type"]);misses=0
                else:
                    seen.clear();misses+=1
                    if misses==2:diag_due=True
                if len(seen)==3:break
report=dict(status="PASS_ISOLATED_SYNTHETIC_SESSION",profiles=len(profiles),settings=81,seeds=3,
 sessions=sum(x["sessions"] for x in totals.values()),deterministic_replays=2,assertions=checks,by_profile=totals,
 limitations=["Synthetic outcome profiles; no student learning/causal improvement estimate or mastery label.","Optional support never counts as learning merely because displayed.","Unknown strategy gets only all-strategy soft candidates; no hard forced route.","No real browser integration, server persistence or actual student records yet. Baselines are target-only and synthetic two-wrong diagnostic workload, not efficacy or deployed logic."])
(P/"session_policy_qa.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
print(json.dumps(report,ensure_ascii=False))

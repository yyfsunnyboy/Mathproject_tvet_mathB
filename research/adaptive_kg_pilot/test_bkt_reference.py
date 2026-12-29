from itertools import product
from pathlib import Path
import json
from dataclasses import replace
from bkt_reference import Parameters,posterior,transition,entropy,information_gain,Tracker,Attempt,ItemSpec,rank_diagnostics
P=Path(__file__).resolve().parent
grid=json.loads((P/"simulation_preregistration.json").read_text(encoding="utf8"))["prior_grid"]
cases=0;checks=0
for fmt,guesses in [("numeric",grid["G_numeric"]),("choice_2",grid["G_choice_2"]),("choice_3",grid["G_choice_3"])]:
    for initial,g,s,t in product(grid["L0"],guesses,grid["S"],grid["T"]):
        par=Parameters(initial,g,s,t);cases+=1
        for p in (0,.1,.2,.5,.8,.9,1):
            right=posterior(p,True,par);wrong=posterior(p,False,par)
            assert 0<=wrong<=p+1e-12 and p<=right+1e-12 and right<=1
            assert 0<=information_gain(p,par)<=entropy(p)+1e-12
            assert p<=transition(p,par)<=1
            pc=p*(1-s)+(1-p)*g
            assert abs(pc*right+(1-pc)*wrong-p)<1e-12 # Bayesian law of total expectation
            checks+=4
target="mathb.kc.integer.unlike-add";sign="mathb.kc.integer.sign"
params={"numeric":Parameters(.5,.05,.1,.15),"choice_3":Parameters(.5,1/3,.1,.15),"choice_2":Parameters(.5,.5,.1,.15)}
catalog={"target":ItemSpec("target",target,"numeric","target-positive"),"diag":ItemSpec("diag",sign,"choice_3","sign-classify")}
base=Attempt("e1","i1","target",1,True,True,True,False,False,True,False,"target_outcome")
tr=Tracker(catalog,params)
try:Tracker(catalog,dict(params,choice_3=Parameters(.8,1/3,.1,.15)))
except ValueError:checks+=1
else:raise AssertionError("item format changed initial KC prior")
assert not tr.record(replace(base,event_id="",submission_index=0))["updated"];checks+=1
x=tr.record(base);assert x["updated"] and set(tr.probabilities)=={target} and x["posterior"]<x["prior"];checks+=1
assert not tr.record(base)["updated"]
assert not tr.record(replace(base,event_id="e2",submission_index=2,correct=True))["updated"];checks+=2
for i,kwargs in enumerate([dict(valid=False),dict(completed=False),dict(grade_success=False),dict(interrupted=True),dict(correct=None),dict(independent=False),dict(hint_used=True),dict(attribution="joint_unknown"),dict(attribution="single_objective"),dict(item_type="unregistered")]):
    r=tr.record(replace(base,event_id="excluded-"+str(i),instance_id="excluded-instance-"+str(i),**kwargs))
    assert not r["updated"];checks+=1
assert tr.observations=={target:1}
assert not tr.learning_opportunity("t-invalid","i1",False)["updated"]
learn=tr.learning_opportunity("t1","i1",True);assert learn["updated"] and learn["posterior"]>learn["prior"]
assert not tr.learning_opportunity("t2","i1",True)["updated"];checks+=4
diagnostic=replace(base,event_id="e3",instance_id="i3",item_type="diag",correct=True,attribution="single_objective")
r=tr.record(diagnostic);assert r["updated"] and r["kc"]==sign and tr.observations=={target:1,sign:1};checks+=1
assert not tr.record(replace(diagnostic,event_id="e4",submission_index=2,correct=False))["updated"];checks+=1
assert not tr.record(replace(base,event_id="miss",instance_id="i5",completed=False,correct=None))["updated"];checks+=1
assert tr.record(replace(base,event_id="complete",instance_id="i5",submission_index=2,correct=True))["updated"];checks+=1
a=rank_diagnostics(tr,list(catalog.values()),set());b=rank_diagnostics(tr,list(reversed(list(catalog.values()))),set())
assert a==b;checks+=1
assert not rank_diagnostics(tr,list(catalog.values()),{(target,"target-positive"),(sign,"sign-classify")});checks+=1
report=dict(prior_format_combinations=cases,combinations_per_format=81,math_and_event_assertions=checks,status="PASS_REFERENCE_BKT_ONLY",limitations="synthetic reference implementation and evidence safety checks; no complete session policy, no real student fit, no production route, no pedagogical efficacy claim")
(P/"bkt_reference_qa.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
print(json.dumps(report,ensure_ascii=False))
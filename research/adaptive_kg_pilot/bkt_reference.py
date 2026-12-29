"""Reference BKT for synthetic pilot; no production imports or student data.

P(L|response) updates only the declared observable target of a verified
first valid independent response. Learning opportunity is a separate event.
"""
from dataclasses import dataclass,field
from math import log2,isfinite
from typing import Any

@dataclass(frozen=True)
class Parameters:
    initial:float
    guess:float
    slip:float
    learn:float
    def __post_init__(self):
        if not all(isfinite(x) and 0<x<1 for x in (self.initial,self.guess,self.slip,self.learn)):
            raise ValueError("probabilities must lie strictly inside (0,1)")
        if self.guess+self.slip>=1:raise ValueError("unidentifiable direction: G+S >=1")

def posterior(p:float,correct:bool,par:Parameters)->float:
    if not isfinite(p) or not 0<=p<=1 or type(correct) is not bool:raise ValueError("invalid observation")
    lk,lu=(1-par.slip,par.guess) if correct else (par.slip,1-par.guess)
    return p*lk/(p*lk+(1-p)*lu)

def transition(p:float,par:Parameters)->float:
    if not isfinite(p) or not 0<=p<=1:raise ValueError("invalid prior")
    return p+(1-p)*par.learn

def entropy(p:float)->float:
    if not 0<=p<=1:raise ValueError("invalid p")
    return -sum(x*log2(x) for x in (p,1-p) if x>0)

def information_gain(p:float,par:Parameters)->float:
    pc=p*(1-par.slip)+(1-p)*par.guess
    return max(0,entropy(p)-pc*entropy(posterior(p,True,par))-(1-pc)*entropy(posterior(p,False,par)))

@dataclass(frozen=True)
class ItemSpec:
    item_type:str
    observable_kc:str
    format_id:str  # numeric, choice_2, choice_3
    representation_id:str

@dataclass(frozen=True)
class Attempt:
    event_id:str
    instance_id:str
    item_type:str
    submission_index:int
    valid:bool
    completed:bool
    independent:bool
    hint_used:bool
    interrupted:bool
    grade_success:bool
    correct:bool|None
    # Derived from trusted server contract, not submitted arbitrary KCs.
    attribution:str  # single_objective / target_outcome / joint_unknown

@dataclass
class Tracker:
    catalog:dict[str,ItemSpec]
    params:dict[str,Parameters]
    probabilities:dict[str,float]=field(default_factory=dict)
    seen_events:set[str]=field(default_factory=set)
    valid_instances:set[str]=field(default_factory=set)
    learned_instances:set[str]=field(default_factory=set)
    observations:dict[str,int]=field(default_factory=dict)
    evidence:list[dict[str,Any]]=field(default_factory=list)
    last_valid:dict[str,tuple[str,str]]=field(default_factory=dict)
    def __post_init__(self):
        if len({p.initial for p in self.params.values()})!=1:
            raise ValueError("one initial KC prior must not change with item format")
        if not all(s.format_id in self.params for s in self.catalog.values()):
            raise ValueError("missing response format parameters")
    def probability(self,kc,format_id):return self.probabilities.get(kc,self.params[format_id].initial)
    def record(self,a:Attempt):
        if not a.event_id or not a.instance_id or type(a.submission_index) is not int or a.submission_index<1:
            return {"result":"invalid_event_identity","updated":False}
        if a.event_id in self.seen_events:return {"result":"duplicate_event","updated":False}
        self.seen_events.add(a.event_id)
        if a.item_type not in self.catalog:
            reason="unknown_contract"
        elif a.attribution not in {"single_objective","target_outcome","joint_unknown"}:
            reason="unknown_attribution"
        elif not(a.valid and a.completed and a.grade_success) or a.interrupted or type(a.correct) is not bool:
            reason="invalid_or_incomplete"
        elif a.instance_id in self.valid_instances:
            reason="repeat_instance"
        else:
            # Even if hint was used, close the item to future purported independent
            # retries; do not learn from a re-submission after feedback.
            self.valid_instances.add(a.instance_id)
            if not a.independent or a.hint_used:
                reason="not_independent"
            elif a.attribution=="joint_unknown":
                reason="joint_evidence_only"
            else:
                spec=self.catalog[a.item_type];kc=spec.observable_kc;par=self.params[spec.format_id]
                # Only direct target types can be tagged target_outcome, and only
                # non-target isolated observations may update their own step.
                is_target=kc=="mathb.kc.integer.unlike-add"
                if (a.attribution=="target_outcome")!=is_target:
                    reason="attribution_mismatch"
                else:
                    prior=self.probability(kc,spec.format_id)
                    post=posterior(prior,a.correct,par)
                    self.probabilities[kc]=post
                    self.observations[kc]=self.observations.get(kc,0)+1
                    self.last_valid[a.instance_id]=(kc,spec.format_id)
                    row={"event_id":a.event_id,"instance_id":a.instance_id,"item_type":a.item_type,"kc":kc,"format":spec.format_id,"representation":spec.representation_id,"result":"observed","prior":prior,"posterior":post,"updated":True}
                    self.evidence.append(row);return row
        row={"event_id":a.event_id,"instance_id":a.instance_id,"item_type":a.item_type,"result":reason,"updated":False}
        self.evidence.append(row);return row
    def learning_opportunity(self,event_id,instance_id,verified):
        # No T transition for simply grading a response; only separate verified
        # instructional opportunity. At most once for each valid observed instance.
        if event_id in self.seen_events:return {"result":"duplicate_event","updated":False}
        self.seen_events.add(event_id)
        if not verified or instance_id not in self.last_valid or instance_id in self.learned_instances:
            row={"event_id":event_id,"result":"invalid_or_duplicate_learning","updated":False}
        else:
            self.learned_instances.add(instance_id)
            kc,fmt=self.last_valid[instance_id];prior=self.probabilities[kc]
            post=transition(prior,self.params[fmt]);self.probabilities[kc]=post
            row={"event_id":event_id,"instance_id":instance_id,"kc":kc,"result":"learning_transition","prior":prior,"posterior":post,"updated":True}
        self.evidence.append(row);return row

def rank_diagnostics(tracker:Tracker,candidates:list[ItemSpec],used_representations:set[tuple[str,str]],
                     min_ig:float=.02):
    """Rank by expected binary observation information gain; stable tie.
    Callers select only valid, optional eligible items (not hard forced edges).
    """
    ranked=[]
    for spec in candidates:
        if (spec.observable_kc,spec.representation_id) in used_representations:continue
        par=tracker.params[spec.format_id]
        p=tracker.probability(spec.observable_kc,spec.format_id)
        score=information_gain(p,par)
        if score>=min_ig:ranked.append((score,spec))
    return sorted(ranked,key=lambda x:(-round(x[0],12),x[1].item_type))
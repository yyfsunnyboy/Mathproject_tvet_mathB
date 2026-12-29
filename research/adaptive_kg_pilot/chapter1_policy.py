"""Chapter 1 versioned adaptive evidence and optional diagnostic policy.

Pure policy, no database or frontend imports. No final educational-efficacy
claim: thresholds are provisional and edges are for voluntary diagnosis only.
"""
from dataclasses import dataclass,field
from pathlib import Path
from collections import defaultdict
from itertools import product
import json
from .bkt_reference import Parameters,posterior,information_gain,transition

P="mathb.kc.integer."
ROOT=Path(__file__).resolve().parent
MAX_DIAG=3
MIN_IG=.02
LOW=.20
HIGH=.80
# Choice priors depend on actual number of choices, not the operation name.
def parameter_grid(fmt):
    if fmt=="numeric": gs=(.05,.2,.35)
    elif fmt.startswith("choice"):
        count=int(fmt.removeprefix("choice"))
        if not 2<=count<=6:return ()
        gs=tuple(sorted({1/count,min(.75,1/count+.1),min(.75,1/count+.2)}))
    else:return ()
    return tuple(Parameters(l,g,s,.15) for l,g,s in product((.2,.5,.8),gs,(.05,.1,.2)) if g+s<1)

# V0.7 start-point contract. A planner "unknown" reason is either a recordable
# gap (missing mapping / prerequisite / usable item / judgement) or not a gap at
# all (student exit, budget, sufficient prior evidence). Unrecognised reasons are
# never promoted to a gap or to mastery: fail closed.
GAP_KIND={
    "unmapped_target_unknown":"target_not_mapped",
    "no_eligible_one_hop_edge_unknown":"no_verified_prerequisite",
    "no_suitable_reuse_unknown":"no_usable_item",
    "diagnostic_pool_exhausted_unknown":"no_usable_item",
    "fresh_variant_exhausted_unknown":"no_usable_item",
    "information_gain_or_attribution_insufficient_unknown":"unjudged",
    "diagnostic_budget_exhausted_unknown":"unjudged",
    "evidence_insufficient_unknown":"unjudged",
}
def gap_kind(reason):return GAP_KIND.get(reason)

# Extensible, validated candidate input for cross-curriculum prerequisites.
# Nothing here is real data: rows come from an explicit caller and are only
# routable when fully validated AND backed by an existing verified item.
CROSS_REQUIRED=("from_kc_id","to_kc_id","from_curriculum","to_curriculum","from_operation",
                "relation_type","strategy_scope","validation_status","rights_status")
def resolve_cross_links(rows,target_kcs,*,items,available):
    """Return (usable prerequisite KCs, gap records). Never fabricates a link."""
    usable=set();gaps=[]
    def gap(kind,r):
        row=dict(kind=kind,from_kc=r.get("from_kc_id"),to_kc=r.get("to_kc_id"))
        if row not in gaps:gaps.append(row)
    for r in rows or ():
        if not isinstance(r,dict) or r.get("to_kc_id") not in target_kcs:continue
        valid=(all(k in r for k in CROSS_REQUIRED) and r["relation_type"]=="soft_prerequisite"
               and r["strategy_scope"]=="all" and r["validation_status"]=="validated_content"
               and r["rights_status"]=="allowed")
        if not valid:gap("cross_link_unverified",r);continue
        item=items.get(r["from_operation"])
        if item is None or item.operation not in available or r["from_kc_id"] not in item.direct_kcs():
            gap("cross_link_no_usable_item",r);continue
        usable.add(r["from_kc_id"])
    return usable,gaps

@dataclass(frozen=True)
class MapItem:
    operation:str
    component:str
    skill:str
    section:str
    kcs:tuple
    fields:tuple
    mode:str
    field_schema:str
    answer_type:str
    domain:str
    @classmethod
    def parse(cls,row):
        return cls(row["problem_type_id"],row["component_id"],row["skill_id"],row["section"],
                   tuple(row["kc_ids"]),tuple((f["field"],tuple(f["kc_ids"]),f["evidence_mode"]) for f in row["fields"]),
                   row["evidence_mode"],row["field_schema"],row["answer_type"],row["domain_key"])
    def direct_fields(self,kc):
        return tuple(f for f,ks,e in self.fields if ks==(kc,) and e=="direct_objective_candidate")
    def direct_kcs(self):
        return tuple(sorted({ks[0] for _,ks,e in self.fields if len(ks)==1 and e=="direct_objective_candidate"}))
    def unique_goal_kc(self):
        return self.kcs[0] if self.mode=="direct_objective_candidate" and len(self.kcs)==1 else None

class Graph:
    def __init__(self,items,nodes,edges):
        self.items={i.operation:i for i in items}
        self.nodes={n["kc_id"]:n for n in nodes}
        self.edges=tuple(edges)
        self.by_skill=defaultdict(list)
        self.direct=defaultdict(list)
        for i in items:
            assert all(k in self.nodes for k in i.kcs),i.operation
            self.by_skill[i.skill].append(i)
            for k in i.direct_kcs():self.direct[k].append(i)
        for e in edges:
            assert e["from_kc_id"] in self.nodes and e["to_kc_id"] in self.nodes
            assert not e["routing_enabled"] # candidate data never enables forced routing
    @classmethod
    def load(cls):
        def read(name):return [json.loads(l) for l in (ROOT/name).read_text(encoding="utf8").splitlines()]
        return cls([MapItem.parse(r) for r in read("chapter1_item_map_candidates.jsonl")],
                   read("chapter1_kc_candidates.jsonl"),read("chapter1_edge_candidates.jsonl"))
    def candidates(self,target_kcs,strategy=None):
        # One hop, only optional relevant soft edges. A strategy-specific soft
        # edge is eligible only with trusted strategy evidence; hard & related
        # edges never route an unknown learner.
        result=set()
        for e in self.edges:
            if e["to_kc_id"] not in target_kcs or e["relation_type"]!="soft_prerequisite":continue
            scope=e["strategy_scope"]
            content=e.get("content_scope")
            content_known=(content=="target_ten_negative" and P+"ten-negative" in target_kcs) or (content=="target_negative_base_sign" and P+"power-sign" in target_kcs)
            if scope=="all" or content_known or (strategy is not None and isinstance(scope,list) and strategy in scope):result.add(e["from_kc_id"])
        return result

@dataclass
class EvidenceBook:
    # Ledger of direct independent observations. No raw answers or personal IDs.
    events:list=field(default_factory=list)
    observations:dict=field(default_factory=dict)
    seen_ids:set=field(default_factory=set)
    used_signatures:set=field(default_factory=set)
    learning_ids:set=field(default_factory=set)
    def record(self,*,event_id,signature,operation,focus,fmt,stratum,verdict,
               independent,complete,attribution):
        if not event_id or event_id in self.seen_ids:return "duplicate_event"
        self.seen_ids.add(event_id)
        result="direct"
        if signature in self.used_signatures:result="repeated_item"
        elif not complete or type(verdict) is not bool:result="technical_or_incomplete"
        else:
            self.used_signatures.add(signature)
            if not independent:result="not_independent"
            elif attribution!="direct" or not focus or not isinstance(fmt,str) or not parameter_grid(fmt) or not stratum:result="joint_or_unknown"
        row=dict(event_id=event_id,signature=signature,operation=operation,kc=focus,format=fmt,stratum=stratum,
                 correct=verdict,status=result)
        self.events.append(row)
        if result=="direct":self.observations.setdefault((focus,stratum),[]).append(row)
        return result
    def verified_learning(self,event_id,kc,stratum,*,verified=False):
        # Separate verified instruction marker, no automatic transition for hint clicks.
        if not verified or not event_id or event_id in self.learning_ids or (kc,stratum) not in self.observations:return False
        self.learning_ids.add(event_id)
        row=dict(event_id=event_id,kc=kc,stratum=stratum,status="verified_learning")
        self.observations[(kc,stratum)].append(row)
        self.events.append(row)
        return True
    def bounds(self,kc,stratum):
        rows=self.observations.get((kc,stratum),[])
        if not rows:return (.2,.8,0)
        # Same latent prior/slip across items; guessing prior conditional on
        # response format using conservative low/nominal/high quantiles.
        probs=[];num=sum(r["status"]=="direct" for r in rows)
        for l,s,gindex in product((.2,.5,.8),(.05,.1,.2),range(3)):
            p=l
            for r in rows:
                if r["status"]=="verified_learning":
                    p=transition(p,Parameters(.5,.2,.1,.15));continue
                g=sorted({par.guess for par in parameter_grid(r["format"])})
                guess=g[min(gindex,len(g)-1)]
                p=posterior(p,r["correct"],Parameters(l,guess,s,.15))
            probs.append(p)
        return min(probs),max(probs),num
    def status(self,kc,stratum):
        lo,hi,n=self.bounds(kc,stratum)
        if n<2 or len({r["operation"] for r in self.observations.get((kc,stratum),[]) if r["status"]=="direct"})<2:return "unknown"
        if hi<=LOW:return "candidate_weak"
        if lo>=HIGH:return "strong_evidence_not_mastery"
        return "unknown"
    def export(self):
        # event payload persisted by production adapter, never trust client JSON.
        return {"events":list(self.events),"learning_ids":sorted(self.learning_ids)}
    @classmethod
    def restore(cls,blob):
        b=cls()
        for r in blob.get("events",[]):
            if r["status"]=="verified_learning":
                b.verified_learning(r["event_id"],r["kc"],r["stratum"],verified=True)
                continue
            # Trusted server event log, never deserialized from client.
            b.events.append(dict(r));b.seen_ids.add(r["event_id"])
            if r["status"]!="technical_or_incomplete":b.used_signatures.add(r["signature"])
            if r["status"]=="direct":b.observations.setdefault((r["kc"],r["stratum"]),[]).append(dict(r))
        return b

@dataclass(frozen=True)
class Choice:
    operation:str
    kc:str|None
    reason:str
    mode:str
    fields:tuple=()
    score:float=0.

@dataclass
class ChapterPlanner:
    graph:Graph
    book:EvidenceBook
    available:set
    # Session coverage is not permanent mastery or original progress.
    issued_operations:set=field(default_factory=set)
    visited_skills:set=field(default_factory=set)
    diagnostic_seen:set=field(default_factory=set)
    diag_count:int=0
    # Validated cross-curriculum prerequisite KCs supplied by the caller; empty
    # by default, so existing one-hop behaviour is unchanged.
    extra_kcs:set=field(default_factory=set)
    def goal(self,formats=None,strata=None):
        # Prefer an unseen skill, then new observable goal/different operation.
        # An ordinary chapter card's target may be mixed/J: practice can occur
        # without a direct KB update. No unsupported item or fake KC.
        rows=[i for i in self.graph.items.values() if i.operation in self.available and i.operation not in self.issued_operations]
        if not rows:return None
        def rank(i):
            direct=i.unique_goal_kc()
            # No cross-domain certainty. Until actual issued item strata and
            # format are known, use neutral exploration and preserve coverage.
            stratum=(strata or {}).get(i.operation)
            fmt=(formats or {}).get(i.operation)
            l,h,n=self.book.bounds(direct,stratum) if direct and stratum else (.2,.8,0)
            grid=parameter_grid(fmt) if isinstance(fmt,str) else ()
            ig=min((information_gain((l+h)/2,p) for p in grid),default=0)
            status=self.book.status(direct,stratum) if direct and stratum else "unknown"
            strong=status=="strong_evidence_not_mastery"
            weak=status=="candidate_weak"
            return (i.skill in self.visited_skills,not weak,bool(strong),not bool(direct),-ig,n,i.section,i.skill,i.operation)
        i=min(rows,key=rank)
        self.issued_operations.add(i.operation);self.visited_skills.add(i.skill)
        k=i.unique_goal_kc()
        return Choice(i.operation,k,"chapter coverage & under-observed direct target","target",i.direct_fields(k) if k else ())
    def diagnosis(self,target_operation,*,stratum="integer",strategy=None,formats=None,strata=None):
        if self.diag_count>=MAX_DIAG:return None,"diagnostic_budget_exhausted_unknown"
        target=self.graph.items.get(target_operation)
        if not target:return None,"unmapped_target_unknown"
        kcs=self.graph.candidates(target.kcs,strategy)|set(self.extra_kcs)
        if not kcs:return None,"no_eligible_one_hop_edge_unknown"
        suitable=0;unused=0;identified=0
        candidates=[]
        for k in kcs:
            for i in self.graph.direct.get(k,()):
                item_stratum=(strata or {}).get(i.operation,stratum)
                lo,hi,_=self.book.bounds(k,item_stratum)
                if i.operation not in self.available or i.operation==target_operation:continue
                suitable+=1
                if (k,i.operation) in self.diagnostic_seen:continue
                unused+=1
                if self.book.status(k,item_stratum)=="strong_evidence_not_mastery":continue
                identified+=1
                p=(lo+hi)/2
                fmt=(formats or {}).get(i.operation)
                grid=parameter_grid(fmt) if isinstance(fmt,str) else ()
                if not grid:continue
                # conservative expected information gain, no empirical learning-efficacy claim
                score=min(information_gain(p,par) for par in grid)
                if score<MIN_IG:continue
                candidates.append((score,i,k))
        if not candidates:
            if not suitable:return None,"no_suitable_reuse_unknown"
            if not unused:return None,"diagnostic_pool_exhausted_unknown"
            if not identified:return None,"prior_evidence_sufficient_no_detour"
            return None,"information_gain_or_attribution_insufficient_unknown"
        score,i,k=sorted(candidates,key=lambda x:(-x[0],len(x[1].kcs),len(x[1].fields),x[1].operation,x[2]))[0]
        self.diag_count+=1;self.diagnostic_seen.add((k,i.operation))
        return Choice(i.operation,k,"optional one-hop diagnostic, conservative information gain","diagnosis",i.direct_fields(k),score),None
    def new_diagnostic_episode(self):
        self.diag_count=0;self.diagnostic_seen.clear()

"""Isolated, synthetic adaptive session. Not a production adapter.
All item grades and evidence flags are trusted server-side inputs; the UI must
never accept client-supplied KC, correctness, strategy or learning verification.
"""
from dataclasses import dataclass,field
from pathlib import Path
import json
if __package__:
    from .diagnostic_items import build,check,TYPES,PREFIX
    from .bkt_reference import Tracker,ItemSpec,Attempt,Parameters,rank_diagnostics
else:
    from diagnostic_items import build,check,TYPES,PREFIX
    from bkt_reference import Tracker,ItemSpec,Attempt,Parameters,rank_diagnostics

ROOT=Path(__file__).resolve().parent
TARGET=PREFIX+"unlike-add"
TARGET_TYPES=tuple(t for t in TYPES if t.startswith("unlike-add-"))
STRATEGIES={"sign-magnitude","number-line","zero-pair"}
EDGES=[json.loads(line) for line in (ROOT/"edge_candidates.jsonl").read_text(encoding="utf8").splitlines()]
CONFIG=json.loads((ROOT/"simulation_preregistration.json").read_text(encoding="utf8"))["routing"]
CATALOG={}
for t,(kc,_,mode) in TYPES.items():
    q=build(t,2)
    fmt="numeric" if mode=="number" else "choice_"+str(len(q["choices"]))
    CATALOG[t]=ItemSpec(t,PREFIX+kc,fmt,t)
SUPPORT={
 "sign":"正數比零大，負數比零小，零不是正數也不是負數。先看負號，再確認是否為零。",
 "opposite":"相反數與原數到零的距離相同，方向相反；零的相反數仍是零。",
 "magnitude":"絕對值是到零的距離，不會是負數。",
 "magnitude-compare":"把兩個非負量值比較。相同時選相等，不要猜正負號。",
 "natural-sub":"先算較大數減較小數；例如 9−4=5。",
 "result-sign":"比較正、負兩數的絕對值，和的符號跟絕對值較大的那一數相同；相等時和為零。",
 "line-place":"在數線上，零的右邊為正，左邊為負，每格依刻度定位。",
 "line-direction":"加正數往右移，加負數往左移。",
 "line-move":"從第一個位置開始，沿給定方向走指定格數，最後的位置就是結果。",
 "cancel-pair":"一個 +1 和一個 −1 配對，總值為零，可以同時移走。",
 "cancel-count":"每個零對移走兩枚籌碼，算還剩下多少枚。",
 "cancel-sign":"只剩正籌碼就是正數，只剩負籌碼就是負數，沒有剩下就是零。",
}
@dataclass
class Session:
    params:dict[str,Parameters]
    seed:int=0
    # Strategy supplied only by verified independent step evidence in experiments.
    # Never infer from final answer or client self-report.
    observed_strategy:str|None=None
    min_ig:float=CONFIG["min_information_gain_bits"]
    tracker:Tracker=field(init=False)
    phase:str=field(default="target",init=False)
    current:dict|None=field(default=None,init=False)
    serial:int=field(default=0,init=False)
    target_cursor:int=field(default=0,init=False)
    diag_count:int=field(default=0,init=False)
    max_diag_seen:int=field(default=0,init=False)
    paused:bool=field(default=False,init=False)
    used_questions:set=field(default_factory=set,init=False)
    used_repr:set=field(default_factory=set,init=False)
    diag_wrong:list=field(default_factory=list,init=False)
    verified_strata:set=field(default_factory=set,init=False)
    log:list=field(default_factory=list,init=False)
    reason:str|None=field(default=None,init=False)
    hints:set=field(default_factory=set,init=False)
    def __post_init__(self):
        if self.observed_strategy is not None and self.observed_strategy not in STRATEGIES:raise ValueError("unknown strategy")
        self.tracker=Tracker(CATALOG,self.params)
    def eligible(self):
        allowed=set()
        for e in EDGES:
            if e["to_kc_id"]!=TARGET:continue
            scope=e["strategy_scope"];scope=[scope] if isinstance(scope,str) else scope
            if self.observed_strategy in scope or ("all" in scope and e["relation_type"]=="soft_prerequisite"):
                allowed.add(e["from_kc_id"])
        return [s for s in CATALOG.values() if s.observable_kc in allowed]
    def stop(self,reason):
        self.phase="done";self.reason=reason;self.current=None
        self.log.append({"kind":"stop","reason":reason,"items":self.serial})
    def offer(self):
        self.phase="offer"
        self.log.append({"kind":"offer","optional_support":bool(self.diag_wrong),"evidence":"候選弱點，不等於未掌握" if self.diag_wrong else "證據不足"})
    def next(self):
        if self.paused or self.phase in ("done","offer"):return None
        if self.current:return self.current
        if self.serial>=CONFIG["max_session_items"]:
            self.stop("workload_limit_evidence_not_mastery");return None
        if self.phase=="diagnosis":
            if self.diag_count>=CONFIG["max_consecutive_diagnostics"]:self.offer();return None
            candidates=rank_diagnostics(self.tracker,self.eligible(),self.used_repr,self.min_ig)
            if not candidates:
                if any(e["kind"]=="return_target" for e in self.log):self.stop("diagnostic_evidence_exhausted_unknown")
                else:self.offer()
                return None
            t=candidates[0][1].item_type
        else:
            # Rotate all sign strata and swap order on subsequent cycles.
            t=TARGET_TYPES[self.target_cursor%len(TARGET_TYPES)]
        for n in range(500):
            s=self.seed*10000+self.serial*502+n
            if t in TARGET_TYPES:
                desired_order=(self.target_cursor//3)%2
                s=2*(s//2)+desired_order
            q=build(t,s)
            # Signature includes visible problem and labeled choices; for target
            # also forbid the same mathematical operands in either order.
            sig=(t,tuple(sorted(q["givens"].values()))) if t in TARGET_TYPES else (t,q["question_text"],tuple(c["text"] for c in q.get("choices",[])))
            if sig not in self.used_questions:break
        else:
            if self.phase=="diagnosis":self.offer()
            else:self.stop("item_pool_exhausted")
            return None
        self.used_questions.add(sig)
        self.serial+=1
        q=dict(q,instance_id=f"s{self.seed}-i{self.serial}",phase=self.phase)
        self.current=q
        if self.phase=="diagnosis":
            self.diag_count+=1;self.max_diag_seen=max(self.max_diag_seen,self.diag_count)
            spec=CATALOG[t];self.used_repr.add((spec.observable_kc,spec.representation_id))
        else:self.target_cursor+=1
        self.log.append({"kind":"issue","instance":q["instance_id"],"type":t,"phase":self.phase,"seed":s})
        return q
    def hint(self):
        if self.current and not self.paused:self.hints.add(self.current["instance_id"])
    def submit(self,instance_id,event_id,submission_index,answer,*,technical_error=False,interrupted=False,joint_unknown=False):
        q=self.current
        if self.paused or q is None or q["instance_id"]!=instance_id:
            return {"result":"not_current","updated":False}
        if event_id in self.tracker.seen_events:return {"result":"duplicate_event","updated":False}
        grade=None if technical_error or interrupted else check(q,answer)
        attr="joint_unknown" if joint_unknown else ("target_outcome" if q["item_type"] in TARGET_TYPES else "single_objective")
        hinted=instance_id in self.hints
        row=self.tracker.record(Attempt(event_id,instance_id,q["item_type"],submission_index,grade is not None,grade is not None,not hinted,hinted,interrupted,not technical_error,grade,attr))
        self.log.append({"kind":"submission","instance":instance_id,"result":row["result"],"correct":grade})
        if grade is None or row["result"] in ("duplicate_event","invalid_event_identity"):return row
        self.current=None
        if self.phase=="diagnosis":
            if row["updated"] and grade is False:self.diag_wrong.append((q["item_type"],instance_id))
            if self.diag_count>=CONFIG["max_consecutive_diagnostics"]:self.offer()
        else:
            if row["updated"] and grade:
                self.verified_strata.add(q["item_type"])
                if len(self.verified_strata)==3:self.stop("three_sign_strata_observed_not_mastery")
                else:self.phase="verification"
            elif row["updated"] and grade is False:
                self.verified_strata.clear()
                # Open a bounded optional diagnostic episode; never a forced
                # prerequisite course or a knowledge mastery classification.
                self.diag_count=0;self.diag_wrong.clear()
                remaining=rank_diagnostics(self.tracker,self.eligible(),self.used_repr,self.min_ig)
                if remaining or not self.used_repr:
                    self.phase="diagnosis"
                else:self.stop("diagnostic_evidence_exhausted_unknown")
            else:
                # No independent evidence; return to a fresh target.
                self.phase="verification"
        return row
    def resolve_offer(self,accept_support:bool):
        if self.phase!="offer" or self.paused:raise ValueError("no current offer")
        guidance=None
        if accept_support and self.diag_wrong:
            # One concrete optional explanation, no BKT T solely for clicking it.
            t,_=self.diag_wrong[0];guidance=SUPPORT.get(CATALOG[t].observable_kc.removeprefix(PREFIX))
        self.log.append({"kind":"return_target","support_shown":guidance is not None})
        self.phase="verification";self.diag_count=0
        return guidance
    def pause(self):self.paused=True;self.log.append({"kind":"pause"})
    def resume(self):self.paused=False;self.log.append({"kind":"resume"})

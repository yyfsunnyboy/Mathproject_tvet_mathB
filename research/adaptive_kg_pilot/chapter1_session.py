"""Shared, serializable adaptive chapter session, independent of ordinary mastery.

All of the actual question data and grades come from server-side existing
Gencode V3 generators/checkers. A session is not a calibrated mastery claim.
"""
from dataclasses import asdict
from fractions import Fraction
from hashlib import sha256
from secrets import randbelow,token_urlsafe
from math import isfinite
import json
from .chapter1_policy import Graph,ChapterPlanner,EvidenceBook,Choice,P,MAX_DIAG,gap_kind,resolve_cross_links
from .chapter1_grade import grade_existing
from core.practice_student_payload import student_question_payload
from core.gencode.registered_operation_dispatch import dispatch_registered_operation

LIMIT=24
REMEDIATION_GOAL=2
REMEDIATION_LIMIT=4
def dispatch(item,seed):
    _,q=dispatch_registered_operation(item.domain,item.operation,seed=seed)
    return q

def actual_format(q,fields=()):
    if q.get("problem_type_id")=="junior_kx_11_src06":return "unknown"
    c=q.get("answer_contract") or {};typ=c.get("answer_type")
    if typ=="single_choice":
        n=len(q.get("choices") or c.get("choices") or [])
        return "choice"+str(n) if 2<=n<=6 else "unknown"
    if typ=="multi_choice":return "unknown"
    if typ=="multi_part":
        parts=[p for p in c.get("parts",[]) if not fields or p["key"] in fields]
        if not parts:return "unknown"
        opts=[len(p.get("choices") or []) for p in parts]
        if any(opts):
            n=min(x for x in opts if x)
            return "choice"+str(n) if all(x>=2 for x in opts) and n<=6 else "unknown"
        # Free-response prior, not claimed calibrated guess rate; exact
        # validators determine whether the server result is interpretable.
        return "numeric" if all(p.get("checker") in {"rational_checker","numeric_checker","expression_equivalence_checker","solution_set_checker","text_short_checker"} for p in parts) else "unknown"
    return "unknown"

def actual_stratum(item,focus=None):
    k=(focus or "").removeprefix(P)
    if k.startswith("scientific") or k=="ten-negative":return "base10"
    if k.startswith("power"):return "integer_nonnegative_exponent"
    if k in {"rational-order","rational-line","order-reason","magnitude-enumerate","magnitude-property"}:return "rational_presentation"
    if k in {"opposite","magnitude","sign","integer-class"}:
        short=item.operation.removeprefix("junior_kx_")
        integer_only={"wb_1up_ch1_c01","wb_1up_ch1_c03","wb_1up_ch1_c04a","wb_1up_ch1_c04b","11_src24"}
        return "integer" if short in integer_only else "mixed_rational_presentation"
    return "integer"

def actual_public(q):
    return student_question_payload(q)
def fingerprint(q):
    data=actual_public(q)
    # Include the visible stem, choices, plot/table and identity, not per-instance
    # fields or correct answers. Different display-only uid is not new evidence.
    keys=("problem_type_id","question_text","choices","table_data","visual_spec","answer_contract","subquestions","image_base64")
    return sha256(json.dumps({k:data.get(k) for k in keys},sort_keys=True,ensure_ascii=False,default=str).encode()).hexdigest()

def answer_complete(q,answer):
    typ=(q.get("answer_contract") or {}).get("answer_type")
    if typ=="multi_part":
        keys={p["key"] for p in q["answer_contract"]["parts"]}
        if isinstance(answer,list):
            order=(q.get("table_data") or {}).get("answer_order") or [p["key"] for p in q["answer_contract"]["parts"]]
            answer=dict(zip(order,answer)) if len(answer)==len(order) else None
        if not isinstance(answer,dict) or set(answer)!=keys or not all(isinstance(v,str) and bool(v.strip()) and len(v)<=512 for v in answer.values()):
            return None
        return answer
    if typ=="single_choice":return answer if isinstance(answer,str) and answer.strip() and len(answer)<=100 else None
    if typ=="multi_choice":return answer if isinstance(answer,list) and answer and len(answer)<=8 and all(isinstance(x,str) for x in answer) else None
    return None

def focused_observation(q,answer,grade,choice):
    if not choice.kc:return None
    if choice.fields==("$response",):return grade.get("correct") if type(grade.get("correct")) is bool else None
    verdict={r.get("key"):r for r in grade.get("per_part_results",[]) if isinstance(r,dict)}
    if not choice.fields or any(k not in verdict for k in choice.fields):return None
    if any(verdict[k].get("reason") in {"missing","parse_error","invalid_input","system_error"} or type(verdict[k].get("correct")) is not bool for k in choice.fields):return None
    if choice.kc==P+"signed-context":
        # Magnitude supplied by prompt: wrong magnitude cannot be sign evidence.
        from core.adaptive_navigation import sign_observation
        return sign_observation(answer,q.get("correct_answer",q.get("answer")),choice.fields)
    return all(verdict[k]["correct"] for k in choice.fields)

class ChapterSession:
    def __init__(self,graph,available,book=None,mode="chapter",ordinary_target=None,loader=dispatch,seed=None,preflight=None,cross_links=()):
        if mode not in ("chapter","ordinary"):raise ValueError("mode")
        self.graph=graph;self.book=book or EvidenceBook()
        self.available=set(available)&set(graph.items)
        self.planner=ChapterPlanner(graph,self.book,self.available)
        self.mode=mode;self.ordinary_target=ordinary_target or None
        if mode=="ordinary" and (not ordinary_target or ordinary_target not in self.available):raise ValueError("target unavailable")
        self.loader=loader;self.seed=randbelow(10**8) if seed is None else int(seed)
        self.serial=0;self.current=None;self.choice=None;self.current_seed=None
        self.target=ordinary_target;self.phase="diagnosis" if mode=="ordinary" else "target"
        self.paused=False;self.assisted=False;self.seen=set();self.receipts={};self.reason=None
        self.weak=None;self.diag_attempts=[];self.last_result=None
        self.remediation_streak=0;self.remediation_attempts=0
        self.formats={};self.strata={}
        # Recorded coverage gaps (not "no gap", not mastery); cross_links are
        # optional validated candidates, never persisted from the client.
        self.gaps=[];self.cross_links=tuple(cross_links)
        # A pure contract sample per available operation; no canonical answers kept.
        if preflight is not None:
            self.formats=dict(preflight["formats"]);self.strata=dict(preflight["strata"])
            if "junior_kx_11_src06" in self.formats:self.formats["junior_kx_11_src06"]="unknown"
            if set(self.formats)!=self.available or set(self.strata)!=self.available:raise ValueError("preflight registry mismatch")
            return
        for op in sorted(self.available):
            item=graph.items[op]
            q=self.loader(item,0)
            self._validate(item,q)
            k=item.unique_goal_kc()
            self.formats[op]=actual_format(q)
            self.strata[op]=actual_stratum(item,k)
    def _validate(self,item,q):
        if q.get("problem_type_id")!=item.operation or q.get("component_id")!=item.component or q.get("graded") is False:
            raise ValueError("registered item identity unavailable")
        c=q.get("answer_contract") or {}
        if c.get("answer_type")!=item.answer_type:raise ValueError("answer contract changed")
        if item.field_schema=="fixed":
            parts=tuple(p["key"] for p in c.get("parts",[])) or ("$response",)
            if parts!=tuple(f[0] for f in item.fields):raise ValueError("field schema changed")
    def _issue(self,choice):
        item=self.graph.items[choice.operation]
        for i in range(30):
            seed=self.seed+self.serial*1009+i
            q=self.loader(item,seed);self._validate(item,q)
            q=dict(q,skill_id=item.skill,graded=True,current_level=1)
            sig=fingerprint(q)
            if sig not in self.seen and sig not in self.book.used_signatures:break
        else:
            self.reason="fresh_variant_exhausted_unknown"
            self.phase="return" if self.target else "paused_budget"
            self._note_gap(self.reason)
            return None
        self.seen.add(sig);self.serial+=1;self.current_seed=seed;self.choice=choice
        self.current=dict(q,question_uid="ch1-"+token_urlsafe(18))
        self.assisted=False
        return self._public()
    def _note_gap(self,reason,extra=()):
        kind=gap_kind(reason)
        rows=([dict(kind=kind,reason=reason)] if kind else [])+[dict(g) for g in extra]
        for r in rows:
            r["target"]=self.target
            if r not in self.gaps:self.gaps.append(r)
    def start_here(self):
        # Current Skill is the start point: no verified/usable prerequisite or no
        # judgement. This is a recorded gap, never a mastery or "no gap" claim.
        return self.phase in ("return","ordinary_return") and gap_kind(self.reason) is not None
    def start_point(self):
        return dict(here=True,gap_kind=gap_kind(self.reason),judged=False,mastery_claim=False) if self.start_here() else None
    def progress(self):
        focus=self.weak if self.phase in ("offer_support","remediation") else (self.choice.kc if self.choice else None)
        return dict(phase=self.phase,original_skill=self.graph.items[self.target].skill if self.target else None,
            focus=self.graph.nodes[focus]["name"] if focus else None,
            diagnosis_index=self.planner.diag_count,diagnosis_limit=MAX_DIAG,
            remediation_streak=self.remediation_streak,remediation_goal=REMEDIATION_GOAL,
            remediation_attempts=self.remediation_attempts,remediation_limit=REMEDIATION_LIMIT,
            assisted=self.assisted,reason=self.reason,start_here=self.start_here())
    def _public(self):
        return dict(actual_public(self.current),adaptive_phase=self.phase,
                    adaptive_goal=self.graph.nodes[self.choice.kc]["name"] if self.choice.kc else "整數運算綜合練習",
                    adaptive_skill=self.graph.items[self.choice.operation].skill,adaptive_progress=self.progress())
    def _status(self):
        return dict(adaptive_state="paused" if self.paused else self.phase,reason=self.reason,
                    target_operation=self.target,can_support=bool(self.weak),
                    covered_skills=len(self.planner.visited_skills),mastery_claim=False,start_point=self.start_point(),
                    adaptive_progress=self.progress())
    def next(self):
        if self.current and not self.paused:return self._public()
        if self.paused or self.phase in {"offer_help","offer_support","ordinary_return","paused_budget","done"}:return self._status()
        if self.serial>=LIMIT:
            self.reason="session_workload_cap_not_mastery";self.phase="ordinary_return" if self.mode=="ordinary" else "paused_budget";return self._status()
        if self.phase=="return":
            if self.mode=="ordinary":self.phase="ordinary_return";return self._status()
            i=self.graph.items[self.target];k=i.unique_goal_kc()
            return self._issue(Choice(i.operation,k,"fresh original target","return",i.direct_fields(k) if k else ())) or self._status()
        if self.phase=="diagnosis":
            extra,cross_gaps=set(),[]
            if self.cross_links and self.target in self.graph.items:
                extra,cross_gaps=resolve_cross_links(self.cross_links,self.graph.items[self.target].kcs,items=self.graph.items,available=self.available)
            self.planner.extra_kcs=extra
            c,reason=self.planner.diagnosis(self.target,formats=self.formats,strata=self.strata)
            if not c:
                self.reason=reason
                if not self.weak:self._note_gap(reason,cross_gaps)
                self.phase="offer_support" if self.weak else "return";return self.next() if self.phase=="return" else self._status()
            return self._issue(c) or self._status()
        if self.phase=="remediation":
            k=self.weak
            options=[i for i in self.graph.direct[k] if i.operation in self.available]
            if self.mode=="ordinary" and self.target in self.graph.items:
                target=self.graph.items[self.target]
                stratum=actual_stratum(target,target.unique_goal_kc())
                options=[i for i in options if actual_stratum(i,k)==stratum]
            if not options:self.phase="return";return self.next()
            i=min(options,key=lambda i:(i.operation in {x[0] for x in self.diag_attempts},len(i.fields),i.operation))
            return self._issue(Choice(i.operation,k,"fresh practice with existing AI tutor available","remediation",i.direct_fields(k))) or self._status()
        choice=self.planner.goal(formats=self.formats,strata=self.strata)
        if not choice:self.phase="done";self.reason="candidate_pool_exhausted_not_mastery";return self._status()
        self.target=choice.operation
        return self._issue(choice) or self._status()
    def choose(self,accept):
        if type(accept) is not bool or self.paused:raise ValueError("invalid choice")
        if self.phase=="offer_help":
            if accept:
                self.planner.new_diagnostic_episode();self.weak=None;self.diag_attempts=[];self.phase="diagnosis"
            else:self.phase="return"
            return self._status()
        if self.phase=="offer_support":
            if accept and self.weak:
                self.phase="remediation";self.remediation_streak=0;self.remediation_attempts=0
                return self._status()
            self.phase="return";return self._status()
        raise ValueError("no offer")
    def hint(self,uid):
        if not self.current or self.paused or uid!=self.current["question_uid"]:raise ValueError("stale")
        self.assisted=True
        return "解題協助請使用 AI 助教。"  # legacy assist marker; no math hint
    def pause(self):
        self.paused=True
        if self.current:self.assisted=True # interruptions do not become direct evidence
    def resume(self):self.paused=False
    def exit_diagnosis(self):
        if self.phase not in {"diagnosis","offer_support","remediation"}:raise ValueError("not detour")
        self.current=None;self.phase="return";self.reason="student_returned"
        return self._status()
    def submit(self,uid,request_id,answer):
        if not isinstance(request_id,str) or not request_id or len(request_id)>100:raise ValueError("request id")
        compact=sha256(json.dumps(answer,ensure_ascii=False,sort_keys=True,default=str).encode()).hexdigest()
        if request_id in self.receipts:
            stored_uid,stored_digest,out=self.receipts[request_id]
            if (stored_uid,stored_digest)!=(uid,compact):raise ValueError("receipt conflict")
            return out
        if self.paused or not self.current or uid!=self.current["question_uid"]:return dict(adaptive_state="stale")
        q=self.current;parsed=answer_complete(q,answer)
        if parsed is None:return dict(adaptive_state="incomplete",message="請完成每個作答欄位。")
        res=grade_existing(parsed,q,self.graph.items[self.choice.operation].skill)
        if not res or res.get("status","") not in {"","correct","incorrect"} or res.get("system_error") or res.get("invalid_input") or type(res.get("correct")) is not bool:
            return dict(adaptive_state="incomplete",message="尚未取得有效判分，請確認作答格式。")
        correct=res["correct"]
        focused=focused_observation(q,parsed,res,self.choice)
        item=self.graph.items[self.choice.operation]
        st=actual_stratum(item,self.choice.kc)
        evidence=self.book.record(event_id=uid,signature=fingerprint(q),operation=item.operation,
            focus=self.choice.kc,fmt=actual_format(q,self.choice.fields),stratum=st,verdict=focused if focused is not None else correct,
            independent=not self.assisted,complete=True,attribution="direct" if focused is not None else "joint")
        old_phase=self.phase;self.current=None
        if old_phase=="diagnosis":
            self.diag_attempts.append((item.operation,self.choice.kc,evidence))
            if evidence=="direct" and self.book.status(self.choice.kc,st)=="candidate_weak":
                self.weak=self.choice.kc;self.phase="offer_support"
            elif self.planner.diag_count>=MAX_DIAG:
                self.reason="evidence_insufficient_unknown";self.phase="return";self._note_gap(self.reason)
        elif old_phase=="remediation":
            self.remediation_attempts+=1
            independently_correct=correct and focused is True and not self.assisted and evidence!="repeated_item"
            self.remediation_streak=self.remediation_streak+1 if independently_correct else 0
            if self.remediation_streak>=REMEDIATION_GOAL:
                self.phase="return";self.reason="two_independent_checks_not_mastery"
            elif self.remediation_attempts>=REMEDIATION_LIMIT:
                self.phase="return";self.reason="remediation_budget_unknown"
            else:self.phase="remediation"
        else:
            if not correct and evidence not in ("not_independent","repeated_item"):
                self.phase="offer_help"
            else:self.phase="target"
        out=dict(adaptive_state="graded",correct=correct,message="答對了！" if correct else "這次還不對，可以再確認觀念。",
                 question_uid=uid,evidence=evidence,can_choose_help=self.phase=="offer_help",phase=self.phase,adaptive_progress=self.progress())
        self.receipts[request_id]=(uid,compact,out);self.last_result=out
        return out

    def dump(self):
        return dict(version="chapter1-session-v1",mode=self.mode,ordinary_target=self.ordinary_target,seed=self.seed,
                    available=sorted(self.available),preflight=dict(formats=self.formats,strata=self.strata),book=self.book.export(),serial=self.serial,
                    target=self.target,phase=self.phase,paused=self.paused,assisted=self.assisted,
                    seen=sorted(self.seen),receipts=self.receipts,reason=self.reason,weak=self.weak,
                    diag_attempts=self.diag_attempts,last_result=self.last_result,
                    remediation_streak=self.remediation_streak,remediation_attempts=self.remediation_attempts,
                    current_uid=self.current["question_uid"] if self.current else None,
                    current_seed=self.current_seed,choice=asdict(self.choice) if self.choice else None,
                    current_signature=fingerprint(self.current) if self.current else None,
                    issued_operations=sorted(self.planner.issued_operations),visited_skills=sorted(self.planner.visited_skills),
                    diagnostic_seen=sorted(self.planner.diagnostic_seen),diag_count=self.planner.diag_count,
                    gaps=[dict(g) for g in self.gaps])
    @classmethod
    def restore(cls,graph,available,blob,loader=dispatch,cross_links=()):
        if blob.get("version")!="chapter1-session-v1":raise ValueError("state version")
        if set(blob["available"])!=set(available):raise ValueError("available registry changed; no silent stale restore")
        s=cls(graph,available,EvidenceBook.restore(blob["book"]),blob["mode"],blob["ordinary_target"],loader,blob["seed"],blob.get("preflight"),cross_links)
        s.gaps=[dict(g) for g in blob.get("gaps",[])] # absent in pre-V0.7 state
        for key in ("serial","target","phase","paused","assisted","reason","weak","last_result","current_seed"):
            setattr(s,key,blob[key])
        s.remediation_streak=blob.get("remediation_streak",0);s.remediation_attempts=blob.get("remediation_attempts",0)
        s.seen=set(blob["seen"])
        s.receipts={k:tuple(v) for k,v in blob["receipts"].items()}
        s.diag_attempts=[tuple(x) for x in blob["diag_attempts"]]
        s.planner.issued_operations=set(blob["issued_operations"])
        s.planner.visited_skills=set(blob["visited_skills"])
        s.planner.diagnostic_seen={tuple(x) for x in blob["diagnostic_seen"]}
        s.planner.diag_count=blob["diag_count"]
        if blob["choice"]:
            ch=dict(blob["choice"]);ch["fields"]=tuple(ch["fields"]);s.choice=Choice(**ch)
        if blob["current_uid"]:
            if not s.choice or s.current_seed is None:raise ValueError("invalid current state")
            i=graph.items[s.choice.operation];q=s.loader(i,s.current_seed);s._validate(i,q)
            s.current=dict(q,skill_id=i.skill,graded=True,current_level=1,question_uid=blob["current_uid"])
            if fingerprint(s.current)!=blob["current_signature"]:raise ValueError("issued question changed")
        return s

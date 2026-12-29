"""Isolated ordinary-practice navigation. No writes to mastery or student DB.

The graph offers a candidate, not a forced prerequisite. Reuse existing approved
Gencode V3 operations and the shared checker; only a direct sign observation with
the correct magnitude informs BKT. All thresholds are simulation-only.
"""
from fractions import Fraction
from itertools import product
from secrets import randbelow, token_urlsafe
from time import monotonic
from flask import abort, session, request, url_for
from research.adaptive_kg_pilot.bkt_reference import Parameters, posterior, information_gain
from research.adaptive_kg_pilot.session_policy import EDGES, TARGET
from core.practice_student_payload import student_question_payload
from core.gencode.registered_operation_dispatch import dispatch_registered_operation
from core.checkers.multi_part_answer_checker import check_multi_part_answer

SIGN = "mathb.kc.integer.sign"
SKILL = "jh_數學1上_PositiveAndNegativeNumbers"
DOMAIN = "junior_high.kangxuan_11_numbers"
TARGET_OPS = frozenset("junior_kx_12_src"+n for n in ("05","06","07","08","35"))
# Existing registered types, no new generators. Observe only directly given
# signed quantities; exclude remaining fields from KC attribution.
REUSE = (
    ("junior_kx_11_src04","junior_high_math_jh_1_up_1-1_example_001_004",("part_1",),"direction"),
    ("junior_kx_11_src05","junior_high_math_jh_1_up_1-1_in_class_practice_004_005",("part_1",),"financial"),
    ("junior_kx_wb_1up_11_b01","kx115-wb-1up-1-1-section_basic-001",("part_1","part_2"),"positive_negative_context"),
)
# Safety-first provisional grid, shared with preregistered synthetic priors.
GRID = tuple(Parameters(l,g,s,.15) for l,g,s in product((.2,.5,.8),(.05,.2,.35),(.05,.1,.2)))

def _eligible():
    return any(e["from_kc_id"]==SIGN and e["to_kc_id"]==TARGET and
               e["relation_type"]=="soft_prerequisite" and e["strategy_scope"]=="all"
               for e in EDGES)

def target_component(op):
    from core.domain.promoted.junior_kangxuan_12_integer_add_subtract.domain import anchor
    return anchor(int(op[-2:])) if op in TARGET_OPS else None

def page_token():
    from core.adaptive_pilot_runtime import enabled
    if not enabled(): return None
    session.setdefault("pilot_navigation_csrf",token_urlsafe(32))
    return session["pilot_navigation_csrf"]

def enter():
    from core.adaptive_pilot_runtime import enabled, _states, LOCK, SKILL as TARGET_SKILL, _response
    from core.session import get_current
    from core.junior_kangxuan_11_runtime import _approved_runtime
    from flask_login import current_user
    from secrets import compare_digest
    if not enabled(): abort(404)
    expected=session.get("pilot_navigation_csrf","")
    if not expected or not compare_digest(expected,request.headers.get("X-Adaptive-Navigation","")): abort(403)
    data=request.get_json(silent=True) or {}
    q=get_current() or {}
    op=q.get("problem_type_id")
    if q.get("question_uid") != data.get("question_uid") or q.get("skill_id",q.get("skill"))!=TARGET_SKILL or not target_component(op):
        abort(409)
    if q.get("chapter_review_run_id") or q.get("chapter_assessment") or q.get("practice_stage_review"):
        abort(409)
    if not _eligible() or not _approved_runtime(): abort(409)
    with LOCK:
        prior=session.get("adaptive_pilot_token","")
        _states().pop(prior,None)
        token=token_urlsafe(32)
        return_url=url_for("practice.practice",skill_id=TARGET_SKILL,navigation_return="1",component_id=target_component(op))
        nav=Navigator(return_url)
        nav.target_component=target_component(op)
        nav.target_operation=op
        nav.original_stem=q.get("question_text") or q.get("new_question_text") or ""
        nav.target_stage=q.get("practice_stage")
        nav.target_mastery=q.get("mastery_problem_type_id")
        _states()[token]={"owner":str(current_user.get_id()),"at":monotonic(),"navigation":nav,"return_consumed":False}
        session["adaptive_pilot_token"]=token
    return _response(url=url_for("practice.practice",skill_id=SKILL,adaptive_kg_pilot="1",navigation="1"))

def return_question(skill):
    from core.adaptive_pilot_runtime import enabled, _lookup, LOCK, SKILL as TARGET_SKILL
    from core.junior_kangxuan_11_runtime import card_catalog, variant
    if not enabled() or skill!=TARGET_SKILL:abort(404)
    with LOCK:
        e=_lookup()
        if not e or not e.get("navigation") or e["return_consumed"]:abort(409)
        n=e["navigation"]
        # Bind strictly to the original server-side target, not the URL.
        if request.args.get("component_id")!=n.target_component:abort(409)
        slot=card_catalog(skill).get(n.target_component)
        if not slot or slot.get("skill_id")!=skill or slot.get("operation")!=n.target_operation or not slot.get("graded"):abort(409)
        for _ in range(20):
            q=variant(slot,randbelow(10**9))
            if (q.get("question_text") or q.get("new_question_text") or "")!=n.original_stem:break
        else:abort(409)
        if q.get("problem_type_id")!=n.target_operation:abort(409)
        if n.target_stage:q["practice_stage"]=n.target_stage
        if n.target_mastery:q["mastery_problem_type_id"]=n.target_mastery
        e["return_consumed"]=True
        n.phase="done"
        n.current=None
        return q

def navigation_return_url():
    from core.adaptive_pilot_runtime import _lookup
    e=_lookup()
    return e["navigation"].return_url if e and e.get("navigation") else None

def is_navigation():
    from core.adaptive_pilot_runtime import _lookup
    e=_lookup()
    return bool(e and e.get("navigation"))

def _value(v):
    try: return Fraction(str(v).replace("−","-").strip())
    except (ValueError,ZeroDivisionError,TypeError): return None

def sign_observation(answer, canonical, fields):
    """Only direct values with correct magnitude; ambiguous arithmetic is unknown."""
    observed=[]
    for field in fields:
        a,c=_value(answer.get(field)),_value(canonical[field])
        if a is None or c is None or abs(a)!=abs(c) or not c:
            return None
        observed.append(a==c)
    return all(observed)

class Navigator:
    def __init__(self,return_url):
        self.return_url=return_url
        self.probs=[p.initial for p in GRID]
        self.nominal=.5
        self.used=set()
        self.observed=[]
        self.events=[]
        self.receipts={}
        self.current=None
        self.phase="diagnosis"
        self.paused=False
        self.hinted=False
        self.candidate=False
        self.seed=randbelow(10**8)
        self.serial=0
        self.seen_stems=set()
        self.verification=None
    def _issue(self):
        allowed=[r for r in REUSE if r[0] not in self.used]
        if self.phase=="verification":
            # A fresh existing operation, after an explanation. Not mastery.
            allowed=list(REUSE)
        if not allowed:
            self.phase="offer"
            return None
        # Same response format/competency => same IG. Stable tie by operation ID.
        chosen=sorted(allowed,key=lambda r:(-information_gain(self.nominal,Parameters(.5,.2,.1,.15)),r[0]))[0]
        op,component,fields,representation=chosen
        for i in range(20):
            issued_seed=self.seed+self.serial*1009+i
            _,q=dispatch_registered_operation(DOMAIN,op,seed=issued_seed)
            if q["question_text"] not in self.seen_stems:break
        else:raise ValueError("no fresh diagnostic variant")
        self.seen_stems.add(q["question_text"])
        self.issued_seed=issued_seed
        if q.get("component_id")!=component or q.get("problem_type_id")!=op or q.get("answer_contract",{}).get("checker")!="multi_part_answer_checker" or not set(fields)<=set(q["answer"]):
            raise ValueError("reuse identity/contract mismatch")
        self.serial+=1
        self.used.add(op)
        self.hinted=False
        self.current=dict(q,skill_id=SKILL,question_uid="nav-"+token_urlsafe(18),current_level=1,graded=True)
        self.fields=fields
        self.representation=representation
        return self.current
    def _state(self):
        if self.paused:
            return dict(pilot_state="paused",message="已暫停，準備好再繼續。")
        if self.phase=="offer":
            return dict(pilot_state="nav_offer",can_support=self.candidate,
                        message="正負數觀念可能需要補強。" if self.candidate else "還不能確定是哪個觀念卡住。可以回整數加法繼續練習。",
                        return_url=self.return_url)
        if self.phase=="done":
            message="已練習正負數，可以回原本的整數加法。"
            if self.verification is False: message="這個觀念還需要練習。你可以回原本的整數加法，不會被強制留在這裡。"
            return dict(pilot_state="nav_done",message=message,return_url=self.return_url)
        return dict(pilot_state="ready")
    def act(self,data):
        action=data.get("action")
        if action=="next":
            if self.paused or self.phase in ("offer","done"):return self._state()
            q=self.current or self._issue()
            if q is None:return self._state()
            return dict(student_question_payload(q),pilot_phase=self.phase)
        if action in ("pause","resume"):
            self.paused=action=="pause"
            if self.paused:self.hinted=True # no independent evidence after interruption
            return self._state()
        if action=="hint":
            if not self.current or self.paused or data.get("question_uid")!=self.current["question_uid"]:abort(409)
            self.hinted=True
            return dict(message="先看題目說哪個方向或數量記正，再判斷相反方向應記什麼符號。")
        if action=="offer":
            if self.phase!="offer" or self.paused or type(data.get("accept")) is not bool:abort(409)
            if data["accept"] and self.candidate:
                self.phase="verification"
                return dict(pilot_state="ready",guidance="以向東為正，向西就記負；水面下方記負。先判斷方向，再寫數值。接著試一題新題。")
            self.phase="done"
            return self._state()
        if action!="submit":abort(400)
        rid,uid,answer=data.get("request_id"),data.get("question_uid"),data.get("answer")
        if not isinstance(rid,str) or not 1<=len(rid)<=100 or not isinstance(uid,str) or not isinstance(answer,dict):abort(400)
        if rid in self.receipts:
            old_uid,old_ans,out=self.receipts[rid]
            if (uid,answer)!=(old_uid,old_ans):abort(409)
            return out
        if self.paused or not self.current or uid!=self.current["question_uid"]:return dict(pilot_state="stale",message="題目已更新。")
        q=self.current
        if set(answer)!=set(q["answer"]) or any(not isinstance(v,str) or not v.strip() or len(v)>80 for v in answer.values()):
            return dict(pilot_state="incomplete",message="請完成每一小題。")
        if any(_value(v) is None for v in answer.values()):
            return dict(pilot_state="incomplete",message="請輸入有效數值。")
        verdict=check_multi_part_answer(answer,q["answer"],answer_contract=q["answer_contract"],payload=q)
        correct=bool(verdict["overall_correct"])
        obs=None if self.hinted else sign_observation(answer,q["answer"],self.fields)
        if self.phase=="diagnosis" and obs is not None:
            self.nominal=posterior(self.nominal,obs,Parameters(.5,.2,.1,.15))
            self.probs=[posterior(p,obs,par) for p,par in zip(self.probs,GRID)]
            self.observed.append((self.representation,obs))
        self.events.append(dict(operation=q["problem_type_id"],representation=self.representation,observed=obs,phase=self.phase,seed=self.issued_seed))
        if self.phase=="verification":
            self.verification=obs
            self.phase="done"
        elif len(self.used)>=3:
            self.candidate=len({r for r,c in self.observed if c is False})>=2 and max(self.probs)<=.20
            self.phase="offer"
        self.current=None
        out=dict(pilot_state="graded",correct=correct,question_uid=uid,
                 message="答對了！" if correct else "這次還不對。先確認方向和正負號，再繼續。")
        self.receipts[rid]=(uid,answer,out)
        return out

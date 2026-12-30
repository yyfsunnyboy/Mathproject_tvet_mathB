"""Opt-in Chapter 1 adaptive runtime (isolated rollout gate).

Existing Gencode catalog and checker remain the authority. Separate additive
student ledger; only server-issued question IDs can be submitted.
"""
from hashlib import sha256
from secrets import token_urlsafe,compare_digest,randbelow
from threading import RLock
from pathlib import Path
import json
from flask import current_app,session,request,abort,jsonify,url_for,redirect
from flask_login import current_user
from models import db,SkillInfo,SkillCurriculum,AdaptiveChapter1State
from research.adaptive_kg_pilot.chapter1_policy import Graph,EvidenceBook
from research.adaptive_kg_pilot.chapter1_session import ChapterSession,fingerprint

SCOPE=("junior_high","數學1上","1 整數的運算")
SHELL="jh_數學1上_IntegerAdditionOperation"
LOCK=RLock()
DIR=Path(__file__).resolve().parents[1]/"research"/"adaptive_kg_pilot"
def _text_bytes(path):
    return path.read_bytes().replace(b"\r\n",b"\n")
def _version():
    return sha256(b"".join(_text_bytes(DIR/n) for n in ("chapter1_item_map_candidates.jsonl","chapter1_kc_candidates.jsonl","chapter1_edge_candidates.jsonl"))).hexdigest()
def release_ready():
    root=DIR.parents[1]
    try:
        manifest=json.loads((root/"configs"/"adaptive_chapter1_release.json").read_text(encoding="utf8"))
        if manifest.get("status")!="approved_opt_in" or manifest.get("graph_sha256")!=_version():return False
        registry=sha256(_text_bytes(root/"configs"/"gencode_promoted_capabilities.json")).hexdigest()
        if manifest.get("registry_sha256")!=registry:return False
        for path,expected in manifest.get("verified_files",{}).items():
            f=(root/path).resolve()
            if not f.is_relative_to(root) or not f.is_file() or sha256(_text_bytes(f)).hexdigest()!=expected:return False
        return manifest.get("verified_operations")==207 and manifest.get("verified_skills")==14 and bool(manifest.get("verified_files"))
    except (OSError,ValueError,TypeError):return False

def enabled(*scope):
    from core.adaptive_pilot_runtime import enabled as pilot_enabled
    if current_app.config.get("ADAPTIVE_CHAPTER1_ENABLED") is not True or (scope and tuple(scope)!=SCOPE):return False
    if current_app.testing:return pilot_enabled()
    return bool(current_app.config.get("MATHPROJECT_ENV")=="production"
        and current_user.is_authenticated
        and (current_user.is_admin or (
            getattr(current_user,"role",None)=="student"
            and getattr(current_user,"curriculum_code",None)=="junior_high"))
        and getattr(current_user,"is_active",True) and not session.get("guest_demo")
        and release_ready())
def scoped_skill(skill):
    return skill in Graph.load().by_skill
def _bound_catalog():
    from core.junior_kangxuan_11_runtime import card_catalog,variant
    g=Graph.load()
    slots={}
    for skill,items in g.by_skill.items():
        s=db.session.get(SkillInfo,skill)
        binding=SkillCurriculum.query.filter_by(skill_id=skill,curriculum=SCOPE[0],volume=SCOPE[1],chapter=SCOPE[2]).first()
        if not s or not s.is_active or not binding:continue
        catalog=card_catalog(skill)
        for i in items:
            c=catalog.get(i.component)
            if c and c.get("skill_id")==skill and c.get("operation")==i.operation and c.get("graded"):slots[i.operation]=c
    def loader(item,seed):
        c=slots.get(item.operation)
        if not c or c.get("source_anchor_id")!=item.component:raise ValueError("source slot not verified")
        return variant(c,seed)
    return g,slots,loader
def _row(create=False):
    row=db.session.get(AdaptiveChapter1State,int(current_user.id))
    version=_version()
    if row is None and create:
        row=AdaptiveChapter1State(user_id=int(current_user.id),graph_version=version,book_json="{}",runs_json="{}")
        db.session.add(row)
    if row and row.graph_version!=version:abort(409)
    return row
def _response(**data):
    r=jsonify(data);r.headers["Cache-Control"]="no-store";return r
def _commit(row,book,runs):
    row.book_json=json.dumps(book,ensure_ascii=False,separators=(",",":"))
    row.runs_json=json.dumps(runs,ensure_ascii=False,separators=(",",":"))
    try:db.session.commit()
    except Exception:
        db.session.rollback()
        raise
def page_token(skill):
    if not enabled() or not scoped_skill(skill):return None
    session.setdefault("chapter1_csrf",token_urlsafe(32))
    return session["chapter1_csrf"]
def _mint(mode,entry):
    token=token_urlsafe(32)
    entry["token_hash"]=sha256(token.encode()).hexdigest()
    session["chapter1_"+mode+"_token"]=token
    return token
def _read(mode,row):
    if mode not in ("chapter","ordinary") or not row:abort(404)
    token=session.get("chapter1_"+mode+"_token","")
    runs=json.loads(row.runs_json)
    e=runs.get(mode)
    if not token or not e or not compare_digest(sha256(token.encode()).hexdigest(),e.get("token_hash","")):abort(403)
    return token,runs,e
def token_for_page(mode):
    if not enabled():abort(404)
    token,_,e=_read(mode,_row())
    return token,e.get("return_url")
def _start(mode,current=None,known_weak=None):
    if not enabled():abort(404)
    with LOCK:
        g,slots,loader=_bound_catalog()
        # Missing questions are coverage gaps, not a reason to stop: only the
        # approved slots are ever issued. Nothing available at all stays closed.
        if mode=="ordinary" and (current.get("chapter_review_run_id") or current.get("chapter_assessment") or current.get("practice_stage_review")):abort(409)
        if mode=="ordinary" and current.get("problem_type_id") not in slots:
            current_app.logger.info("[adaptive chapter1] start point gap kind=target_not_mapped")
            return None # current Skill is the start point; no state, no error
        if not slots:abort(409)
        if len(slots)<len(g.items):
            current_app.logger.info("[adaptive chapter1] coverage gap: %d of %d operations unavailable",len(g.items)-len(slots),len(g.items))
        row=_row(create=True);runs=json.loads(row.runs_json);book=EvidenceBook.restore(json.loads(row.book_json))
        if mode=="chapter" and runs.get(mode) and runs[mode]["state"].get("phase") not in ("done","paused_budget") and set(runs[mode]["state"]["available"])==set(slots):
            e=runs[mode]
        else: # availability changed: begin a fresh run (book evidence is kept), never dead-lock
            if mode=="ordinary":
                op=current.get("problem_type_id")
                i=g.items[op]
                if current.get("skill_id",current.get("skill"))!=i.skill or current.get("component_id",current.get("source_anchor_id"))!=i.component:abort(409)
            else:op=None
            state=ChapterSession(g,set(slots),book,mode,op,loader)
            if current:
                if known_weak is None:return None
                # The accepted offer is for one previously observed weak KC.
                # Do not launch an exploratory diagnostic or guess a route.
                state.weak=known_weak;state.phase="remediation"
                state.seen.add(fingerprint(current))
                e=dict(state=state.dump(),return_op=op,return_stage=current.get("practice_stage"),
                       return_mastery=current.get("mastery_problem_type_id"),return_signature=fingerprint(current),return_consumed=False,
                       return_url=url_for("practice.practice",skill_id=g.items[op].skill,chapter1_return="1",component_id=g.items[op].component))
            else:e=dict(state=state.dump(),return_url=url_for("dashboard",view="curriculum",curriculum=SCOPE[0],volume=SCOPE[1],chapter=SCOPE[2]))
            runs[mode]=e
        _mint(mode,e);_commit(row,book.export(),runs)
        return url_for("practice.practice",skill_id=SHELL,adaptive_chapter1=mode)
def chapter_entry():
    if not enabled(*(request.args.get(k,"") for k in ("curriculum","volume","chapter"))):abort(404)
    return redirect(_start("chapter"))
def ordinary_entry():
    from core.session import get_current
    if not enabled():abort(404)
    nonce=session.get("chapter1_csrf","")
    if not nonce or not compare_digest(nonce,request.headers.get("X-Adaptive-Navigation","")):abort(403)
    data=request.get_json(silent=True) or {};q=get_current() or {}
    if not isinstance(data,dict) or not q or data.get("question_uid")!=q.get("question_uid"):abort(409)
    offer=session.pop("chapter1_nav_offer",None)
    g,slots,_=_bound_catalog()
    item=g.items.get(q.get("problem_type_id"))
    if not item or item.operation not in slots:
        return _response(url=None,start_point=dict(here=True,gap_kind="target_not_mapped",judged=False,mastery_claim=False))
    if not offer or offer.get("uid")!=q.get("question_uid"):
        return _response(url=None,start_point=dict(here=True,gap_kind="unjudged",judged=False,mastery_claim=False))
    row=_row()
    book=EvidenceBook.restore(json.loads(row.book_json)) if row else EvidenceBook()
    known=_known_weak_prerequisite(g,item,set(offer["shared"]),book,slots)
    if not known or known!=offer.get("kc"):
        return _response(url=None,start_point=dict(here=True,gap_kind="unjudged",judged=False,mastery_claim=False))
    url=_start("ordinary",q,known_weak=known)
    if url is None:
        return _response(url=None,start_point=dict(here=True,gap_kind="target_not_mapped",judged=False,mastery_claim=False))
    return _response(url=url)
def _restore(e,row,g,slots,loader):
    blob=dict(e["state"],book=json.loads(row.book_json))
    return ChapterSession.restore(g,set(slots),blob,loader)
def tutor_question(uid,mode,token):
    """Bind AI tutoring to the owner's exact adaptive question, never old normal practice."""
    if not enabled() or mode not in ("chapter","ordinary"):abort(404)
    with LOCK:
        row=_row();actual,runs,e=_read(mode,row)
        if not compare_digest(actual,token or ""):abort(403)
        g,slots,loader=_bound_catalog()
        try:
            s=_restore(e,row,g,slots,loader)
            if s.current:
                if s.paused or s.current["question_uid"]!=uid:abort(409)
                s.assisted=True
                e["state"]=s.dump();_commit(row,s.book.export(),runs)
                return dict(s.current)
            if not s.last_result or s.last_result.get("question_uid")!=uid or not s.choice:abort(409)
            i=g.items[s.choice.operation]
            q=loader(i,s.current_seed);s._validate(i,q)
            return dict(q,skill_id=i.skill,question_uid=uid)
        except (ValueError,KeyError,TypeError,LookupError):abort(409)

def event():
    if not enabled():abort(404)
    mode=request.args.get("mode","")
    data=request.get_json(silent=True)
    if not isinstance(data,dict):abort(400)
    with LOCK:
        row=_row();token,runs,e=_read(mode,row)
        if not compare_digest(token,request.headers.get("X-Adaptive-Pilot","")):abort(403)
        g,slots,loader=_bound_catalog()
        try:
            s=_restore(e,row,g,slots,loader)
            known_gaps=len(s.gaps)
            action=data.get("action")
            if action=="next":out=s.next()
            elif action=="submit":out=s.submit(data.get("question_uid"),data.get("request_id"),data.get("answer"))
            elif action=="hint":out={"message":s.hint(data.get("question_uid")),"adaptive_progress":s.progress()}
            elif action=="offer":out=s.choose(data.get("accept"))
            elif action=="pause":s.pause();out=s._status()
            elif action=="resume":s.resume();out=s._status()
            elif action=="return":out=s.exit_diagnosis()
            else:abort(400)
        except (ValueError,KeyError,LookupError,TypeError):
            current_app.logger.warning("[adaptive chapter1] invalid or expired state",exc_info=True)
            abort(409)
        for gap in s.gaps[known_gaps:]: # aggregate-able, no student identifier
            current_app.logger.info("[adaptive chapter1] start point gap kind=%s reason=%s",gap.get("kind"),gap.get("reason"))
        e["state"]=s.dump();_commit(row,s.book.export(),runs)
        out=dict(out)
        if out.get("adaptive_progress"):
            progress=dict(out["adaptive_progress"])
            skill=db.session.get(SkillInfo,progress["original_skill"]) if progress.get("original_skill") else None
            progress["original_skill_name"]=skill.skill_ch_name if skill else ""
            out["adaptive_progress"]=progress
        if out.get("adaptive_state"):out["return_url"]=e["return_url"]
        return _response(**out)
def return_question(skill):
    if not enabled():abort(404)
    with LOCK:
        row=_row();_,runs,e=_read("ordinary",row)
        if e.get("return_consumed"):abort(409)
        g,slots,loader=_bound_catalog();i=g.items.get(e.get("return_op"))
        if not i or i.skill!=skill or i.component!=request.args.get("component_id") or i.operation not in slots:abort(409)
        for _ in range(30):
            q=loader(i,randbelow(10**9));q=dict(q,skill_id=i.skill)
            if fingerprint(q)!=e["return_signature"]:break
        else:abort(409)
        if e.get("return_stage"):q["practice_stage"]=e["return_stage"]
        if e.get("return_mastery"):q["mastery_problem_type_id"]=e["return_mastery"]
        e["return_consumed"]=True;e["state"]["phase"]="ordinary_return";e["state"]["current_uid"]=None
        _commit(row,json.loads(row.book_json),runs)
        return q

def _known_weak_prerequisite(graph,item,shared,book,available):
    from research.adaptive_kg_pilot.chapter1_session import actual_stratum
    # Require previous independently attributable evidence for one relevant
    # prerequisite. A graph relation or three wrong target answers alone is
    # not evidence that a particular prerequisite is actually weak.
    if len(shared)!=1 or item.unique_goal_kc() not in shared or book is None:return None
    stratum=actual_stratum(item,next(iter(shared)))
    weak=[]
    for k in graph.candidates(shared):
        if book.status(k,stratum)!="candidate_weak":continue
        if any(i.operation in available and i.operation!=item.operation
               and actual_stratum(i,k)==stratum for i in graph.direct.get(k,())):
            weak.append(k)
    return weak[0] if len(weak)==1 else None

def ordinary_navigation_offer(graph,item,current,verdict,*,independent,complete,book=None):
    """A small session-local UX trigger; never a mastery or prerequisite diagnosis."""
    if not complete or type(verdict.get("correct")) is not bool:
        return None
    if any(verdict.get(k) for k in ("system_error","invalid_input","state_lost","stale_question","duplicate_submission")):
        return None
    key="chapter1_nav_recent"
    session.pop("chapter1_nav_offer",None)
    if verdict["correct"]:
        session.pop(key,None)
        return None
    if not independent:return None
    old=session.get(key,{})
    kcs=set(item.kcs)
    if old.get("skill")==item.skill:
        common=kcs & set(old.get("kcs",[]))
    else:
        common=set()
    recent=list(old.get("signatures",[])) if common else []
    uid=current.get("question_uid")
    sig=fingerprint(current)
    if sig in recent:return None
    recent=(recent+[sig])[-3:]
    shared=common or kcs
    session[key]=dict(skill=item.skill,kcs=sorted(shared),signatures=recent)
    if len(recent)<3:return None
    # Reset on an offer to avoid repeated pop-ups when the student declines.
    session.pop(key,None)
    if book is None or len(shared)!=1:return None
    _,available,_=_bound_catalog()
    known=_known_weak_prerequisite(graph,item,shared,book,available)
    if not known:return None # insufficient evidence, remain in the original skill
    session["chapter1_nav_offer"]=dict(uid=uid,kc=known,shared=sorted(shared))
    return dict(kind="remediate",question_uid=uid,focus=graph.nodes[next(iter(shared))]["name"],
                candidate=graph.nodes[known]["name"])

def record_ordinary_observation(current,answer,verdict,*,assisted,handwriting):
    """Add independent ordinary-practice evidence only after normal commit.

    Students who never opt in have no separate adaptive ledger. Failure here
    never rolls back or rewrites normal grading/progress.
    """
    if not enabled() or not isinstance(current,dict):return
    if current.get("chapter_review_run_id") or current.get("chapter_assessment") or current.get("practice_stage_review"):return
    from research.adaptive_kg_pilot.chapter1_session import answer_complete,focused_observation,actual_format,actual_stratum
    g=Graph.load();item=g.items.get(current.get("problem_type_id"))
    if not item or item.skill!=current.get("skill_id",current.get("skill")) or item.component!=current.get("component_id",current.get("source_anchor_id")):return
    uid=current.get("question_uid")
    if not uid or verdict.get("duplicate_submission") or verdict.get("status","") not in ("","correct","incorrect") or type(verdict.get("correct")) is not bool:return
    a=answer_complete(current,answer)
    if a is None:return
    with LOCK:
        row=_row()
        book=EvidenceBook.restore(json.loads(row.book_json)) if row else None
        offer=ordinary_navigation_offer(g,item,current,verdict,independent=not (assisted or handwriting),complete=True,book=book)
        if not row:return offer
        # No client-provided KC or result. Multi-KC regular question has no
        # preselected independently attributable field, so retain joint only.
        from research.adaptive_kg_pilot.chapter1_policy import Choice
        k=item.unique_goal_kc()
        focus=Choice(item.operation,k,"ordinary direct objective","target",item.direct_fields(k) if k else ())
        f=focused_observation(current,a,verdict,focus)
        outcome=book.record(event_id=uid,signature=fingerprint(current),operation=item.operation,
            focus=k,fmt=actual_format(current,focus.fields),stratum=actual_stratum(item,k),
            verdict=f if f is not None else verdict["correct"],independent=not (assisted or handwriting),
            complete=True,attribution="direct" if f is not None else "joint")
        if outcome!="duplicate_event":
            _commit(row,book.export(),json.loads(row.runs_json))
        return offer

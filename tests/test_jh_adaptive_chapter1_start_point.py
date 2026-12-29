"""V0.7 start point: no reliable prerequisite / no usable item / unjudged => current
Skill is the start, gap is recorded, nothing errors, nothing is called mastery."""
import json
from urllib.parse import quote
import pytest
from test_jh_adaptive_kg_pilot import student,SKILL,SCOPE  # noqa: F401 (fixture dependency)
from test_jh_adaptive_chapter1_runtime import chapter_student  # noqa: F401
from research.adaptive_kg_pilot.chapter1_policy import Graph,ChapterPlanner,P,gap_kind,resolve_cross_links
from research.adaptive_kg_pilot.chapter1_session import ChapterSession

TARGET="junior_kx_12_src07"
OPS={TARGET,"junior_kx_11_src04","junior_kx_11_src05","junior_kx_wb_1up_11_b01"}
GAP_KINDS={"target_not_mapped","no_verified_prerequisite","no_usable_item","unjudged"}

def _wrong_sign(q):return {k:str(-int(v)) for k,v in q["answer"].items()}

def test_reason_to_gap_mapping_is_fail_closed():
    assert gap_kind("no_eligible_one_hop_edge_unknown")=="no_verified_prerequisite"
    assert gap_kind("no_suitable_reuse_unknown")=="no_usable_item"
    assert gap_kind("unmapped_target_unknown")=="target_not_mapped"
    assert gap_kind("evidence_insufficient_unknown")=="unjudged"
    # not gaps: sufficient evidence, student choice, workload stops, unknown strings
    for r in ("prior_evidence_sufficient_no_detour","student_returned","two_independent_checks_not_mastery",
              "remediation_budget_unknown","session_workload_cap_not_mastery","something_new",None):
        assert gap_kind(r) is None

def _link(item,kc,**kw):
    row=dict(from_kc_id=kc,to_kc_id="x.target",from_curriculum="junior_high",to_curriculum="general_high",
             from_operation=item.operation,relation_type="soft_prerequisite",strategy_scope="all",
             validation_status="validated_content",rights_status="allowed")
    row.update(kw);return row

def test_cross_links_only_validated_with_existing_item():
    g=Graph.load();item=next(i for i in g.items.values() if i.direct_kcs());kc=item.direct_kcs()[0]
    ok=lambda rows,avail=None:resolve_cross_links(rows,("x.target",),items=g.items,available={item.operation} if avail is None else avail)
    assert ok([_link(item,kc)])==({kc},[])
    for bad in (dict(validation_status="candidate"),dict(rights_status="unknown"),dict(relation_type="hard_prerequisite"),
                dict(strategy_scope=["number-line"])):
        usable,gaps=ok([_link(item,kc,**bad)])
        assert not usable and [x["kind"] for x in gaps]==["cross_link_unverified"],bad
    missing=_link(item,kc);missing.pop("from_operation")
    assert ok([missing])[0]==set() and ok([missing])[1][0]["kind"]=="cross_link_unverified"
    # verified link but no existing/available/matching item: a gap, never fabricated
    for row,avail in ((_link(item,kc,from_operation="gh_not_in_registry_op"),None),(_link(item,kc),set()),(_link(item,kc,from_kc_id="other.kc"),None)):
        usable,gaps=ok([row],avail)
        assert not usable and [x["kind"] for x in gaps]==["cross_link_no_usable_item"]
    # other targets and malformed rows are ignored
    assert ok([_link(item,kc,to_kc_id="y"),None,"x",{}])==(set(),[])

def test_cross_link_feeds_planner_but_bad_link_is_recorded_gap():
    g=Graph.load();src=g.items["junior_kx_11_src04"];kc=src.direct_kcs()[0];to=g.items[TARGET].kcs[0]
    good=_link(src,kc,to_kc_id=to)
    s=ChapterSession(g,OPS,mode="ordinary",ordinary_target=TARGET,seed=3,cross_links=[good])
    s.next();assert s.planner.extra_kcs=={kc}
    bad=_link(src,kc,to_kc_id=to,validation_status="candidate")
    s=ChapterSession(g,{TARGET},mode="ordinary",ordinary_target=TARGET,cross_links=[bad])
    out=s.next()
    assert out["adaptive_state"]=="ordinary_return" and s.planner.extra_kcs==set()
    assert {x["kind"] for x in s.gaps}>={"cross_link_unverified"}

def test_no_prerequisite_item_is_start_point_with_recorded_gap_and_return():
    g=Graph.load();target="junior_kx_14_src24"
    s=ChapterSession(g,{target},mode="ordinary",ordinary_target=target)
    out=s.next()
    assert out["adaptive_state"]=="ordinary_return" and out["target_operation"]==target
    assert out["start_point"]["here"] is True and out["start_point"]["gap_kind"] in GAP_KINDS
    assert out["start_point"]["judged"] is False and out["mastery_claim"] is False
    assert out["adaptive_progress"]["start_here"] is True
    assert s.gaps and s.gaps[0]["kind"]==gap_kind(s.reason) and s.gaps[0]["target"]==target
    assert not {"guidance","hint","answer","correct_answer"}&set(out)  # no invented hint; original AI tutor only
    blob=json.loads(json.dumps(s.dump()))
    assert ChapterSession.restore(g,{target},blob)._status()==out
    legacy=dict(blob);legacy.pop("gaps")  # pre-V0.7 saved state still restores
    r=ChapterSession.restore(g,{target},legacy)
    assert r.gaps==[] and r.start_point()["here"] is True
    s.next();assert len(s.gaps)==1  # repeated entry does not duplicate the record

def test_normal_prerequisite_path_is_not_start_point():
    g=Graph.load();s=ChapterSession(g,OPS,mode="ordinary",ordinary_target=TARGET,seed=1)
    p=s.next();assert p["adaptive_progress"]["start_here"] is False and s.gaps==[]
    for n in range(3):
        if n:s.next()
        q=s.current;assert s.submit(q["question_uid"],"d"+str(n),_wrong_sign(q))["evidence"]=="direct"
    assert s.phase=="offer_support" and s.start_point() is None and s.gaps==[]

def test_unjudged_assisted_wrong_answers_start_here_not_weak_not_mastered():
    g=Graph.load()
    s=ChapterSession(g,OPS,mode="ordinary",ordinary_target=TARGET,seed=2)
    for n in range(3):
        s.next();q=s.current;s.hint(q["question_uid"])
        out=s.submit(q["question_uid"],"x"+str(n),{k:str(abs(int(v))+100) for k,v in q["answer"].items()})
        assert out["evidence"]!="direct"
    st=s.next()
    assert st["adaptive_state"]=="ordinary_return" and not s.weak
    assert st["start_point"]["gap_kind"]=="unjudged" and st["mastery_claim"] is False
    assert [x["kind"] for x in s.gaps]==["unjudged"]

def test_incomplete_or_bad_input_and_student_exit_never_create_gap():
    g=Graph.load();s=ChapterSession(g,OPS,mode="ordinary",ordinary_target=TARGET,seed=4)
    q=s.next();uid=q["question_uid"]
    for bad in ({},[],{"part_1":""},"not a dict",None):
        assert s.submit(uid,"bad"+str(id(bad)),bad)["adaptive_state"]=="incomplete"
    assert s.phase=="diagnosis" and s.gaps==[] and s.book.events==[]
    s.pause();assert s.submit(uid,"paused",_wrong_sign(s.current))["adaptive_state"]=="stale";s.resume()
    st=s.exit_diagnosis()
    assert st["start_point"] is None and s.gaps==[]
    assert s.next()["adaptive_state"]=="ordinary_return" and s.start_point() is None and s.gaps==[]

# ---- user-entry (HTTP) -------------------------------------------------------
def _open_original(c,g):
    from core.session import get_current
    page=c.get("/practice/"+quote(SKILL,safe=""));assert page.status_code==200
    with c.session_transaction() as sess:nonce=sess["chapter1_csrf"];uid=int(sess["_user_id"])
    with c:
        q=c.get("/get_next_question",query_string={"skill":SKILL,"mode":"type_rotation"})
        assert q.status_code==200 and q.json["problem_type_id"] in g.items
        original=get_current()
    return original,nonce,uid

def test_student_page_carries_start_here_message(chapter_student):
    app,c,g,slots=chapter_student
    html=c.get("/practice/"+quote(SKILL,safe="")).get_data(as_text=True)
    assert "目前從這裡開始練習" in html and 'id="nav-start"' in html

def test_ordinary_entry_without_verified_slot_starts_here_not_error(chapter_student):
    from models import AdaptiveChapter1State,db
    app,c,g,slots=chapter_student
    original,nonce,uid=_open_original(c,g)
    i=g.items[original["problem_type_id"]];saved=slots[i.skill].pop(i.component)
    hdr={"X-Adaptive-Navigation":nonce};body={"question_uid":original["question_uid"]}
    r=c.post("/adaptive/chapter1/ordinary",json=body,headers=hdr)
    assert r.status_code==200 and r.json["url"] is None
    assert r.json["start_point"]=={"here":True,"gap_kind":"target_not_mapped","judged":False,"mastery_claim":False}
    with app.app_context():
        row=db.session.get(AdaptiveChapter1State,uid)
        assert row is None or "ordinary" not in json.loads(row.runs_json)  # nothing half-created
    assert c.post("/adaptive/chapter1/ordinary",json=body).status_code==403  # guard unchanged
    slots[i.skill][i.component]=saved  # once the item exists, the same question can navigate
    r=c.post("/adaptive/chapter1/ordinary",json=body,headers=hdr)
    assert r.status_code==200 and r.json["url"]

def test_ordinary_http_flow_no_usable_prerequisite_start_here_and_return(chapter_student,monkeypatch):
    from models import AdaptiveChapter1State,db
    app,c,g,slots=chapter_student
    monkeypatch.setattr(ChapterPlanner,"diagnosis",lambda self,target,**kw:(None,"no_suitable_reuse_unknown"))
    original,nonce,uid=_open_original(c,g)
    r=c.post("/adaptive/chapter1/ordinary",json={"question_uid":original["question_uid"]},headers={"X-Adaptive-Navigation":nonce})
    assert r.status_code==200 and c.get(r.json["url"]).status_code==200
    with c.session_transaction() as sess:token=sess["chapter1_ordinary_token"]
    d=c.post("/adaptive/chapter1/event?mode=ordinary",json={"action":"next"},headers={"X-Adaptive-Pilot":token})
    assert d.status_code==200,d.get_data(as_text=True)[:300]
    assert d.json["adaptive_state"]=="ordinary_return"
    assert d.json["start_point"]["here"] is True and d.json["start_point"]["gap_kind"]=="no_usable_item"
    assert original["component_id"] in d.json["return_url"] and not {"answer","guidance","hint"}&set(d.json)
    assert d.json["adaptive_progress"]["start_here"] is True and d.json["adaptive_progress"]["original_skill"]
    with app.app_context():
        gaps=json.loads(db.session.get(AdaptiveChapter1State,uid).runs_json)["ordinary"]["state"]["gaps"]
        assert [x["kind"] for x in gaps]==["no_usable_item"]
        assert "answer" not in json.dumps(gaps)
    assert c.get(d.json["return_url"]).status_code==200
    q2=c.get("/get_next_question",query_string={"skill":SKILL,"component_id":original["component_id"],"chapter1_return":"1"})
    assert q2.status_code==200 and q2.json["problem_type_id"]==original["problem_type_id"] and q2.json["question_uid"]!=original["question_uid"]

def test_chapter_start_survives_missing_questions_and_availability_change(chapter_student,monkeypatch):
    from core import adaptive_chapter_runtime as rt
    app,c,g,slots=chapter_student
    # Release pins are a separate gate (re-pinned at deploy); this test is about availability only.
    monkeypatch.setattr(rt,"release_ready",lambda:True)
    monkeypatch.setitem(app.config,"TESTING",False)  # production rule used to demand 207/207 or 409
    monkeypatch.setitem(app.config,"MATHPROJECT_ENV","production")
    drop=sorted(slots)[-1];dropped=slots.pop(drop)
    r=c.get("/adaptive/chapter1",query_string=SCOPE,follow_redirects=True);assert r.status_code==200
    with c.session_transaction() as sess:token=sess["chapter1_chapter_token"]
    q=c.post("/adaptive/chapter1/event?mode=chapter",json={"action":"next"},headers={"X-Adaptive-Pilot":token})
    assert q.status_code==200 and q.json["question_uid"] and q.json["skill_id"]!=drop and "answer" not in q.json
    slots[drop]=dropped  # availability changed while a run is open: new run, not a 409 dead end
    r=c.get("/adaptive/chapter1",query_string=SCOPE,follow_redirects=True);assert r.status_code==200
    with c.session_transaction() as sess:token=sess["chapter1_chapter_token"]
    assert c.post("/adaptive/chapter1/event?mode=chapter",json={"action":"next"},headers={"X-Adaptive-Pilot":token}).status_code==200
    slots.clear()  # nothing approved at all stays closed
    assert c.get("/adaptive/chapter1",query_string=SCOPE).status_code==409

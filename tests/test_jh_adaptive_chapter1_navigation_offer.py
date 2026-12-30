from types import SimpleNamespace
from flask import Flask,session
from core import adaptive_chapter_runtime as rt

def test_ordinary_offer_three_distinct_wrong_and_not_before(monkeypatch):
    app=Flask(__name__);app.secret_key="test"
    item=SimpleNamespace(skill="s",kcs=("target",),operation="target-op")
    candidate=SimpleNamespace(operation="pre-op")
    graph=SimpleNamespace(candidates=lambda ks:{"pre"},direct={"pre":[candidate]},
        nodes={"target":{"name":"異號加法"},"pre":{"name":"正負數"}})
    monkeypatch.setattr(rt,"fingerprint",lambda q:q["signature"])
    monkeypatch.setattr(rt,"_bound_catalog",lambda:(graph,{"pre-op":{}},None))
    def grade(sig,correct=False,independent=True,complete=True,**extra):
        return rt.ordinary_navigation_offer(graph,item,{"question_uid":sig,"signature":sig},
            dict(correct=correct,**extra),independent=independent,complete=complete)
    with app.test_request_context():
        assert grade("1") is None
        assert grade("1") is None
        assert grade("2",independent=False) is None
        assert grade("2",complete=False) is None
        assert grade("2",system_error=True) is None
        assert grade("2",duplicate_submission=True) is None
        assert grade("2") is None
        assert grade("3")==dict(kind="diagnose",question_uid="3",focus="異號加法",candidate="正負數")
        assert grade("4") is None
        assert grade("5",correct=True) is None
        assert grade("6") is None and grade("7") is None
        monkeypatch.setattr(rt,"_bound_catalog",lambda:(graph,{},None))
        assert grade("8")==dict(kind="start_here",question_uid="8")
        assert "chapter1_nav_recent" not in session

"""Source-binding regression: only synthetic IDs, synthetic PNG, temporary files."""
from hashlib import sha256
import json

from PIL import Image
import pytest

from agent_domains_candidate.math3a_u04_superposition import binding as b
from agent_domains_candidate.math3a_u04_superposition import checkers, source_contracts as src


def _encode(path,obj):
    raw=json.dumps(obj,ensure_ascii=False).encode()
    path.write_bytes(raw)
    return sha256(raw).hexdigest()


@pytest.fixture()
def snapshot(tmp_path):
    rows=[]
    for i,key in enumerate(src.ORDER,1):
        pin=b.COVERAGE["sources"][key]
        images=[]
        if key in src.FIGURED:
            png=tmp_path/f"synthetic_{i}.png"
            Image.new("RGB",(3,3),(i,0,i)).save(png)
            images.append({"file":png.name,"sha256":sha256(png.read_bytes()).hexdigest()})
        rows.append({"id":i,"source_label":pin["label"],"source_order":i,"anchor_id":f"synthetic_{i}",
                     "source_description":f"{pin['label']} [source_type={pin['source_type']} | dedupe=synthetic]",
                     "problem_text":f"Test-only stem for placeholder #{i}.",
                     "problem_type":pin["source_type"],"linked_example":pin["linked_example"],
                     "skill_id":pin["skill_id"],"images":images})
    obj={k:b.COVERAGE[k] for k in ("curriculum","publisher","volume","chapter","source")}
    obj["rows"]=rows
    path=tmp_path/"test_only_snapshot.json"
    return path,obj,_encode(path,obj)


def test_binder_and_redaction(snapshot):
    path,obj,digest=snapshot
    bind=b.ReviewedBinding(path,expected_sha256=digest)
    assert bind.denominator(src.SKILL_PHASE)=={"basic":2,"advanced":0,"assessment":4}
    assert bind.denominator(src.SKILL_EXTREMA)=={"basic":1,"advanced":6,"assessment":10}
    assert bind.stage_sources(src.SKILL_PHASE,"basic")=={"positive_phase":(1,2),"negative_phase":(3,4)}
    prev=bind.chapter([0]*14)
    assert [q["chapter_position"] for q in prev]==list(range(1,15))
    assert all(not q["runtime_enabled"] for q in prev)
    out=bind.regenerate_chapter_item(prev,11,2)
    assert out[11]["question_text"]!=prev[11]["question_text"]
    assert all(a is c for i,(a,c) in enumerate(zip(out,prev,strict=True)) if i!=11)
    with pytest.raises(ValueError):
        bind.regenerate_chapter_item(prev[::-1],11,2)
    mixed=bind.build_local("ex7",4)
    view=b.student_view(mixed)
    assert not {"answer","reference_solution","tutor_hints"} & view.keys()
    assert view["answer_contract"]["parts"][0]["input_type"]=="select"
    assert len(view["answer_contract"]["parts"][0]["choices"])==4
    assert all("\\" not in c["text"] and "correct" not in c for c in view["answer_contract"]["parts"][0]["choices"])
    assert checkers.grade(mixed,{"choice":"D","xmax":"pi/4","max":"200sqrt(2)"})
    assert not checkers.grade(mixed,{"choice":"D","max":"200sqrt(2)"})
    multi=bind.build_local("a7",2)
    assert b.student_view(multi)["answer_contract"]["answer_type"]=="multi_choice"
    assert checkers.grade(multi,["E","A","B"])
    assert not checkers.grade(multi,["A","B","E","E"])


@pytest.mark.parametrize("field,value",[
    ("source_order",99),("source_label","different"),("skill_id","different"),("linked_example","different"),
    ("id",True),("problem_text",""),("problem_type","different"),
])
def test_binder_rejects_metadata_drift(snapshot,field,value):
    path,obj,_=snapshot
    obj["rows"][0][field]=value
    with pytest.raises(ValueError):
        b.ReviewedBinding(path,expected_sha256=_encode(path,obj))


def test_binder_rejects_snapshot_drift_and_figure_bytes_drift(snapshot):
    path,obj,digest=snapshot
    with pytest.raises(ValueError):
        b.ReviewedBinding(path,expected_sha256="0"*64)
    im=next(row["images"][0] for row in obj["rows"] if row["images"])
    image=path.parent/im["file"]
    image.write_bytes(image.read_bytes()+b"modified")
    with pytest.raises(ValueError):
        b.ReviewedBinding(path,expected_sha256=digest)


def test_binder_rejects_missing_figure_and_extra_rows(snapshot):
    path,obj,_=snapshot
    row=next(row for row in obj["rows"] if row["images"])
    row["images"]=[]
    with pytest.raises(ValueError):
        b.ReviewedBinding(path,expected_sha256=_encode(path,obj))
    obj["rows"].append(obj["rows"][0])
    with pytest.raises(ValueError):
        b.ReviewedBinding(path,expected_sha256=_encode(path,obj))

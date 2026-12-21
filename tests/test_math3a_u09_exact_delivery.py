"""Independent textbook answers + source binding for reviewed Unit 09."""
from hashlib import sha256
import re

import pytest

from core.math3a_u09_candidate_binding import COVERAGE, SNAPSHOT, ReviewedBinding, grade_local

# Independently transcribed from the instructor edition PDF, not from the
# candidate's answers. Each sequence preserves the source response order.
EXPECTED = {
  "ex1": ["-3"], "ex2": ["19", "-6"], "ex3": ["25", "45°"], "ex4": ["-5", "6"],
  "ex5": ["1", "-1"], "ex7": ["(3,6)", "3sqrt(5)"], "ex8": ["(6,3)", "(-2,4)"],
  "ex9": ["5", "14"], "ex10": ["288", "4", "12"], "ex11": ["25", "-25", "(3,4)", "(-3,-4)"],
  "ex12": ["125", "25", "5", "10"], "ex13": ["45°,135°"],
  "pr1": ["45°", "135°", "180°"], "pr2": ["10"], "pr3": ["1", "1", "-4"],
  "pr4": ["-10", "135°"], "pr5": ["10", "60°"], "pr6": ["1"], "pr7": ["1,2,3"],
  "pr9": ["(7/2,1/2)", "5sqrt(2)/2"], "pr10": ["(4,4)", "(4,-4)"],
  "pr11": [r"\overrightarrow{0}", "120°"], "pr12": ["25", "2", "-1"], "pr13": ["2", "-2", "(1,-1)", "(-1,1)"],
  "pr14": ["4", "30", "8/5", "6/5"], "pr15": ["1,2,3"],
  "pr16": ["30°,150°"],
  "tf1": ["×"], "tf2": ["○"], "tf3": ["○"], "tf4": ["×"],
  "q1": ["4", "0", "-2"], "q2": ["15", "45°"], "q3": ["0", "sqrt(21)"], "q4": ["1"],
  "q5": ["90°", "(7,4)"], "q6": ["(14/5,28/5)", "(6/5,-3/5)"], "q7": ["90°"],
  "q8": ["20", "-10"], "q9": [r"\pm\frac{1}{\sqrt{10}}"],
  "q10": ["-1", "120°"], "q11": [r"\left(2-k,2\right)", "5"],
  "q12": ["2/3", "1/3", "15/2"], "q13": ["6/5", "8/5", "13"], "q14": ["12", "7", "3/16"],
}


@pytest.fixture(scope="module")
def source_binding():
    if not SNAPSHOT.exists():
        pytest.skip("exact independent Unit09 Stage1 scratch proof required")
    return ReviewedBinding(SNAPSHOT, expected_sha256=COVERAGE["snapshot_sha256"])


def test_exact_proof_and_figure_identities(source_binding):
    assert len(COVERAGE["sources"])==47 and len(COVERAGE["worksheet"])==18
    assert [slot["source_order"] for slot in COVERAGE["worksheet"]]==list(range(30,48))
    assert all(not slot["records_skill_mastery"] for slot in COVERAGE["worksheet"])
    assert set(COVERAGE["manual"])=={2101654,2101669}
    for sid,pin in COVERAGE["sources"].items():
        source=source_binding.row(int(sid))
        assert pin["source_label"]==source["source_label"] and pin["skill"]==source["skill_id"]
        assert pin["stem_sha256"]==sha256(source["problem_text"].encode("utf8")).hexdigest()
        for figure in pin["figure_sha256"]:
            assert sha256(source_binding.figure(int(sid),figure)).hexdigest()==figure
    assert sum(pin["asset_count"] for pin in COVERAGE["sources"].values())==12


@pytest.mark.parametrize("key",list(EXPECTED))
def test_original_against_independent_exact_textbook_values(source_binding,key):
    pin=next(p for p in COVERAGE["sources"].values() if p["builder_key"]==key)
    q=source_binding.build_local(pin["local_key"],0)
    # Degrees may be described explicitly without rewriting original mathematics.
    assert q["source_id"]==pin["id"]
    keyed={part["key"]:submitted for part,submitted in zip(q["answer_contract"]["parts"],EXPECTED[key],strict=True)}
    assert grade_local(q,keyed)[0], (key,keyed,q["question_text"])
    incomplete=dict(keyed)
    incomplete.pop(next(iter(keyed)))
    assert not grade_local(q,incomplete)[0]
    assert not grade_local(q,dict(keyed,unexpected="1"))[0]
    assert q["reference_solution"][-1].startswith("參考答案：")
    if key in {"q9", "q11", "q13", "q14", "ex7"}:
        assert r"\(" in q["reference_solution"][-1]
        assert "sqrt(" not in q["reference_solution"][-1]
        assert "['" not in q["reference_solution"][-1]
    if key=="q9":
        assert all("sqrt(" not in line for line in q["reference_solution"])
        assert r"\frac{" in q["reference_solution"][-1]


def _oracle_from_visible_statement(key,statement):
    statement=statement.splitlines()[-1]
    if key=="tf1":
        sign = 0 if "等於0" in statement else (-1 if "小於0" in statement else 1)
        premise=sum(text in statement for text in ("小於0","大於0","等於0"))
        direction = -1 if "鈍角" in statement else 1 if "銳角" in statement else 0
        assert premise==1 and sum(text in statement for text in ("鈍角","銳角","直角")) == 1
        if direction and "不平行" not in statement:
            # Nonzero alone admits the parallel counterexamples 0° or 180°.
            return False
        return sign==direction
    if key in {"tf2","tf4"}:
        # Read both visible signed vector components, not generator parameters.
        coordinates=[
            tuple(int(num) for num in pair)
            for pair in re.findall(r"\{\s*(-?\d+)\s*,\\?\s*(-?\d+)\s*\}",statement)
        ]
        assert len(coordinates)==2
        (ax,ay),(bx,by)=coordinates
        if key=="tf2":
            assert "垂直" in statement and (ax or ay) and (bx or by)
            return ax*bx+ay*by==0
        assert "正射影為" in statement and (ax or ay)
        return ax*by-ay*bx==0
    p,q=re.search(r"(\d+)\s*\^\s*\{\s*2\s*\}\s*\+\s*(\d+)\s*\^\s*\{\s*2\s*\}",statement).groups()
    a,b=re.search(r"(\d+)x\s*\+\s*(\d+)y",statement).groups()
    p,q,a,b=map(int,(p,q,a,b))
    # Maximizing the quotient puts (x,y) along (a,b); its minimum is
    # zero along (-b,a). These explicit witnesses decide each inequality.
    assert a or b
    if r"\ge" in statement:
        return p*p+q*q >= a*a+b*b
    assert r"\le" in statement
    return p*p+q*q <= 0


@pytest.mark.parametrize("key",("tf1","tf2","tf3","tf4"))
def test_every_true_false_variant_against_visible_stem_not_rubric(source_binding,key):
    pin=next(p for p in COVERAGE["sources"].values() if p["builder_key"]==key)
    seen=set()
    for seed in range(40):
        q=source_binding.build_local(pin["local_key"],seed)
        truth=_oracle_from_visible_statement(key,q["question_text"])
        seen.add(truth)
        assert grade_local(q,"○" if truth else "×")[0]
        assert not grade_local(q,"×" if truth else "○")[0]
    assert seen=={False,True}


def test_variant_stems_keep_textbook_math_not_generator_notation(source_binding):
    for pin in COVERAGE["sources"].values():
        if pin["manual"]:
            continue
        sid=pin["local_key"]
        original=source_binding.row(int(sid))["problem_text"]
        assert source_binding.build_local(sid,0)["question_text"]==original
        for seed in range(1, 40):
            q=source_binding.build_local(sid,seed)
            if q.get("fixed_original"):
                assert q["question_text"]==original
                continue
            assert r"\n" not in q["question_text"], (sid,seed)
            assert not re.search(r"[+-]\s*[+-]",q["question_text"]), (sid,seed)
            assert not re.search(r"(?<![0-9A-Za-z])0[xyk]",q["question_text"]), (sid,seed)
    q3=source_binding.build_local("2101684",3)["question_text"]
    assert "\n(1)" in q3 and r"2\vec{a}-\vec{b}" in q3
    assert r"x+2=0" in source_binding.build_local("2101690",3)["question_text"]
    assert r"求 \(y+3\)" in source_binding.build_local("2101689",3)["question_text"]

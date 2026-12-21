"""Independent source answers and structural invariants for 3A U07."""
import pytest

from core.math3a_u07_candidate_binding import COVERAGE, SNAPSHOT, ReviewedBinding, grade_local


# Derived from the original DOCX/PDF, not from runtime expected answers.
_ORACLE = {
    "pr2": ("(10,-1)", "\u662f"), "pr4": ("f(x)=3log(x)",),
    "ex3": (["1","2","4"],), "pr5": (["2","3"],), "pr6": ("f(x)=2^x",),
    "ex4": ("6","1"), "pr7": ("4",), "ex5": ("3",), "pr8": ("5",),
    "ex6": ("a<b<c",), "pr9": ("b<c<a",), "ex7": ("(1,11)","(2,3)"),
    "pr10": ("(-inf,-1) union (1,inf)","(5,6)"), "ex8": ("5","24"), "pr11": ("20",),
    "tf1": ("\u25cb",), "tf2": ("\u25cb",), "tf3": ("\u00d7",), "tf4": ("\u25cb",), "tf5": ("\u25cb",),
    "b1": (["g","h","f","k"],), "b2": (["1","2","4"],), "b3": ("4","9/2"),
    "b4": ("a<b<c",), "b5": ("(-inf,-3) union (1,inf)","(3,5]"), "b6": ("10",),
    "a7": ("2",), "a8": (["1","3","4"],), "a9": ("log_10(2)","10"),
}
_MANUAL = {"ex1", "ex2", "pr1", "pr3"}
_FIXED_FIGURES = {"ex3","pr5","b1","b2","a8","a9"}


def test_exact_source_oracle_and_family_variants():
    if not SNAPSHOT.exists():
        pytest.skip("Local reviewed Stage 1 snapshot not present")
    b = ReviewedBinding(SNAPSHOT, expected_sha256=COVERAGE["snapshot_sha256"])
    sources = {p["builder_key"]:p for p in COVERAGE["sources"].values()}
    assert set(sources) == set(_ORACLE) | _MANUAL
    assert len(COVERAGE["worksheet"]) == 14
    for local,answers in _ORACLE.items():
        pin=sources[local]; sid=pin["id"]
        q=b.build_local(str(sid),0)
        parts=q["answer_contract"]["parts"]
        keys=[part["key"] for part in parts]
        if local == "pr2" and len(keys) == 3:
            answers=("10","-1","\u662f")
        assert len(keys)==len(answers),(local,keys)
        assert grade_local(q,dict(zip(keys,answers)))[0],(local,answers)
        if len(keys)>1:
            assert not grade_local(q,dict(zip(keys[:-1],answers[:-1])))[0],local
        options=set()
        for seed in range(40):
            q=b.build_local(str(sid),seed)
            assert grade_local(q,q["correct_answer"])[0],(local,seed)
            assert not grade_local(q,"not an answer")[0],(local,seed)
            options.add(q["question_text"])
            if local == "ex4":
                import re
                given=re.search(r"\\sqrt\[\]\s*\{\s*([0-9]+)\s*\}",q["question_text"])
                assert given and q["correct_answer"]["p1"]==[given.group(1)], seed

        if local not in _FIXED_FIGURES:
            assert len(options)>=2,local


@pytest.mark.parametrize(("kind","submission","expected","correct"),[
    ("solution_set",r"x<-1\lor x>1","x<-1 or x>1",True),
    ("solution_set",r"\{x\mid 3<x\le 5\}","3<x<=5",True),
    ("solution_set",r"[-\infty,-1)\cup(1,\infty)","x<-1 or x>1",False),
    ("solution_set","(3,5)","3<x<=5",False),
    ("log_function",r"f(x)=-3\log_{\frac{1}{10}}\left(x\right)","3log x",True),
    ("log_function","2log_2(x)","4log_4(x)",True),
    ("log_function","3log((x","3log x",False),
    ("log_function","f(x)=y=3log(x)","3log x",False),
    ("exponential_function",r"\left(\frac{1}{2}\right)^{-x}","2^x",True),
    ("exponential_function","2^x*","2^x",False),
    ("exponential_function","2","2^x",False),
])
def test_mathlive_u07_equivalence_and_malformed_input(kind,submission,expected,correct):
    from core.domain.promoted.math3a_u07_logarithmic_functions.candidates import checkers

    q={"answer_contract":{"parts":[{"key":"value","label":"value","checker":kind}]},
       "answer":{"value":expected}}
    assert checkers.grade_details(q,submission)[0] is correct

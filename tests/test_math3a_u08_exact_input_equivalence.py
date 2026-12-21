"""U08 focused native input equivalence and malformed-answer regressions."""
import pytest


@pytest.mark.parametrize(("kind","actual","expected","verdict"),[
    ("number","5(2+sqrt(2))","10+5sqrt2",True),
    ("number","5(2+sqrt(2))","5sqrt2",False),
    ("number","sqrt(2)*sqrt(8)","4",True),
    ("number","sqrt(12)/sqrt(3)","2",True),
    ("number","sqrt(37)","sqrt(36)",False),
    ("pair","(-2,sqrt(12))",["-2","2sqrt3"],True),
    ("pair","(-2,-sqrt(12))",["-2","2sqrt3"],False),
    ("linear",r"\frac{a}{3}+\frac{b}{3}","a/3+b/3",True),
    ("linear",r"\frac{a+b}{3}","a/3+b/3",True),
    ("linear",r"\frac{\vec b + \vec a}{3}","a/3+b/3",True),
    ("linear","(a+b)/3","a/3+b/3",True),
    ("linear",r"\frac{a-b}{3}","a/3+b/3",False),
    ("linear",r"\frac{ab}{3}","a/3+b/3",False),
    ("linear","2/3","a/3+b/3",False),
    ("ratio",r"\frac{6}{7}:\frac{1}{7}","6/7:1/7",True),
    ("ratio","12:2","6/7:1/7",True),
    ("ratio","1/7:6/7","6/7:1/7",False),
    ("point_set",r"\{(24,-27),(0,-3)\}",[["0","-3"],["24","-27"]],True),
    ("point_set",r"\{(24,-27),(24,-27)\}",[["0","-3"],["24","-27"]],False),
])
def test_exact_inputs(kind,actual,expected,verdict):
    from core.domain.promoted.math3a_u08_plane_vectors.candidates import checkers as q

    compare={"number":q.scalar_equal,"pair":q.pair_equal,"linear":q.linear_expression_equal,
             "point_set":q.point_set_equal,"ratio":q.ratio_equal}[kind]
    assert compare(actual,expected) is verdict

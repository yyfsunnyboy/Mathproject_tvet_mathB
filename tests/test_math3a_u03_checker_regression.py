from math import isclose

from agent_domains_candidate.math3a_u03_angle_formulas.checkers import check_scalar, parse_expr


def test_math3a_u03_accepts_double_angle_identity_and_plain_inputs():
    assert check_scalar(r"2\tan\theta/(1-\tan^2\theta)", r"\tan 2\theta")
    assert check_scalar(r"\frac{2\tan\theta}{1-\tan^{2}\theta}", r"\tan 2\theta")
    assert check_scalar("2*tan(theta)/(1-tan^2(theta))", "tan(2*theta)")
    assert check_scalar(r"\tan(2\theta)", "tan(2theta)")
    assert not check_scalar("tan(theta)", r"\tan 2\theta")
    assert check_scalar(r"\sqrt{2+\sqrt{2}}/2", "sqrt(2+sqrt(2))/2")
    assert check_scalar("0.5", "1/2")
    assert isclose(float(parse_expr("3^2")), 9)


def test_math3a_u03_rejects_unsupported_power_and_symbolic_angle():
    assert not check_scalar("2^(2+3)", "32")
    assert not check_scalar("3^5", "243")
    assert not check_scalar("tan(12theta)", "tan(2theta)")
    assert not check_scalar("1/0", "1")

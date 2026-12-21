"""U06 focused accepted student input and malformed-input regressions."""
import pytest
from agent_domains_candidate.math3a_u06_logarithms.checkers import grade_details


def _check(kind, actual, expected):
    row = {"key": "value", "label": "value", "checker": kind}
    return grade_details({"answer_contract": {"parts": [row]}, "answer": {"value": expected}}, actual)[0]


@pytest.mark.parametrize("entry", ["log(5)/log(3)", r"\frac{\log(5)}{\log(3)}",
                                  r"\frac{\ln 5}{\ln 3}", r"\log_{3}(5)"])
def test_change_of_base_accepts_equivalent_input(entry):
    assert _check("scalar", entry, "log_{3}(5)")


@pytest.mark.parametrize("entry", ["log(3)/log(5)", "log(5)/log(1)",
                                   "log(5)/log(0)", r"\frac{\log(5)}{\log(2)}"])
def test_change_of_base_rejects_wrong_domain_or_value(entry):
    assert not _check("scalar", entry, "log_{3}(5)")


@pytest.mark.parametrize("entry", [r"y=\frac{x}{2}+1", r"y=1+\frac{2x}{4}", r"y=\frac12 x+1",
                                  "y=x/2+1", "x-2y+2=0"])
def test_linear_fraction_accepts_math_keyboard_equivalents(entry):
    assert _check("line", entry, "x-2y+2=0")


@pytest.mark.parametrize("entry", [r"y=\frac{x^2}{2}+1", r"y=\frac{x}{2x}+1",
                                   r"y=\frac{x}{3}+1", r"y=\frac{x}{0}+1"])
def test_linear_fraction_rejects_wrong_or_nonlinear(entry):
    assert not _check("line", entry, "x-2y+2=0")


def test_exact_telescope_and_reciprocal_products():
    assert _check("scalar", r"\log_{2}(3)\log_{3}(2)", "1")
    assert _check("scalar", r"\log_{3}(5)\log_{5}(7)\log_{7}(9)", "2")
    assert not _check("scalar", r"\log_{3}(5)\log_{5}(7)\log_{7}(8)", "2")


# Independently transcribed mathematical answers from the reviewed PDF audit.
_ORACLE = (
    ("3", "-2", "0", "3/2"), ("4", "-1", "1", "5/2"), ("9", "1/3"), ("5", "25"),
    ("2", "-3"), ("0", "-1"), ("-1",), ("1",), ("121",), ("-2",),
    ("1", "1/6"), ("2", "-1/2"), ("2",), ("log_2(3)",), ("log_2(3)",), ("log(2)",),
    ("2",), ("2.8",), ("x-2y+2=0", "5"), ("120+10x=y",),
    ("16", "941", "151"), ("72", "6", "40", "1"),
    ("\u25cb",), ("\u00d7",), ("\u25cb",), ("\u25cb",), ("\u00d7",),
    ("2/3", "-3"), ("49", "1/7"), ("1", "1/2"), ("0",), ("3/2", "3"), ("5/2",),
    ("16/25", "4/5"), ("5622",), ("27",), ("2",), ("log_3(5)",),
)


def test_exact_independent_textbook_oracle_and_variants():
    from core.math3a_u06_candidate_binding import COVERAGE, SNAPSHOT, ReviewedBinding, grade_local

    if not SNAPSHOT.exists():
        pytest.skip("Reviewed local Stage 1 snapshot not present")
    binding = ReviewedBinding(SNAPSHOT, expected_sha256=COVERAGE["snapshot_sha256"])
    ordered = sorted(COVERAGE["sources"].values(), key=lambda pin: pin["source_order"])
    assert len(ordered) == len(_ORACLE) == 38
    for pin, written in zip(ordered, _ORACLE):
        sid = pin["id"]
        canonical = binding.build_local(str(sid), 0)
        keys = [part["key"] for part in canonical["answer_contract"]["parts"]]
        assert len(keys) == len(written), sid
        assert grade_local(canonical, dict(zip(keys, written)))[0], (sid, written)
        if len(keys) > 1:
            assert not grade_local(canonical, dict(zip(keys[:-1], written[:-1])))[0], sid
        distinct = set()
        for seed in range(40):
            question = binding.build_local(str(sid), seed)
            assert grade_local(question, question["answer"])[0], (sid, seed)
            assert not grade_local(question, "not an answer")[0], (sid, seed)
            distinct.add(question["question_text"])
        assert len(distinct) >= 2, sid


def test_fractional_log_operands_are_grouped_in_u06_variants():
    import re
    from core.domain.promoted.math3a_u06_logarithms.candidates import source_contracts as source

    # Original printed vertical fraction is already unambiguous, keep exact stem at seed zero.
    original = source.build("b3", 0)["question_text"]
    assert r"\frac { 2 } { 3 }" in original
    variants = {source.build("b3", seed)["question_text"] for seed in range(1, 16)}
    wanted = r"\log\left(\frac{2}{5}\right)"
    assert any(wanted in stem for stem in variants)
    for key in source.ORDER:
        for seed in range(40):
            q = source.build(key, seed)
            for text in [q["question_text"], *q["reference_solution"]]:
                assert not re.search(r"(?:\\)?log\s*\d+\s*/\s*\d+", text), (key, seed, text)


@pytest.mark.parametrize(("entry", "expected"), [
    ("log_{5}(125/25)", "1"),
    ("log(1000000)", "6"),
    ("log_{2}(2^40)", "40"),
    ("log_{2}(1/(2^30))", "-30"),
    ("log_{3}(3^20*37)-log_{3}(37)", "20"),
    ("ln(49/9)", "2*ln(7)-2*ln(3)"),
])
def test_promoted_log_operands_preserve_exact_classroom_equivalences(entry, expected):
    assert _check("scalar", entry, expected)


@pytest.mark.parametrize("operand", ["37", "1/37", "2^25*37"])
def test_bound_stops_before_trial_division_when_residual_exceeds_policy(monkeypatch, operand):
    from core.domain.promoted.math3a_u06_logarithms.candidates import checkers

    # Small test-only policy: observe refusals using ordinary classroom values.
    monkeypatch.setattr(checkers, "MAX_LOG_FACTOR", 32)
    calls = []
    original = checkers.domain.rational_log_vector

    def spy(value):
        calls.append(value)
        return original(value)

    monkeypatch.setattr(checkers.domain, "rational_log_vector", spy)
    assert _check("scalar", "log_{2}(32)", "5")
    assert _check("scalar", "log_{2}(2^25)", "25")
    assert not _check("scalar", f"ln({operand})", "0")
    assert not _check("scalar", f"log_{{{operand}}}(1)", "0")
    assert calls and all(max(value.numerator, value.denominator) <= 32 for value in calls)

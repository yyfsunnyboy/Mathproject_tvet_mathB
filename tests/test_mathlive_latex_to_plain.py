from __future__ import annotations

from pathlib import Path
import re

from core.gencode.runtime_skill_wrapper import check_answer
from skills import (
    vh_數學B1_FactorTheorem as ft,
    vh_數學B1_PolynomialArithmeticOperations as pa,
    vh_數學B1_RemainderTheorem as rt,
)


REPO_ROOT = Path(__file__).resolve().parent.parent


def _py_reference_latex_to_plain(latex: str) -> str:
    """Reference mirror of static/js/mathlive_input.js mathliveLatexToPlain for contract check."""
    s = (latex or "").strip()
    if not s:
        return ""
    s = re.sub(r"\\placeholder\{[^}]*\}", "", s)
    s = re.sub(r"\\(?:displaystyle|textstyle|scriptstyle|scriptscriptstyle)\b", "", s)
    s = re.sub(r"\\(?:quad|qquad|,|;|!|:|\s)", " ", s)
    s = s.replace("~", " ")
    s = re.sub(r"\\left\s*\(", "(", s)
    s = re.sub(r"\\right\s*\)", ")", s)
    s = re.sub(r"\\left\s*\[", "[", s)
    s = re.sub(r"\\right\s*\]", "]", s)
    s = re.sub(r"\\left\s*\|", "|", s)
    s = re.sub(r"\\right\s*\|", "|", s)

    # Frac
    frac_re = re.compile(r"\\(?:d|t)?frac\{([^{}]+)\}\{([^{}]+)\}")
    while True:
        m = frac_re.search(s)
        if not m:
            break
        num, den = m.group(1).strip(), m.group(2).strip()
        if re.fullmatch(r"[+-]?\d+(?:\.\d+)?", num) and re.fullmatch(r"\d+(?:\.\d+)?", den):
            rep = f"{num}/{den}"
        else:
            rep = f"({num})/({den})"
        s = s[: m.start()] + rep + s[m.end() :]

    # Sqrt
    sqrt_re = re.compile(r"\\sqrt\{([^{}]+)\}")
    while True:
        m = sqrt_re.search(s)
        if not m:
            break
        s = s[: m.start()] + f"sqrt({m.group(1).strip()})" + s[m.end() :]

    # Exponent
    exp_re = re.compile(r"\^\{([^{}]+)\}")
    while True:
        m = exp_re.search(s)
        if not m:
            break
        exp = m.group(1).strip()
        rep = f"^{exp}" if re.fullmatch(r"(?:\d+(?:\.\d+)?|[a-zA-Z])", exp) else f"^({exp})"
        s = s[: m.start()] + rep + s[m.end() :]

    s = re.sub(r"\\(?:cdot|times)\b", "*", s)
    s = re.sub(r"\\div\b", "/", s)
    s = re.sub(r"\\pi\b", "pi", s)
    s = re.sub(r"\\theta\b", "theta", s)
    s = re.sub(r"\\(sin|cos|tan|log|ln)\b", r"\1", s)
    s = s.replace("−", "-").replace("－", "-").replace("＋", "+").replace("，", ",")
    s = re.sub(r"\s+", "", s)
    return s


def test_mathlive_vendored_assets_exist_locally():
    vendor = REPO_ROOT / "static" / "vendor" / "mathlive"
    assert (vendor / "mathlive.min.js").is_file()
    assert (vendor / "mathlive-static.css").is_file()
    assert (vendor / "mathlive-fonts.css").is_file()
    fonts = list((vendor / "fonts").glob("*.woff2"))
    assert len(fonts) >= 10
    assert (REPO_ROOT / "static" / "js" / "mathlive_input.js").is_file()
    assert (REPO_ROOT / "static" / "css" / "mathlive_drawer.css").is_file()


def test_index_html_loads_local_mathlive_and_tracks_focused_input():
    html = (REPO_ROOT / "templates" / "index.html").read_text(encoding="utf-8")
    assert "vendor/mathlive/mathlive.min.js" in html
    assert "vendor/mathlive/mathlive-fonts.css" in html
    assert "vendor/mathlive/mathlive-static.css" in html
    assert "css/mathlive_drawer.css" in html
    assert "js/mathlive_input.js" in html
    assert "getLastFocusedInput" in html


def test_mathlive_latex_to_plain_cases():
    cases = {
        r"3x^{4}-2x^{2}+x-5": "3x^4-2x^2+x-5",
        r"x^{100}": "x^100",
        r"\left(x+1\right)^{3}": "(x+1)^3",
        r"-\frac{7}{9}": "-7/9",
        r"\frac{-7}{9}": "-7/9",
        r"\frac{a}{b}": "(a)/(b)",
        r"\sqrt{3}": "sqrt(3)",
        r"\pi": "pi",
        r"f\left(-3\right)": "f(-3)",
        r"\left(x+2\right)\left(x-3\right)": "(x+2)(x-3)",
    }
    for latex, expected in cases.items():
        assert _py_reference_latex_to_plain(latex) == expected


def _is_correct(res) -> bool:
    if isinstance(res, bool):
        return res
    if isinstance(res, dict):
        return bool(res.get("correct"))
    return False


def _convert_answer_dict_via_latex(ans):
    if isinstance(ans, dict):
        return {
            k: _py_reference_latex_to_plain(
                re.sub(r"\^(\d+)", r"^{\1}", str(v)).replace("(", r"\left(").replace(")", r"\right)")
            )
            for k, v in ans.items()
        }
    return _py_reference_latex_to_plain(
        re.sub(r"\^(\d+)", r"^{\1}", str(ans)).replace("(", r"\left(").replace(")", r"\right)")
    )


def test_converted_answers_pass_backend_check_answer():
    # Single-field expression: src_4653 (reconstruct quadratic f(x))
    p_4653 = ft.generate(seed=1, component_id="src_4653")
    assert _is_correct(check_answer(_convert_answer_dict_via_latex(p_4653["answer"]), p_4653["answer"], payload=p_4653))

    # Multi-part: src_4652 (a, b values)
    p_4652 = ft.generate(seed=2, component_id="src_4652")
    assert _is_correct(check_answer(_convert_answer_dict_via_latex(p_4652["answer"]), p_4652["answer"], payload=p_4652))

    # Yes/No tap buttons: src_4650
    p_4650 = ft.generate(seed=3, component_id="src_4650")
    assert _is_correct(check_answer(dict(p_4650["answer"]), p_4650["answer"], payload=p_4650))

    # Remainder theorem symbolic f(c): src_4638
    p_4638 = rt.generate(seed=4, component_id="src_4638")
    assert _is_correct(check_answer(_convert_answer_dict_via_latex(p_4638["answer"]), p_4638["answer"], payload=p_4638))

    # Synthetic division multi-part (src_4626) & interactive table (src_4629)
    from skills import (
        vh_數學B1_PolynomialBasicConcepts as pb,
        vh_數學B1_PolynomialSyntheticDivision as sd,
    )
    p_4626 = sd.generate(seed=5, component_id="src_4626")
    assert _is_correct(check_answer(_convert_answer_dict_via_latex(p_4626["answer"]), p_4626["answer"], payload=p_4626))
    p_4629 = pb.generate(seed=6, component_id="src_4629")
    assert _is_correct(check_answer(_convert_answer_dict_via_latex(p_4629["answer"]), p_4629["answer"], payload=p_4629))

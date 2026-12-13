"""Conservative, answer-blind feedback for an explicit arithmetic-sequence mistake."""

from __future__ import annotations

import re
import unicodedata


_PROBLEM_TYPE = "arithmetic_nth_from_a1_d"
_INT = r"[+-]?[0-9]{1,8}"
_STEM = re.compile(
    rf"設一等差數列的首項為(?P<a1>{_INT}),公差為(?P<d>{_INT}),"
    r"試求第(?P<n>[0-9]{1,4})項。?"
)
_FEEDBACK = (
    "第一步代入時，你用項數 $n$ 乘公差。第 1 項還沒加公差，"
    "所以第 $n$ 項只加了 $n-1$ 次。請先改乘公差的次數，再往下算。"
)


def _compact_math(value: str) -> str:
    text = unicodedata.normalize("NFKC", value).replace("−", "-")
    text = re.sub(r"\\(?:left|right)\b|\\[()[\],;!]", "", text)
    text = re.sub(r"\\(?:times|cdot)(?![A-Za-z])", "*", text)
    return re.sub(r"\s+", "", text).replace("×", "*").replace("·", "*")


def _integer(text: str) -> int | None:
    if text.startswith("(") and text.endswith(")"):
        text = text[1:-1]
    return int(text) if re.fullmatch(_INT, text) else None


def diagnose_nth_term_off_by_one(work, expected_answer, trusted_question) -> dict | None:
    """Abstain unless an issued integer question and the whole work agree.

    Merely seeing the characteristic wrong final number is not evidence for
    where a student went wrong. A later corrected calculation is also not
    evidence of an outstanding off-by-one error.
    """
    if not isinstance(trusted_question, dict) or trusted_question.get("problem_type_id") != _PROBLEM_TYPE:
        return None
    stem = str(trusted_question.get("question_text") or trusted_question.get("question") or "")
    if not isinstance(work, str) or not work.strip() or len(work) > 480 or len(stem) > 200:
        return None
    issued = _STEM.fullmatch(_compact_math(stem))
    if not issued:
        return None
    a1, d, n = (int(issued[key]) for key in ("a1", "d", "n"))
    if n < 2 or not d or _integer(_compact_math(str(expected_answer))) != a1 + (n - 1) * d:
        return None

    # Accept an optional label a_n, either multiplication order, and
    # the equivalent subtraction form for a negative common difference.
    integer_atom = rf"(?:{_INT}|\({_INT}\))"
    computation = re.compile(
        rf"(?:a_?(?:\{{{n}\}}|{n})=)?"
        rf"(?P<first>{integer_atom})(?P<op>[+-])"
        rf"(?P<left>{integer_atom})[*xX](?P<right>{integer_atom})"
        rf"(?:=(?P<result>{integer_atom}))?"
    )
    wrong_result = a1 + n * d
    demonstrated = False
    for line in re.split(r"[\n;；]+", work):
        line = _compact_math(line)
        if not line:
            continue
        matched = computation.fullmatch(line)
        if matched:
            left = _integer(matched["left"])
            right = _integer(matched["right"])
            sign = 1 if matched["op"] == "+" else -1
            if (
                _integer(matched["first"]) != a1
                or not ((left == n and sign * right == d) or (right == n and sign * left == d))
                or (matched["result"] is not None and _integer(matched["result"]) != wrong_result)
            ):
                return None
            demonstrated = True
        # A repeated final OCR line can accompany the matching computation.
        elif _integer(line.removeprefix("=")) != wrong_result:
            return None
    if not demonstrated:
        return None
    return {
        "status": "incorrect",
        "is_correct": False,
        "process_correct": False,
        "error_mechanism": "substitution_error",
        "issue_tag": "arithmetic_nth_term_off_by_one",
        "step_focus": "count_common_difference_increments",
        "analysis_source": "arithmetic_nth_term_rule",
        "main_issue": _FEEDBACK,
    }

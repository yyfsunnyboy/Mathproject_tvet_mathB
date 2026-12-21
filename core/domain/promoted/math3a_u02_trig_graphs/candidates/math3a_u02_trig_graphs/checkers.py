"""Local graders for unpublished Unit 2 candidates. Shared checkers stay unchanged."""
from __future__ import annotations

import ast
import operator
import re

from sympy import Union, FiniteSet, Interval, simplify, Rational, pi

from core.checkers.choice_label_checker import check_choice_label
from core.checkers.exact_multi_choice import exact_choice_set_matches
from core.checkers.math_input_normalization import latex_to_plain
from core.checkers.multi_part_answer_checker import check_multi_part_answer
from core.checkers.ordered_inequality_checker import check_ordered_inequality_answer


def _plain(text):
    if len(str(text)) > 256:
        raise ValueError("answer is too long")
    s = latex_to_plain(text)
    s = s.replace("\\pi", "pi").replace("π", "pi").replace("∪", "U")
    s = s.replace("或", " U ").replace("cup", "U")
    s = re.sub(r"(\d)\s*pi", r"\1*pi", s)
    s = s.replace("^", "**")
    return s


def parse_pi_expr(text):
    """Evaluate a bounded arithmetic grammar; no names except pi and no calls."""
    s = re.sub(r"\s+", "", _plain(text)).lower()
    if not s or not re.fullmatch(r"(?:pi|[0-9.+*/()\-])+", s):
        raise ValueError("expected arithmetic in pi")
    tree = ast.parse(s, mode="eval")
    if sum(1 for _ in ast.walk(tree)) > 72:
        raise ValueError("too many arithmetic terms")
    ops = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv}

    def visit(node):
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            token = ast.get_source_segment(s, node)
            if not token or len(token) > 16:
                raise ValueError("numeric token too long")
            return Rational(token)
        if isinstance(node, ast.Name) and node.id == "pi":
            return pi
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
            value = visit(node.operand)
            return -value if isinstance(node.op, ast.USub) else value
        if isinstance(node, ast.BinOp) and type(node.op) in ops:
            left, right = visit(node.left), visit(node.right)
            if isinstance(node.op, ast.Div) and right == 0:
                raise ValueError("zero denominator")
            return ops[type(node.op)](left, right)
        raise ValueError("unsupported mathematical expression")

    return simplify(visit(tree.body))


def parse_interval_union(text):
    s = _plain(text)
    s = s.replace(" ", "")
    chunks = re.split(r"U|\\cup", s)
    pieces = []
    for chunk in chunks:
        m = re.fullmatch(r"([\[\(])(.+),(.+)([\]\)])", chunk)
        if not m:
            # also accept a<=x<=b
            rel = re.fullmatch(r"(.+)<=x<=(.+)", chunk.replace("≤", "<="))
            if not rel:
                rel = re.fullmatch(r"(.+)\\leqx\\leq(.+)", chunk)
            if not rel:
                raise ValueError(chunk)
            lo, hi = parse_pi_expr(rel.group(1)), parse_pi_expr(rel.group(2))
            pieces.append(Interval(lo, hi))
            continue
        lo, hi = parse_pi_expr(m.group(2)), parse_pi_expr(m.group(3))
        pieces.append(Interval(lo, hi, m.group(1) == "(", m.group(4) == ")"))
    acc = pieces[0]
    for item in pieces[1:]:
        acc = Union(acc, item)
    return acc


def check_pi_interval(user, expected):
    try:
        return parse_interval_union(user) == parse_interval_union(expected)
    except Exception:
        try:
            return simplify(parse_pi_expr(user) - parse_pi_expr(expected)) == 0
        except Exception:
            return False


def parse_pi_set(text):
    if isinstance(text, (list, tuple, set)):
        parts = list(text)
    else:
        s = _plain(text).strip()
        if s.startswith("{") and s.endswith("}"):
            s = s[1:-1]
        parts = re.split(r"[,，、;；]", s)
    if not parts or len(parts) > 12 or not all(str(p).strip() for p in parts):
        raise ValueError("invalid set")
    return FiniteSet(*(parse_pi_expr(re.sub(r"^\s*x\s*=\s*", "", str(p), flags=re.I))
                       for p in parts))


def check_pi_set(user, expected):
    try:
        return parse_pi_set(user) == parse_pi_set(expected)
    except Exception:
        return False


def check_scalar(user, expected):
    text = str(user).strip()
    target = str(expected).strip()
    if target == "是":
        return text in {"是", "是解", "是方程式的解"}
    if target == "否":
        return text in {"否", "不是", "不是解", "不是方程式的解", "非解"}
    try:
        return simplify(parse_pi_expr(text) - parse_pi_expr(target)) == 0
    except Exception:
        return False


def _check_ordered(user, expected):
    try:
        return check_ordered_inequality_answer(_plain(user), expected)
    except ValueError:
        return False


def grade(payload, submitted):
    contract = payload["answer_contract"]
    expected = payload["answer"]
    kind = contract["answer_type"]
    if kind == "multi_choice":
        return exact_choice_set_matches(submitted, expected, payload["choices"])
    if kind == "single_choice":
        return bool(check_choice_label(submitted, expected, payload["choices"]))
    if kind == "multi_part":
        if not isinstance(submitted, dict):
            return False
        for part in contract["parts"]:
            key = part["key"]
            if key not in submitted:
                return False
            checker = part.get("checker")
            want = expected[key]
            got = submitted[key]
            if checker == "pi_interval_checker":
                ok = check_pi_interval(got, want)
            elif checker == "pi_set_checker":
                ok = check_pi_set(got, want)
            elif checker == "ordered_inequality_checker":
                ok = _check_ordered(got, want)
            elif checker == "choice_label_checker":
                ok = check_choice_label(got, want, part.get("choices") or payload.get("choices") or [])
            else:
                ok = check_scalar(got, want)
            if not ok:
                return False
        return True
    checker = contract.get("checker")
    if checker == "pi_interval_checker":
        return check_pi_interval(submitted, expected)
    if checker == "pi_set_checker":
        return check_pi_set(submitted, expected)
    if checker == "ordered_inequality_checker":
        return _check_ordered(submitted, expected)
    if checker == "choice_label_checker":
        return bool(check_choice_label(submitted, expected, payload.get("choices") or []))
    return check_scalar(submitted, expected)


def native_multipart_smoke(payload, submitted):
    """Use the shared multi-part checker when every part is a native scalar."""
    return check_multi_part_answer(submitted, payload["answer"], answer_contract=payload["answer_contract"])

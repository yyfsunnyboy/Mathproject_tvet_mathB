"""Local graders for unpublished Unit 3 candidates. Shared checkers stay unchanged."""
from __future__ import annotations

import ast
import re

from sympy import cancel, cos, expand_trig, pi, simplify, sin, sqrt, sympify, tan, Symbol

from core.checkers.choice_label_checker import check_choice_label
from core.checkers.exact_multi_choice import exact_choice_set_matches
from core.checkers.math_input_normalization import latex_to_plain

THETA = Symbol("theta")


def _plain(text):
    if not isinstance(text, (str, int, float)):
        text = str(text)
    if len(str(text)) > 400:
        raise ValueError("answer is too long")
    s = latex_to_plain(str(text))
    s = s.replace("\\pi", "pi").replace("π", "pi")
    s = s.replace("\\theta", "theta").replace("θ", "theta")
    s = s.replace("°", "").replace("度", "")
    s = s.replace("^", "**")
    s = s.replace("\\sqrt", "sqrt").replace("√", "sqrt")
    s = re.sub(r"\\?(sin|cos|tan)\s*", r"\1", s)
    s = re.sub(
        r"(sin|cos|tan)\s*\*\*\s*(?:\(([2-4])\)|\{([2-4])\}|([2-4]))\s*(?:\(\s*(theta)\s*\)|(theta))",
        lambda m: f"({m[1]}({m[5] or m[6]})**{m[2] or m[3] or m[4]})",
        s,
    )
    s = re.sub(r"(sin|cos|tan)\s*(\d+)\s*(theta)", r"\1(\2*\3)", s)
    s = re.sub(r"(sin|cos|tan)\s*(theta)", r"\1(\2)", s)
    s = re.sub(r"(\d)\s*(sqrt|pi|theta|sin|cos|tan|\()", r"\1*\2", s)
    s = re.sub(r"(\))\s*(\d|sqrt|pi|theta|sin|cos|tan|\()", r"\1*\2", s)
    s = re.sub(r"sqrt\s*([0-9]+)", r"sqrt(\1)", s)
    return s.strip()


def parse_expr(text):
    s = _plain(text)
    s = re.sub(r"\s+", "", s)
    if not s:
        raise ValueError("empty")
    if not re.fullmatch(r"[0-9A-Za-z_+\-*/().,]+", s):
        raise ValueError("unsupported characters")
    names = {"sqrt", "pi", "theta", "sin", "cos", "tan"}
    for name in re.findall(r"[A-Za-z_]+", s):
        if name not in names:
            raise ValueError("unsupported name")
    tree = ast.parse(s, mode="eval")
    if sum(1 for _ in ast.walk(tree)) > 120:
        raise ValueError("expression too large")

    def complexity(node, depth=0, trig_depth=0):
        # Reject expensive forms before constructing any SymPy expression.
        if depth > 14:
            raise ValueError("expression nested too deeply")
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            literal = ast.get_source_segment(s, node)
            if len(literal) > 15:
                raise ValueError("number too large")
            return 1
        if isinstance(node, ast.Name) and node.id in {"pi", "theta"}:
            return 1
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
            return complexity(node.operand, depth + 1, trig_depth)
        if isinstance(node, ast.BinOp):
            left = complexity(node.left, depth + 1, trig_depth)
            if isinstance(node.op, ast.Pow):
                exp = node.right
                sign = 1
                if isinstance(exp, ast.UnaryOp) and isinstance(exp.op, (ast.USub, ast.UAdd)):
                    sign = -1 if isinstance(exp.op, ast.USub) else 1
                    exp = exp.operand
                if (not isinstance(exp, ast.Constant) or type(exp.value) not in (int, float)
                        or sign * exp.value not in (-4, -3, -2, -1, -.5, 0, .5, 1, 2, 3, 4)):
                    raise ValueError("unsupported power")
                return 2 + left * max(2, abs(exp.value))
            if isinstance(node.op, (ast.Add, ast.Sub, ast.Mult, ast.Div)):
                return 1 + left + complexity(node.right, depth + 1, trig_depth)
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and len(node.args) == 1 and not node.keywords:
            if node.func.id == "sqrt":
                return 2 + complexity(node.args[0], depth + 1, trig_depth)
            if node.func.id in {"sin", "cos", "tan"} and trig_depth == 0:
                return 5 + complexity(node.args[0], depth + 1, trig_depth + 1)
        raise ValueError("unsupported expression")

    if complexity(tree.body) > 70:
        raise ValueError("expression too complex")

    def visit(node):
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            return sympify(ast.get_source_segment(s, node))
        if isinstance(node, ast.Name):
            return {"pi": pi, "theta": THETA}[node.id]
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
            value = visit(node.operand)
            return -value if isinstance(node.op, ast.USub) else value
        if isinstance(node, ast.BinOp):
            left, right = visit(node.left), visit(node.right)
            if isinstance(node.op, ast.Add):
                return left + right
            if isinstance(node.op, ast.Sub):
                return left - right
            if isinstance(node.op, ast.Mult):
                return left * right
            if isinstance(node.op, ast.Div):
                if right == 0:
                    raise ValueError("zero denominator")
                return left / right
            if isinstance(node.op, ast.Pow):
                return left ** right
            raise ValueError("operator")
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and len(node.args) == 1 and not node.keywords:
            arg = visit(node.args[0])
            fn = {"sqrt": sqrt, "sin": sin, "cos": cos, "tan": tan}[node.func.id]
            if fn is not sqrt:
                # The only symbolic trig answers in this unit use theta and 2*theta.
                # Restrict multiples before expanding the double-angle identity.
                if arg.free_symbols and arg not in {THETA, -THETA, 2*THETA, -2*THETA}:
                    raise ValueError("unsupported symbolic angle")
            return fn(arg)
        raise ValueError("unsupported expression")

    return visit(tree.body)


def check_scalar(user, expected):
    try:
        left, right = parse_expr(user), parse_expr(expected)
        if left == right and left.is_finite is not False:
            return True
        difference = left - right
        if THETA in difference.free_symbols:
            return cancel(expand_trig(difference)) == 0
        difference = simplify(difference)
        if difference == 0:
            return True
        return bool(difference.equals(0))
    except Exception:
        return False


def _set_items(value):
    if isinstance(value, (list, tuple, set)):
        return [str(item) for item in value]
    text = str(value).strip()
    text = text.replace("\\{", "").replace("\\}", "")
    if text.startswith("{") and text.endswith("}"):
        text = text[1:-1]
    text = re.sub(r"\s*(或|與|和|and)\s*", ",", text)
    return [part.strip() for part in re.split(r"[,，、;；]", text) if part.strip()]


def check_set(user, expected):
    try:
        got = _set_items(user)
        want = _set_items(expected)
        if len(got) != len(want) or len(set(got)) != len(got):
            return False
        remaining = list(want)
        for item in got:
            match = next((i for i, target in enumerate(remaining) if check_scalar(item, target)), None)
            if match is None:
                return False
            remaining.pop(match)
        return not remaining
    except Exception:
        return False


def grade(payload, submitted):
    contract = payload.get("answer_contract") or {}
    expected = payload.get("answer")
    kind = contract.get("answer_type")
    if kind == "multi_choice":
        try:
            return bool(exact_choice_set_matches(submitted, expected, payload.get("choices") or []))
        except Exception:
            return False
    if kind == "single_choice":
        try:
            return bool(check_choice_label(submitted, expected, payload.get("choices") or []))
        except Exception:
            return False
    if kind == "multi_part":
        if not isinstance(submitted, dict):
            return False
        for part in contract.get("parts") or []:
            key = part["key"]
            if key not in submitted or submitted[key] in (None, ""):
                return False
            want = expected[key]
            got = submitted[key]
            checker = part.get("checker")
            if checker == "choice_label_checker":
                if not check_choice_label(got, want, part.get("choices") or payload.get("choices") or []):
                    return False
            elif checker == "angle_set_checker":
                if not check_set(got, want):
                    return False
            elif not check_scalar(got, want):
                return False
        return True
    if contract.get("checker") == "angle_set_checker":
        return check_set(submitted, expected)
    if isinstance(submitted, (dict, list)):
        return False
    return check_scalar(submitted, expected)

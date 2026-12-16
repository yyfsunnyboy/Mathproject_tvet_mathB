"""Exact, transcription-only handling for general-high remainder theorem ink."""

import ast
from fractions import Fraction
import operator
import re
import unicodedata

SKILL_ID = "gh_RemainderTheorem"
ATOM = r"[+-]?[0-9]{1,12}(?:\.[0-9]{1,12}|/[0-9]{1,12})?"
LABEL = rf"f\((?:{ATOM}|[+-]?\([+-]?[0-9]{{1,12}}/[0-9]{{1,12}}\))\)"
NUMERIC = re.compile(r"[0-9.+*/^()-]+")


def compact(text):
    text = unicodedata.normalize("NFKC", str(text or "").translate(
        str.maketrans({"×": "*", "·": "*", "÷": "/", "−": "-", "²": "^2", "³": "^3"})
    ))
    for old, new in ((r"\times", "*"), (r"\cdot", "*"), (r"\div", "/"),
                     (r"\left", ""), (r"\right", ""), (r"\(", ""), (r"\)", ""),
                     (r"\[", ""), (r"\]", "")):
        text = text.replace(old, new)
    text = re.sub(r"\\(?:begin|end)\{(?:aligned|align\*?|gathered)\}", "", text)
    return re.sub(r"\s+", "", text.replace("&", "")).strip("$。;；,")


def equation_pieces(value):
    """Split a transcribed arithmetic chain without calculating its final value."""
    text = compact(value)
    if not text or len(text) > 250:
        return []
    text = re.sub(r"\\(?:d|t)?frac\{([+-]?\d+)\}\{(\d+)\}", r"(\1/\2)", text)
    text = re.sub(r"\^\{([+-]?\d+)\}", r"^\1", text)
    pieces = text.split("=")
    if not pieces[0] or re.fullmatch(LABEL, pieces[0]):
        pieces.pop(0)
    if not pieces or any(not NUMERIC.fullmatch(p) for p in pieces):
        return []
    return pieces


def scalar(value):
    if not isinstance(value, str):
        return ""
    # Preserve a function label in symbolic answers. Extract only a written
    # literal final value, never evaluate the expression on a pupil's behalf.
    parts = equation_pieces(value)
    if not parts:
        return ""
    last = parts[-1]
    wrapped = re.fullmatch(rf"([+-]?)\(({ATOM})\)", last)
    if wrapped:
        outer, inner = wrapped.groups()
        if outer == "-":
            last = inner[1:] if inner.startswith("-") else "-" + inner.lstrip("+")
        else:
            last = inner
    if not re.fullmatch(ATOM, last):
        return ""
    try:
        Fraction(last)
    except (ValueError, ZeroDivisionError):
        return ""
    return last


def _unlabelled_lines(steps):
    for i, line in enumerate(
        (line for step in steps for line in re.split(r"\n|\\\\", str(step)) if line.strip()), 1
    ):
        if i > 32:
            break
        yield i, re.sub(r"^\s*[（(]\s*\d{1,2}\s*[）)]\s*", "", line)


def _groups(steps):
    first = None
    joined = ""
    for i, line in _unlabelled_lines(steps):
        line = compact(line)
        if joined and (
            line.startswith("=")
            or ("=" not in joined or not scalar(joined))
            and re.fullmatch(r"[+*/-][0-9.+*/^()-]+", line)
        ):
            joined += line
        else:
            if joined:
                yield first, joined
            first, joined = i, line
    if joined:
        yield first, joined


def agreed_scalar(primary, secondary, steps):
    """Permit formatting differences, not disagreements about the written value."""
    first, second = scalar(primary), scalar(secondary)
    if not second:
        groups = list(_groups(str(secondary).splitlines()))
        second = scalar(groups[-1][1]) if groups else ""
    if not first or not second or Fraction(first) != Fraction(second):
        return ""
    # Do not equate conflicting arithmetic simply because both show the same
    # final number. A one-value independent read did not transcribe the process.
    primary_groups = list(_groups(steps))
    known = equation_pieces(primary_groups[-1][1]) if primary_groups else []
    secondary_groups = list(_groups(str(secondary).splitlines()))
    observed = equation_pieces(secondary_groups[-1][1]) if secondary_groups else []
    reported = equation_pieces(primary)
    known_final = scalar(known[-1]) if known else ""
    if known_final and Fraction(known_final) != Fraction(first):
        return ""
    if not known_final:
        known = []
    for lhs in (reported, known):
        overlap = min(len(lhs), len(observed)) - 1
        if overlap > 0 and lhs[-1-overlap:-1] != observed[-1-overlap:-1]:
            return ""
    return first


def _exact_value(expr):
    # Restrict evaluation to a small AST and bounded fractions. Ignore decimal
    # approximations, equations with variables, and ambiguous notation.
    if len(expr) > 120 or "." in expr:
        raise ValueError
    expr = re.sub(r"(?<=[0-9)])(?=\()", "*", expr).replace("^", "**")
    operations = {ast.Add: operator.add, ast.Sub: operator.sub,
                  ast.Mult: operator.mul, ast.Div: operator.truediv}

    def walk(node):
        if isinstance(node, ast.Constant) and type(node.value) is int and abs(node.value) <= 10**9:
            return Fraction(node.value)
        if isinstance(node, ast.UnaryOp) and type(node.op) in (ast.UAdd, ast.USub):
            result = walk(node.operand)
            return -result if type(node.op) is ast.USub else result
        if isinstance(node, ast.BinOp):
            left, right = walk(node.left), walk(node.right)
            if type(node.op) in operations:
                result = operations[type(node.op)](left, right)
            elif isinstance(node.op, ast.Pow) and right.denominator == 1 and abs(right.numerator) <= 12:
                result = left ** right.numerator
            else:
                raise ValueError
            if max(result.numerator.bit_length(), result.denominator.bit_length()) < 256:
                return result
        raise ValueError

    return walk(ast.parse(expr, mode="eval").body)


def first_wrong_line(steps):
    for line_number, text in _groups(steps):
        chunks = equation_pieces(text)
        for lhs, rhs in zip(chunks, chunks[1:]):
            try:
                if _exact_value(lhs) != _exact_value(rhs):
                    return line_number
            except (ValueError, SyntaxError, ZeroDivisionError, RecursionError):
                continue
    return None

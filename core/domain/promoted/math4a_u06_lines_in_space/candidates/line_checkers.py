"""Bounded checks for line equations, relations, and ordered coordinates."""
from fractions import Fraction
import re

from .checkers import (
    MAX_DIGIT_RUN, _clean_scalar, check_number, parse_number, parse_plane, parse_vector,
)

MAX_LINE_LENGTH = 480


def _cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def _dot(a, b):
    return sum((x * y for x, y in zip(a, b)), Fraction(0))


def _parallel(a, b):
    return all(a[i] * b[j] == a[j] * b[i] for i in range(len(a)) for j in range(i + 1, len(a)))


def _rational(value):
    parsed = parse_number(value)
    if set(parsed.terms) - {1}:
        raise ValueError("line coefficients must be rational")
    return parsed.terms.get(1, Fraction(0))


def _clean_line(value):
    if not isinstance(value, str) or len(value) > MAX_LINE_LENGTH:
        raise ValueError("unsupported line equation")
    text = value.strip()
    text = re.sub(r"\\(?:d|t)?frac\{([^{}]+)\}\{([^{}]+)\}", r"((\1)/(\2))", text)
    for source, target in (
        (r"\left", ""), (r"\right", ""), (r"\(", ""), (r"\)", ""), ("$", ""),
        (r"\,", ""), (r"\ ", " "), ("\\\\", ";"), ("\\", ";"), ("−", "-"), ("–", "-"),
        ("（", "("), ("）", ")"), ("，", ","), ("；", ";"), ("＝", "="),
        (r"\begin{array}{l}", ""), (r"\end{array}", ""),
        (r"\begin{cases}", ""), (r"\end{cases}", ""),
        (r"\{", ""), (r"\}", ""), ("{", ""), ("}", ""),
        (r"\dfrac", r"\frac"), (r"\tfrac", r"\frac"),
    ):
        text = text.replace(source, target)
    text = re.sub(r"\\frac\{([^{}]+)\}\{([^{}]+)\}", r"((\1)/(\2))", text)
    text = re.sub(r"\\frac\s*(\d)\s*(\d)", r"((\1)/(\2))", text)
    text = text.replace("，", ",")
    text = re.sub(r"(?:t|s|u|k|r)\s*(?:為|是|\\in|∈)\s*(?:實數|R|\\mathbb\{R\})", "", text)
    text = re.sub(r"^(?:直線)?(?:L(?:_\{?\d\}?)?)?(?:的(?:參數式|比例式|兩面式))?\s*(?::|：)", "", text)
    text = text.replace("beginarrayl", "").replace("beginarray", "").replace("endarray", "")
    text = text.replace("begin{array}{l}", "")
    while True:
        stripped = re.sub(r"\(([^()]*)\)", lambda m: m.group(1) if m.group(1).count("/") == 1 and re.fullmatch(r"[xyz0-9+\-*/. ]+", m.group(1)) and "/" in m.group(1) and re.search(r"[xyz]", m.group(1)) is None else m.group(0), text)
        if stripped == text:
            break
        text = stripped
    text = text.replace("且", ",").replace("和", ",")
    if any(len(run) > MAX_DIGIT_RUN for run in re.findall(r"\d+", text)):
        raise ValueError("too many digits")
    return text.strip()


def _linear_in_parameter(expression, parameter):
    """Parse c + m * parameter."""
    expression = expression.replace(" ", "")
    if not expression or not re.fullmatch(r"[0-9a-z+\-*/().]+", expression):
        raise ValueError("unsupported parametric expression")
    if expression.count(parameter) > 1:
        raise ValueError("parameter repeated")
    if parameter not in expression:
        return _rational(expression), Fraction(0)
    # Replace parameter with 0 and 1 using arithmetic parser only on numeric expressions.
    at_zero = expression.replace(parameter, "(0)")
    at_one = expression.replace(parameter, "(1)")
    constant = _rational(at_zero)
    slope = _rational(at_one) - constant
    return constant, slope


def _parameter_name(text):
    names = set(re.findall(r"[a-z]", text.replace("x", "").replace("y", "").replace("z", "")))
    names -= {"s", "q", "r"} - set(re.findall(r"(?<![a-z])[a-z](?![a-z])", text))
    candidates = [name for name in ("t", "s", "u", "k", "r") if re.search(rf"(?<![a-z]){name}(?![a-z])", text)]
    if len(set(candidates)) != 1:
        raise ValueError("one parameter required")
    return candidates[0]


def _vector_components(text):
    text = text.strip()
    if text.startswith("(") and text.endswith(")"):
        text = text[1:-1]
    pieces = text.split(",")
    if len(pieces) != 3:
        raise ValueError("three coordinates required")
    return tuple(_rational(piece) for piece in pieces)


def parse_parametric(value):
    text = _clean_line(value).replace(" ", "")
    text = text.rstrip(".;")
    if not text:
        raise ValueError("empty")
    parameter = _parameter_name(text)
    vector = re.fullmatch(
        r"\(x,y,z\)=\(([^()]*)\)([+-])([+-]?(?:\d+(?:/\d+)?|\(\d+/\d+\))?)?" + parameter + r"\*?\(([^()]*)\)",
        text,
    )
    if vector:
        point = _vector_components(vector.group(1))
        direction = _vector_components(vector.group(4))
        multiplier = vector.group(3) or "1"
        multiplier = _rational(multiplier.strip("()") or "1")
        if multiplier == 0:
            raise ValueError("zero direction multiple")
        if vector.group(2) == "-":
            multiplier = -multiplier
        direction = tuple(multiplier * item for item in direction)
        if direction == (0, 0, 0):
            raise ValueError("zero direction")
        return point, direction
    # Reversed vector order: (x,y,z)=t(direction)+(point)
    reversed_vector = re.fullmatch(
        r"\(x,y,z\)=" + parameter + r"\*?\(([^()]*)\)\+\(([^()]*)\)",
        text,
    )
    if reversed_vector:
        direction = _vector_components(reversed_vector.group(1))
        point = _vector_components(reversed_vector.group(2))
        if direction == (0, 0, 0):
            raise ValueError("zero direction")
        return point, direction

    pieces = [piece for piece in re.split(r"[,;\n]", text) if piece]
    if len(pieces) != 3:
        raise ValueError("parametric system needs three equations")
    equations = {}
    for piece in pieces:
        if piece.count("=") != 1:
            raise ValueError("one equals sign")
        left, right = piece.split("=")
        if left not in {"x", "y", "z"} or left in equations:
            raise ValueError("coordinate equation required")
        if re.search(r"[xyz]", right):
            raise ValueError("right side cannot contain coordinates")
        equations[left] = _linear_in_parameter(right, parameter)
    point = tuple(equations[name][0] for name in "xyz")
    direction = tuple(equations[name][1] for name in "xyz")
    if direction == (0, 0, 0):
        raise ValueError("zero direction")
    return point, direction


def _same_line(point, direction, expected_point, expected_direction):
    if direction == (0, 0, 0) or expected_direction == (0, 0, 0):
        return False
    if not _parallel(direction, expected_direction):
        return False
    difference = tuple(a - b for a, b in zip(point, expected_point))
    return _cross(difference, expected_direction) == (0, 0, 0)


def check_parametric(response, line):
    try:
        point, direction = parse_parametric(response)
        expected_point = tuple(Fraction(value) for value in line["point"])
        expected_direction = tuple(Fraction(value) for value in line["direction"])
        return _same_line(point, direction, expected_point, expected_direction)
    except (ValueError, TypeError, ZeroDivisionError, OverflowError, KeyError):
        return False


def _proportional_piece(piece):
    """Return (coordinate, numerator constant, denominator) or a fixed-coordinate equation."""
    piece = piece.strip()
    if piece.count("=") == 1:
        left, right = piece.split("=")
        variable = None
        for name in "xyz":
            if left == name:
                variable = name
            elif right == name:
                variable, left, right = name, right, left
        if variable is None or re.search(r"[xyz]", right if left == variable else left):
            raise ValueError("fixed coordinate equation required")
        return ("fixed", variable, _rational(right))
    match = re.fullmatch(r"\(?\(?([xyz])([+-].+?)?\)?\)?/\(?(.+?)\)?", piece)
    # Handle ((x-2)/(-3))
    while piece.startswith("(") and piece.endswith(")"):
        inner = piece[1:-1]
        depth = 0
        wrapped = True
        for char in inner:
            depth += (char == "(") - (char == ")")
            if depth < 0:
                wrapped = False
                break
        if not wrapped or depth:
            break
        piece = inner.strip()
    fraction = re.fullmatch(r"(.+)/(.+)", piece)
    if not fraction:
        raise ValueError("proportional fraction required")
    numerator = fraction.group(1)
    denominator = fraction.group(2)
    while numerator.startswith("(") and numerator.endswith(")"):
        numerator = numerator[1:-1]
    while denominator.startswith("(") and denominator.endswith(")"):
        denominator = denominator[1:-1]
    denominator_value = _rational(denominator)
    if denominator_value == 0:
        raise ValueError("division by zero")
    variables = re.findall(r"[xyz]", numerator)
    if len(variables) != 1:
        raise ValueError("one coordinate per fraction")
    variable = variables[0]
    # numerator = coefficient * variable + constant; require coefficient 1.
    if numerator == variable:
        origin = Fraction(0)
    else:
        match_num = re.fullmatch(variable + r"([+-].+)", numerator)
        if not match_num:
            raise ValueError("coordinate must have coefficient 1")
        origin = -_rational(match_num.group(1))
    return ("ratio", variable, origin, denominator_value)


def parse_proportional(value):
    text = _clean_line(value).replace(" ", "")
    if re.search(r"/\(?[+-]?0\)?(?:=|,|;|$)", text):
        raise ValueError("division by zero")
    # Separate fixed-coordinate conditions, which contain their own equals sign.
    fixed_items = []

    def take_fixed(match):
        fixed_items.append(match.group(0))
        return ","

    text = re.sub(r"(?:(?<=^)|(?<=[,;\s]))\s*([xyz]\s*=\s*[+-]?\s*(?:\d+(?:\.\d*)?(?:\s*/\s*\d+)?|\(+[+-]?\d+\)?\s*/\s*\(+[+-]?\d+\)+))", take_fixed, text)
    pieces = [piece for piece in re.split(r"[=,;\n]", text) if piece.strip()]
    pieces.extend(fixed_items)
    if len(pieces) != 3:
        raise ValueError("three proportional conditions required")
    parsed = {}
    order = []
    for piece in pieces:
        item = _proportional_piece(piece)
        variable = item[1]
        if variable in parsed:
            raise ValueError("coordinate repeated")
        parsed[variable] = item
        if item[0] == "ratio":
            order.append(variable)
    if set(parsed) != set("xyz"):
        raise ValueError("x, y, z required")
    if order != [name for name in "xyz" if name in order]:
        raise ValueError("coordinate order changed")
    point = []
    direction = []
    for name in "xyz":
        item = parsed[name]
        if item[0] == "fixed":
            point.append(item[2])
            direction.append(Fraction(0))
        else:
            point.append(item[2])
            direction.append(item[3])
    if tuple(direction) == (0, 0, 0):
        raise ValueError("zero direction")
    return tuple(point), tuple(direction)


def check_proportional(response, line):
    try:
        point, direction = parse_proportional(response)
        expected_point = tuple(Fraction(value) for value in line["point"])
        expected_direction = tuple(Fraction(value) for value in line["direction"])
        # A zero component must be written as a fixed coordinate.
        for index in range(3):
            if expected_direction[index] == 0 and direction[index] != 0:
                return False
            if expected_direction[index] != 0 and direction[index] == 0:
                return False
        return _same_line(point, direction, expected_point, expected_direction)
    except (ValueError, TypeError, ZeroDivisionError, OverflowError, KeyError):
        return False


def _rank(rows):
    matrix = [list(row) for row in rows]
    rank = 0
    columns = len(matrix[0])
    for column in range(columns):
        pivot = next((index for index in range(rank, len(matrix)) if matrix[index][column] != 0), None)
        if pivot is None:
            continue
        matrix[rank], matrix[pivot] = matrix[pivot], matrix[rank]
        pivot_value = matrix[rank][column]
        matrix[rank] = [value / pivot_value for value in matrix[rank]]
        for index in range(len(matrix)):
            if index != rank and matrix[index][column] != 0:
                factor = matrix[index][column]
                matrix[index] = [a - factor * b for a, b in zip(matrix[index], matrix[rank])]
        rank += 1
    return rank


def parse_two_planes(value):
    text = _clean_line(value).rstrip(".; ")
    pieces = [piece.strip() for piece in re.split(r"[,;\n]", text) if piece.strip(" .")]
    if len(pieces) != 2:
        # Adjacent equations without separator: split before second equation? Require separator.
        raise ValueError("two plane equations required")
    planes = []
    for piece in pieces:
        piece = re.sub(r"^(?:E(?:_\{?\d\}?)?)(?::|：)", "", piece)
        planes.append(tuple(parse_plane(piece)))
    if _parallel(planes[0][:3], planes[1][:3]):
        raise ValueError("planes do not intersect in a line")
    return planes


def _plane_row(plane):
    # plane stored as ax+by+cz=d -> ax+by+cz-d=0
    return tuple(plane[:3]) + (-plane[3],)


def check_two_planes(response, planes):
    try:
        student = parse_two_planes(response)
        expected = [tuple(Fraction(value) for value in plane) for plane in planes]
        student_rows = [_plane_row(plane) for plane in student]
        expected_rows = [_plane_row(plane) for plane in expected]
        if _rank(expected_rows) != 2 or _rank(student_rows) != 2:
            return False
        return _rank(student_rows + expected_rows) == 2
    except (ValueError, TypeError, ZeroDivisionError, OverflowError, KeyError):
        return False


LINE_PLANE_ALIASES = {
    "包含": "包含", "落在平面上": "包含", "落在平面": "包含", "直線落在平面上": "包含",
    "直線在平面上": "包含", "在平面上": "包含", "包含於平面": "包含",
    "平行": "平行", "直線與平面平行": "平行",
    "恰交於一點": "交於一點", "交於一點": "交於一點", "相交於一點": "交於一點",
    "交於一點（相交）": "交於一點",
    "垂直": "垂直", "直線與平面垂直": "垂直", "互相垂直": "垂直",
}
LINE_LINE_ALIASES = {
    "重合": "重合", "兩直線重合": "重合",
    "平行": "平行", "兩直線平行": "平行",
    "交於一點": "交於一點", "相交於一點": "交於一點", "恰交於一點": "交於一點",
    "歪斜": "歪斜", "歪斜線": "歪斜", "互為歪斜線": "歪斜", "兩直線歪斜": "歪斜",
}


def check_relation_class(response, expected, family):
    if not isinstance(value := response, str):
        return False
    text = _clean_scalar(value)
    text = re.sub(r"^(?:相交情形|關係)(?::|：|為|是)", "", text)
    aliases = LINE_PLANE_ALIASES if family == "line_plane" else LINE_LINE_ALIASES
    # Intersection coordinate may follow the relation.
    text = re.sub(r"[，,]?交點.*$", "", text)
    text = text.replace("。", "")
    return aliases.get(text) == aliases.get(str(expected), str(expected))


def check_membership(response, expected):
    if not isinstance(response, str):
        return False
    text = _clean_scalar(response)
    yes = {"是", "在", "在直線上", "在L上", "是，在直線上", "YES", "yes"}
    no = {"否", "不在", "不在直線上", "不在L上", "不是", "否，不在直線上", "NO", "no"}
    if text in yes:
        return expected == "是"
    if text in no:
        return expected == "否"
    return False


def check_point_pair(response, expected):
    """Two unordered endpoints, each coordinate order preserved."""
    try:
        if isinstance(response, (list, tuple)):
            items = list(response)
            if len(items) == 6 and all("," not in str(item) for item in items):
                items = [items[:3], items[3:]]
        else:
            text = str(response)
            text = text.replace(r"\left", "").replace(r"\right", "").replace(r"\(", "").replace(r"\)", "")
            text = text.replace("（", "(").replace("）", ")").replace("，", ",").replace("與", ";").replace("和", ";")
            groups = re.findall(r"\([^()]*\)", text)
            if len(groups) != 2:
                return False
            remainder = re.sub(r"\([^()]*\)", "", text)
            if remainder.strip(" ,;、"):
                remainder = re.sub(r"[A-Za-z](?:_\{?\d\}?)?\s*(?:=|:|：)", "", remainder)
                if remainder.strip(" ,;、"):
                    return False
            items = groups
        parsed = frozenset(parse_vector(item, 3) for item in items)
        target = frozenset(parse_vector(item, 3) for item in expected)
        return len(parsed) == 2 and parsed == target
    except (ValueError, TypeError, ZeroDivisionError, OverflowError):
        return False


__all__ = [
    "check_parametric", "check_proportional", "check_two_planes", "check_relation_class",
    "check_membership", "check_point_pair", "check_number",
]

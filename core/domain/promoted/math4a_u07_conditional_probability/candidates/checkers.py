"""Bounded grading for Math4A unit 7 probability answers."""
from __future__ import annotations

from fractions import Fraction
from math import isqrt
import re

MAX_INPUT_LENGTH = 64
MAX_VECTOR_INPUT_LENGTH = 240
MAX_DIGIT_RUN = 6
# Six-digit numerator and denominator can produce a product just below 10**12.
MAX_RADICAND = 10 ** 12
MAX_NESTING = 3
MAX_OPERATIONS = 8
MAX_TERMS = 4


def _clean_scalar(value):
    text = str(value).strip()
    text = text.replace(r"\(", "").replace(r"\)", "").replace("$", "")
    text = text.replace(r"\left", "").replace(r"\right", "")
    text = text.replace("　", "").replace(" ", "")
    text = text.replace("−", "-").replace("，", ",")
    return text


def _square_free(value):
    """Return (outside, inside) with value = outside**2 * inside."""
    if value < 0:
        raise ValueError("negative radicand")
    if value == 0:
        return 0, 1
    if value > MAX_RADICAND:
        raise ValueError("radicand too large to factor")
    outside = 1
    inside = value
    factor = 2
    while factor * factor <= inside:
        while inside % (factor * factor) == 0:
            inside //= factor * factor
            outside *= factor
        factor += 1
    return outside, inside


class _Radical:
    """Exact value sum of coefficient * sqrt(square-free integer)."""

    def __init__(self, terms=None):
        self.terms = {}
        for radicand, coefficient in (terms or {}).items():
            self._add(radicand, coefficient)

    def _add(self, radicand, coefficient):
        if coefficient == 0:
            return
        total = self.terms.get(radicand, Fraction(0)) + coefficient
        if total == 0:
            self.terms.pop(radicand, None)
        else:
            self.terms[radicand] = total
        if len(self.terms) > MAX_TERMS:
            raise ValueError("too many radical terms")

    @classmethod
    def rational(cls, value):
        return cls({1: Fraction(value)})

    @classmethod
    def root(cls, radicand):
        if radicand.denominator != 1:
            # sqrt(p/q) = sqrt(p*q) / q
            numerator = radicand.numerator * radicand.denominator
            outside, inside = _square_free(numerator)
            return cls({inside: Fraction(outside, radicand.denominator)})
        outside, inside = _square_free(radicand.numerator)
        if radicand == 0:
            return cls()
        return cls({inside: Fraction(outside)})

    def __add__(self, other):
        result = _Radical(self.terms)
        for radicand, coefficient in other.terms.items():
            result._add(radicand, coefficient)
        return result

    def __neg__(self):
        return _Radical({radicand: -coefficient for radicand, coefficient in self.terms.items()})

    def __sub__(self, other):
        return self + (-other)

    def __mul__(self, other):
        result = _Radical()
        for left, left_coefficient in self.terms.items():
            for right, right_coefficient in other.terms.items():
                product = left * right
                outside, inside = _square_free(product)
                result._add(inside, left_coefficient * right_coefficient * outside)
        return result

    def inverse(self):
        if not self.terms:
            raise ValueError("division by zero")
        if len(self.terms) == 1:
            radicand, coefficient = next(iter(self.terms.items()))
            return _Radical({radicand: Fraction(1) / (coefficient * radicand)})
        if len(self.terms) == 2 and 1 in self.terms:
            # Rationalize a + b*sqrt(n).
            rational = self.terms[1]
            radicand = next(key for key in self.terms if key != 1)
            coefficient = self.terms[radicand]
            denominator = rational * rational - coefficient * coefficient * radicand
            if denominator == 0:
                raise ValueError("division by zero")
            conjugate = _Radical({1: rational, radicand: -coefficient})
            return conjugate * _Radical({1: Fraction(1) / denominator})
        raise ValueError("unsupported denominator")

    def __truediv__(self, other):
        return self * other.inverse()

    def __eq__(self, other):
        return isinstance(other, _Radical) and self.terms == other.terms

    def __hash__(self):
        return hash(tuple(sorted(self.terms.items())))


class _BoundedParser:
    """Fixed grammar for nonnegative and signed radical arithmetic.

    expression := term (("+" | "-") term)*
    term       := factor (("*" | "/" | implicit) factor)*
    factor     := ("+" | "-") factor | primary
    primary    := number | radical | fraction | "(" expression ")"
    Powers are rejected. Only a trailing degree marker is accepted.
    """

    def __init__(self, text):
        self.text = text
        self.index = 0
        self.operations = 0
        self.depth = 0
        self.radical_depth = 0

    def parse(self):
        value = self._expression()
        if self.index != len(self.text):
            raise ValueError("trailing input")
        return value

    def _peek(self):
        return self.text[self.index] if self.index < len(self.text) else ""

    def _count(self):
        self.operations += 1
        if self.operations > MAX_OPERATIONS:
            raise ValueError("too many operations")

    def _expression(self):
        value = self._term()
        while self._peek() in {"+", "-"} and self._peek():
            operator = self._peek()
            self.index += 1
            self._count()
            right = self._term()
            value = value + right if operator == "+" else value - right
        return value

    def _starts_primary(self):
        char = self._peek()
        return char.isdigit() or char == "." or char == "(" or self.text.startswith(("sqrt", "\\frac", "\\dfrac", "\\tfrac"), self.index)

    def _term(self):
        value = self._factor()
        while True:
            char = self._peek()
            if char in {"*", "/"}:
                self.index += 1
                self._count()
                right = self._factor()
                value = value * right if char == "*" else value / right
            elif self._starts_primary():
                self._count()
                value = value * self._factor()
            else:
                return value

    def _factor(self):
        if self._peek() in {"+", "-"} and self._peek():
            sign = self._peek()
            self.index += 1
            self._count()
            value = self._factor()
            return value if sign == "+" else -value
        return self._primary()

    def _number(self):
        match = re.match(r"(?:\d+(?:\.\d*)?|\.\d+)", self.text[self.index:])
        if not match:
            raise ValueError("expected number")
        token = match.group(0)
        digits = token.replace(".", "")
        if len(digits) > MAX_DIGIT_RUN:
            raise ValueError("too many digits")
        self.index += len(token)
        return _Radical.rational(Fraction(token))

    def _group(self, opening, closing):
        if not self.text.startswith(opening, self.index):
            raise ValueError("expected group")
        self.index += len(opening)
        self.depth += 1
        if self.depth > MAX_NESTING:
            raise ValueError("nesting too deep")
        value = self._expression()
        if not self.text.startswith(closing, self.index):
            raise ValueError("unclosed group")
        self.index += len(closing)
        self.depth -= 1
        return value

    def _primary(self):
        if self._peek() == "^":
            raise ValueError("powers are not accepted")
        if self.text.startswith("sqrt", self.index):
            if self.radical_depth:
                raise ValueError("nested radical")
            self.index += 4
            self._count()
            self.radical_depth += 1
            try:
                if self._peek() == "{":
                    radicand = self._group("{", "}")
                elif self._peek() == "(":
                    radicand = self._group("(", ")")
                else:
                    radicand = self._number()
            finally:
                self.radical_depth -= 1
            if set(radicand.terms) - {1}:
                raise ValueError("nested radical")
            value = radicand.terms.get(1, Fraction(0))
            if value < 0:
                raise ValueError("negative radicand")
            return _Radical.root(value)
        for command in ("\\frac", "\\dfrac", "\\tfrac"):
            if self.text.startswith(command, self.index):
                self.index += len(command)
                self._count()
                numerator = self._group("{", "}")
                denominator = self._group("{", "}")
                return numerator / denominator
        if self._peek() == "(":
            return self._group("(", ")")
        if self._peek().isdigit() or self._peek() == ".":
            return self._number()
        raise ValueError("unsupported token")


def _normalize_number(value):
    if isinstance(value, bool) or not isinstance(value, (str, int, float, Fraction)):
        raise ValueError("unsupported answer type")
    if isinstance(value, (int, float, Fraction)):
        text = str(value)
    else:
        text = value
    if len(text) > MAX_INPUT_LENGTH:
        raise ValueError("input too long")
    text = _clean_scalar(text)
    text = text.replace("√", r"\sqrt")
    text = text.replace(r"\sqrt[]", r"\sqrt")
    text = re.sub(r"\\sqrt\s*\[\s*\]", r"\\sqrt", text)
    if r"\sqrt[" in text:
        raise ValueError("only square roots are accepted")
    text = text.replace(r"\sqrt", "sqrt")
    text = text.replace(r"\cdot", "*").replace(r"\times", "*").replace("×", "*").replace("÷", "/")
    for suffix in (r"^{\circ}", r"^\circ", "°", "度"):
        if text.endswith(suffix):
            text = text[: -len(suffix)]
            break
    if "^" in text:
        raise ValueError("powers are not accepted")
    if not text or not re.fullmatch(r"[0-9A-Za-z{}()+\-*/.\\]+", text):
        raise ValueError("unsupported characters")
    if any(len(run) > MAX_DIGIT_RUN for run in re.findall(r"\d+", text)):
        raise ValueError("too many digits")
    return text


def parse_number(value):
    return _BoundedParser(_normalize_number(value)).parse()


def check_number(response, expected):
    try:
        return parse_number(response) == parse_number(expected)
    except (ValueError, TypeError, ZeroDivisionError, OverflowError):
        return False


def check_true_false(response, expected):
    text = _clean_scalar(response).upper()
    if text in {"○", "〇", "◯", "O", "對", "正確", "TRUE", "T", "✓"}:
        return expected == "○"
    if text in {"×", "╳", "✕", "✖", "X", "錯", "錯誤", "FALSE", "F", "✗"}:
        return expected == "×"
    return False




def _clean_vector(value):
    text = str(value).strip()
    for source, target in (
        (r"\(", ""), (r"\)", ""), ("$", ""), (r"\left", ""), (r"\right", ""),
        ("　", ""), (" ", ""), (r"\,", ""), ("−", "-"), ("–", "-"),
        ("，", ","), ("（", "("), ("）", ")"), ("；", ";"),
        ("⟨", "("), ("⟩", ")"), ("<", "("), (">", ")"), ("[", "("), ("]", ")"),
    ):
        text = text.replace(source, target)
    return text


def _blank(value):
    return value is None or value == [] or value == {} or (isinstance(value, str) and not value.strip())


def _top_level_groups(text):
    """Split adjacent parenthesized vectors, keeping nested sqrt parentheses inside each vector."""
    groups = []
    depth = 0
    start = None
    between = []
    for index, char in enumerate(text):
        if char == "(":
            if depth == 0:
                if "".join(between).strip(",、或 "):
                    raise ValueError("unexpected text")
                between = []
                start = index
            depth += 1
        elif char == ")":
            depth -= 1
            if depth < 0:
                raise ValueError("unbalanced")
            if depth == 0:
                groups.append(text[start:index + 1])
        elif depth == 0:
            between.append(char)
    if depth or "".join(between).strip(",、或 "):
        raise ValueError("unbalanced or unexpected text")
    return groups


def _enclosed(text):
    """True when the first opening parenthesis closes only at the final character."""
    if not (text.startswith("(") and text.endswith(")")):
        return False
    depth = 0
    for index, char in enumerate(text):
        if char in "({":
            depth += 1
        elif char in ")}":
            depth -= 1
            if depth == 0:
                return index == len(text) - 1
            if depth < 0:
                return False
    return False


def _split_top(text, separators):
    parts = []
    depth = 0
    current = []
    for char in text:
        if char in "({":
            depth += 1
        elif char in ")}":
            depth -= 1
            if depth < 0:
                raise ValueError("unbalanced")
        if char in separators and depth == 0:
            parts.append("".join(current))
            current = []
        else:
            current.append(char)
    if depth:
        raise ValueError("unbalanced")
    parts.append("".join(current))
    return parts


def _strip_label(text):
    text = re.sub(r"^\\overrightarrow\{[A-Za-z]{2}\}=", "", text)
    text = re.sub(r"^(?:\\vec\{[a-z]\}|[A-Za-z])(?:點)?(?:=|為|是|:|：)", "", text)
    return text


def parse_vector(value, dimension=None):
    if not isinstance(value, (str, int, float, list, tuple)) or isinstance(value, bool):
        raise ValueError("unsupported vector")
    if isinstance(value, (list, tuple)):
        if dimension is not None and len(value) != dimension:
            raise ValueError("dimension mismatch")
        return tuple(parse_number(item) for item in value)
    if len(str(value)) > MAX_VECTOR_INPUT_LENGTH:
        raise ValueError("input too long")
    text = _strip_label(_clean_vector(value))
    if _enclosed(text):
        text = text[1:-1]
    if not text:
        raise ValueError("invalid vector")
    pieces = [piece.strip() for piece in _split_top(text, ",")]
    if dimension is None:
        dimension = len(pieces) if len(pieces) in {2, 3} else 1
    if len(pieces) != dimension:
        raise ValueError("dimension mismatch")
    return tuple(parse_number(piece) for piece in pieces)


def check_vector(response, expected, dimension=3):
    try:
        return parse_vector(response, dimension) == parse_vector(expected, dimension)
    except (ValueError, TypeError, ZeroDivisionError, OverflowError):
        return False


def _point_set(value, dimension):
    if isinstance(value, (list, tuple)):
        if len(value) > 6:
            raise ValueError("too many solutions")
        items = list(value)
        if all(not isinstance(item, (list, tuple)) and "," not in str(item) for item in items) and len(items) == dimension:
            items = [items]
    else:
        if not isinstance(value, str) or len(value) > MAX_VECTOR_INPUT_LENGTH:
            raise ValueError("unsupported set")
        text = _clean_vector(value)
        text = text.replace(r"\{", "{").replace(r"\}", "}")
        if text.startswith("{") and text.endswith("}"):
            text = text[1:-1]
        text = re.sub(r"(?:或|或者|and|or)", ";", text)
        items = [item for item in _split_top(text, ";") if item]
        if len(items) == 1 and dimension > 1 and text.count("(") > 1:
            items = _top_level_groups(text)
    parsed = [parse_vector(item, dimension) for item in items]
    if not parsed or len(parsed) != len(set(parsed)):
        raise ValueError("duplicate or empty solution set")
    return frozenset(parsed)


def check_vector_set(response, expected, dimension=3):
    try:
        return _point_set(response, dimension) == _point_set(expected, dimension)
    except (ValueError, TypeError, ZeroDivisionError, OverflowError):
        return False


CHOICE_LABELS = {
    "1": "①", "①": "①", "(1)": "①",
    "2": "②", "②": "②", "(2)": "②",
    "3": "③", "③": "③", "(3)": "③",
    "4": "④", "④": "④", "(4)": "④",
}


def check_choice(response, expected):
    if not isinstance(response, str):
        return False
    text = _clean_scalar(response)
    text = re.sub(r"^(?:選|選擇|選項)", "", text)
    return CHOICE_LABELS.get(text) == CHOICE_LABELS.get(str(expected), str(expected))


MULTI_LABELS = {
    "1": "1", "(1)": "1", "①": "1",
    "2": "2", "(2)": "2", "②": "2",
    "3": "3", "(3)": "3", "③": "3",
    "4": "4", "(4)": "4", "④": "4",
    "5": "5", "(5)": "5", "⑤": "5",
}


def multi_choice_set(value, option_count):
    if isinstance(value, (list, tuple)):
        if len(value) > 8:
            raise ValueError("too many choices")
        tokens = [str(item).strip() for item in value]
    elif isinstance(value, str):
        if len(value) > 80:
            raise ValueError("input too long")
        text = value.strip().replace("（", "(").replace("）", ")").replace("，", ",")
        text = re.sub(r"^(?:選|選擇|選項|答案)", "", text)
        if not text:
            raise ValueError("empty choice")
        if re.fullmatch(r"(?:\(\s*[1-5]\s*\))+", text):
            tokens = re.findall(r"[1-5]", text)
        elif re.fullmatch(r"[①②③④⑤]+", text):
            tokens = list(text)
        else:
            tokens = [item.strip() for item in re.split(r"[,、;；\s和與及]+", text) if item.strip()]
            # Compact digit strings such as 1245 list one option per digit.
            if len(tokens) == 1 and re.fullmatch(r"[1-5]{2,5}", tokens[0]):
                tokens = list(tokens[0])
    else:
        raise ValueError("unsupported choice")
    labels = []
    for token in tokens:
        label = MULTI_LABELS.get(token)
        if label is None or int(label) > option_count:
            raise ValueError("unknown option")
        labels.append(label)
    if not labels or len(labels) != len(set(labels)):
        raise ValueError("empty or duplicate option")
    return frozenset(labels)


def check_multi_choice(response, expected, option_count):
    try:
        return multi_choice_set(response, option_count) == multi_choice_set(expected, option_count)
    except (ValueError, TypeError):
        return False


CLASSIFICATION_ALIASES = {
    "isosceles": {
        "isosceles",
        "至少有兩邊相等的三角形",
        "至少有兩邊相等的三角形(含正三角形)",
        "至少兩邊相等的三角形",
        "至少兩邊相等的三角形(含正三角形)",
        "等腰三角形",
        "等腰三角形(含正三角形)",
        "等腰三角形或正三角形",
        "等腰三角形(包括正三角形)",
        "等腰三角形含正三角形",
    },
}


def check_classification(response, expected):
    if not isinstance(response, str) or len(response) > 80:
        return False
    text = re.sub(r"\s+", "", response).replace("（", "(").replace("）", ")")
    text = text.replace("△ABC", "").replace("三角形ABC", "")
    text = re.sub(r"^(?:是|為|為一|是一|為一個|是一個)", "", text)
    text = text.rstrip("。.")
    if text.startswith(("不", "非")):
        return False
    accepted = CLASSIFICATION_ALIASES.get(expected, {expected})
    return text in accepted


def check_relation(response, expected, expression):
    if not isinstance(response, (str, int, float, Fraction)) or isinstance(response, bool):
        return False
    if check_number(response, expected):
        return True
    if not isinstance(response, str):
        return False
    text = _clean_scalar(response)
    if text.count("=") != 1:
        return False
    left, right = text.split("=")
    wanted = _clean_scalar(expression)

    def canonical(value):
        value = value.replace("*", "")
        terms = re.findall(r"[+-]?[^+-]+", value)
        normalized = []
        for term in terms:
            match = re.fullmatch(r"([+-]?)(\d*)([a-z])", term)
            if not match:
                return None
            sign, coefficient, variable = match.groups()
            normalized.append((variable, ("-" if sign == "-" else "") + (coefficient or "1")))
        return tuple(sorted(normalized))

    if canonical(left) == canonical(wanted):
        return check_number(right, expected)
    if canonical(right) == canonical(wanted):
        return check_number(left, expected)
    return False


def check_vertex(response, expected):
    text = _clean_scalar(response)
    text = re.sub(r"(?:頂點|點)", "", text)
    return bool(re.fullmatch(r"[A-Za-z]", text)) and text.upper() == str(expected).upper()


def check_yes_no(response, expected):
    text = _clean_scalar(response)
    if text in {"是", "共線", "YES", "Yes", "yes"}:
        return expected == "是"
    if text in {"否", "不共線", "不是", "NO", "No", "no"}:
        return expected == "否"
    return False


def _submitted_parts(parts, response):
    if isinstance(response, dict):
        return dict(response)
    if len(parts) == 1 and isinstance(response, (str, list, tuple, int, float)):
        return {parts[0]["key"]: response}
    if isinstance(response, (list, tuple)) and len(response) == len(parts) and all(
            part.get("checker") != "multi_choice" for part in parts):
        return {part["key"]: value for part, value in zip(parts, response)}
    return {}


def _strip_percent(value):
    text = str(value).strip()
    for suffix in (r"\%", "%", "％"):
        if text.endswith(suffix):
            return text[: -len(suffix)].strip(), True
    return text, False


def check_probability(response, expected):
    if isinstance(response, bool) or not isinstance(response, (str, int, float, Fraction)):
        return False
    text, percent = _strip_percent(response)
    try:
        value = parse_number(text)
        target = parse_number(expected)
        if percent:
            value = value / _Radical.rational(100)
        if set(value.terms) - {1} or set(target.terms) - {1}:
            return False
        number = value.terms.get(1, Fraction(0))
        return 0 <= number <= 1 and value == target
    except (ValueError, TypeError, ZeroDivisionError, OverflowError):
        return False


def check_quantity(response, expected, *, percent_value=False):
    if isinstance(response, bool) or not isinstance(response, (str, int, float, Fraction)):
        return False
    text = str(response).strip()
    text = re.sub(r"^(?:x|n)\s*=\s*", "", text)
    text = text.replace(",", "").replace("，", "")
    text = re.sub(r"(?:元|次)$", "", text).strip()
    text, percent = _strip_percent(text)
    if percent and not percent_value:
        return False
    if percent_value:
        text = re.sub(r"^x\s*=\s*", "", text)
    return check_number(text, expected)


def _expression_value(text, n):
    import sympy

    text = str(text).strip()
    if len(text) > 160:
        raise ValueError("expression too long")
    text = text.replace(r"\(", "").replace(r"\)", "").replace("$", "")
    text = text.replace(r"\left", "").replace(r"\right", "")
    text = text.replace(" ", "").replace("　", "")
    text = text.replace("−", "-").replace(r"\cdot", "*").replace(r"\times", "*").replace("×", "*")
    text = re.sub(r"^(?:p_\{?n\}?|pₙ)=", "", text)
    previous = None
    while previous != text:
        previous = text
        text = re.sub(r"\\[dt]?frac\{([^{}]+)\}\{([^{}]+)\}", r"((\1)/(\2))", text)
    text = text.replace("{", "(").replace("}", ")")
    text = text.replace("^", "**")
    if not re.fullmatch(r"[0-9nN()+\-*/.]+", text):
        raise ValueError("unsupported expression")
    if any(len(run) > 4 for run in re.findall(r"\d+", text)):
        raise ValueError("number too long")
    symbol = sympy.Symbol("n", integer=True, positive=True)
    expression = sympy.sympify(text.replace("N", "n"), locals={"n": symbol}, evaluate=True, rational=True)
    if expression.free_symbols - {symbol}:
        raise ValueError("unexpected symbol")
    return sympy.simplify(expression.subs(symbol, n)), expression, symbol


def check_expression(response, expected):
    if not isinstance(response, str):
        return False
    try:
        import sympy

        _student_value, student, symbol = _expression_value(response, 1)
        _target_value, target, _symbol = _expression_value(expected, 1)
        if symbol not in student.free_symbols:
            return False
        return sympy.simplify(student - target) == 0
    except Exception:
        return False


def _match(part, value):
    checker = part["checker"]
    expected = part["answer"]
    dimension = int(part.get("dimension", 3))
    if checker == "number":
        return check_probability(value, expected)
    if checker == "quantity":
        return check_quantity(value, expected, percent_value=bool(part.get("percent_value")))
    if checker == "expression":
        return check_expression(value, expected)
    if checker == "radical":
        return isinstance(value, (str, int, float, Fraction)) and not isinstance(value, bool) and check_number(value, expected)
    if checker == "vector":
        return check_vector(value, expected, dimension)
    if checker == "vector_set":
        return check_vector_set(value, expected, dimension)
    if checker == "true_false":
        return isinstance(value, str) and check_true_false(value, expected)
    if checker == "yes_no":
        return isinstance(value, str) and check_yes_no(value, expected)
    if checker == "vertex":
        return isinstance(value, str) and check_vertex(value, expected)
    if checker == "choice":
        return check_choice(value, expected)
    if checker == "multi_choice":
        return check_multi_choice(value, expected, len(part.get("choices") or []))
    if checker == "classification":
        return check_classification(value, expected)
    if checker == "relation":
        return check_relation(value, expected, part.get("expression", ""))
    if checker == "plane_equation":
        return isinstance(value, str) and check_plane(value, part.get("plane") or [])
    if checker == "normal_vector":
        return check_normal(value, part.get("normal") or [])
    return False


MAX_PLANE_LENGTH = 240
MAX_PLANE_OPERATIONS = 80


def _plane_text(value):
    text = str(value).strip()
    if len(text) > MAX_PLANE_LENGTH:
        raise ValueError("input too long")
    for source, target in (
        (r"\(", ""), (r"\)", ""), ("$", ""), (r"\left", ""), (r"\right", ""),
        (r"\,", ""), ("　", ""), (" ", ""), ("−", "-"), ("–", "-"),
        ("（", "("), ("）", ")"), ("＝", "="), (r"\cdot", "*"), (r"\times", "*"),
        ("×", "*"), ("·", "*"),
    ):
        text = text.replace(source, target)
    text = re.sub(r"\\(?:d|t)?frac\{([^{}]+)\}\{([^{}]+)\}", r"((\1)/(\2))", text)
    text = re.sub(r"^(?:平面)?(?:[A-Za-z](?:_\{?\d\}?)?)?(?:的方程式)?(?::|：)", "", text)
    text = re.sub(r"^E(?:_\{?\d\}?)?:", "", text)
    if any(len(run) > MAX_DIGIT_RUN for run in re.findall(r"\d+", text)):
        raise ValueError("too many digits")
    if not text or not re.fullmatch(r"[0-9xyzXYZ+\-*/().=]+", text):
        raise ValueError("unsupported characters")
    return text.lower()


class _Linear:
    """A linear polynomial a*x + b*y + c*z + d."""

    def __init__(self, x=0, y=0, z=0, constant=0):
        self.c = [Fraction(x), Fraction(y), Fraction(z), Fraction(constant)]

    @property
    def constant_only(self):
        return all(value == 0 for value in self.c[:3])

    def __add__(self, other):
        return _Linear(*(a + b for a, b in zip(self.c, other.c)))

    def __neg__(self):
        return _Linear(*(-value for value in self.c))

    def __sub__(self, other):
        return self + (-other)

    def __mul__(self, other):
        if self.constant_only:
            return _Linear(*(other_value * self.c[3] for other_value in other.c))
        if other.constant_only:
            return _Linear(*(value * other.c[3] for value in self.c))
        raise ValueError("nonlinear product")

    def __truediv__(self, other):
        if not other.constant_only or other.c[3] == 0:
            raise ValueError("division must use a nonzero constant")
        return _Linear(*(value / other.c[3] for value in self.c))


class _PlaneParser:
    def __init__(self, text):
        self.text = text
        self.index = 0
        self.operations = 0
        self.depth = 0

    def _peek(self):
        return self.text[self.index] if self.index < len(self.text) else ""

    def _count(self):
        self.operations += 1
        if self.operations > MAX_PLANE_OPERATIONS:
            raise ValueError("too many operations")

    def expression(self):
        value = self.term()
        while self._peek() in {"+", "-"}:
            operator = self._peek()
            self.index += 1
            self._count()
            right = self.term()
            value = value + right if operator == "+" else value - right
        return value

    def term(self):
        value = self.factor()
        while True:
            char = self._peek()
            if char in {"*", "/"}:
                self.index += 1
                self._count()
                right = self.factor()
                value = value * right if char == "*" else value / right
            elif char and (char.isdigit() or char == "." or char in "xyz("):
                self._count()
                value = value * self.factor()
            else:
                return value

    def factor(self):
        if self._peek() in {"+", "-"}:
            sign = self._peek()
            self.index += 1
            value = self.factor()
            return value if sign == "+" else -value
        char = self._peek()
        if char == "(":
            self.index += 1
            self.depth += 1
            if self.depth > MAX_NESTING + 2:
                raise ValueError("nesting too deep")
            value = self.expression()
            if self._peek() != ")":
                raise ValueError("unclosed group")
            self.index += 1
            self.depth -= 1
            return value
        if char in "xyz":
            self.index += 1
            return _Linear(**{char: 1})
        match = re.match(r"(?:\d+(?:\.\d*)?|\.\d+)", self.text[self.index:])
        if not match:
            raise ValueError("expected term")
        self.index += len(match.group(0))
        return _Linear(constant=Fraction(match.group(0)))


def parse_plane(value):
    if not isinstance(value, str):
        raise ValueError("plane equation must be text")
    text = _plane_text(value)
    if text.count("=") != 1:
        raise ValueError("plane equation needs one equals sign")
    left, right = text.split("=")
    if not left or not right:
        raise ValueError("empty side")
    sides = []
    for side in (left, right):
        parser = _PlaneParser(side)
        polynomial = parser.expression()
        if parser.index != len(side):
            raise ValueError("trailing input")
        sides.append(polynomial)
    result = sides[0] - sides[1]
    if result.constant_only:
        raise ValueError("equation has no variable")
    # Store a*x + b*y + c*z = d.
    return tuple(result.c[:3]) + (-result.c[3],)


def check_plane(response, expected):
    try:
        student = parse_plane(response)
        target = tuple(Fraction(value) for value in expected)
        if len(target) != 4 or all(value == 0 for value in target[:3]):
            return False
        return all(
            student[i] * target[j] == student[j] * target[i]
            for i in range(4) for j in range(i + 1, 4)
        )
    except (ValueError, TypeError, ZeroDivisionError, OverflowError):
        return False


def check_normal(response, expected):
    try:
        if isinstance(response, str):
            text = response.strip()
            text = re.sub(r"^(?:\\vec\{n\}|\\overrightarrow\{n\}|法向量|n)\s*(?:=|為|是|:|：)?\s*", "", text)
            response = text
        student = parse_vector(response, 3)
        target = []
        for value in expected:
            parsed = parse_number(value)
            if set(parsed.terms) - {1}:
                return False
            target.append(parsed.terms.get(1, Fraction(0)))
        if len(target) != 3 or all(not value.terms for value in student):
            return False
        values = [item.terms.get(1, Fraction(0)) if set(item.terms) <= {1} else None for item in student]
        if any(value is None for value in values):
            return False
        return all(values[i] * target[j] == values[j] * target[i] for i in range(3) for j in range(i + 1, 3))
    except (ValueError, TypeError, ZeroDivisionError, OverflowError):
        return False


def grade_details(question, response):
    if question.get("graded") is False or question.get("auto_graded") is False:
        return None, []
    parts = [part for part in (question.get("answer_contract") or {}).get("parts", []) if part.get("scored", True)]
    if not isinstance(response, (str, dict, list, tuple, int, float)) or len(str(response)) > 2048:
        return False, []
    submitted = _submitted_parts(parts, response)
    groups = {}
    for part in parts:
        if part.get("unordered_group"):
            groups.setdefault(part["unordered_group"], []).append(part)
    assignment = {}
    for members in groups.values():
        values = [submitted.get(part["key"]) for part in members]
        expected = [part["answer"] for part in members]
        dimension = int(members[0].get("dimension", 3))
        unused = list(range(len(expected)))
        for part, value in zip(members, values):
            if _blank(value):
                assignment[part["key"]] = "missing_part"
                continue
            found = None
            for index in unused:
                try:
                    if dimension == 1:
                        same = isinstance(value, (str, int, float, Fraction)) and not isinstance(value, bool) and (
                            check_number(value, expected[index])
                            or (bool(part.get("expression")) and check_relation(value, expected[index], part["expression"]))
                        )
                    else:
                        same = parse_vector(value, dimension) == parse_vector(expected[index], dimension)
                    if same:
                        found = index
                        break
                except (ValueError, TypeError, ZeroDivisionError, OverflowError):
                    break
            if found is None:
                assignment[part["key"]] = "incorrect"
            else:
                unused.remove(found)
                assignment[part["key"]] = "correct"
    details = []
    for part in parts:
        value = submitted.get(part["key"])
        if part["key"] in assignment:
            reason = assignment[part["key"]]
        elif _blank(value):
            reason = "missing_part"
        elif _match(part, value):
            reason = "correct"
        else:
            reason = "incorrect"
        details.append({"key": part["key"], "label": part["label"], "correct": reason == "correct", "reason": reason})
    extra = set(submitted) - {part["key"] for part in parts}
    correct = bool(details) and not extra and all(item["correct"] for item in details)
    return correct, details

"""Bounded exact checker for the Unit 8 plane-vector candidate.

The parser accepts a small arithmetic grammar: integers, decimals, fractions,
square roots of integers, signed values, and MathLive commands. It does not
call eval, exec, sympify, or a general expression evaluator.
"""
from __future__ import annotations

import re
from fractions import Fraction
from math import gcd, isqrt
from unicodedata import normalize


class ParseError(ValueError):
    pass


MAX_INPUT = 500
MAX_RADICAND = 10_000_000
MAX_BITS = 192
MAX_DEPTH = 18
MAX_RADICAL_TERMS = 16


def _normalize(text: str) -> str:
    if not isinstance(text, str):
        raise ParseError("text required")
    if len(text) > MAX_INPUT:
        raise ParseError("submission too long")
    s = normalize("NFKC", text)
    replacements = {
        "−": "-", "–": "-", "—": "-", "﹣": "-",
        "（": "(", "）": ")", "［": "[", "］": "]", "｛": "{", "｝": "}",
        "，": ",", "；": ";", "：": ":", "、": ",",
        "≤": "<=", "≥": ">=", "≦": "<=", "≧": ">=",
        "＜": "<", "＞": ">", "√": "sqrt",
        "×": "*", "·": "*",
    }
    for old, new in replacements.items():
        s = s.replace(old, new)
    s = s.replace(r"\left", "").replace(r"\right", "")
    s = s.replace(r"\dfrac", r"\frac").replace(r"\tfrac", r"\frac")
    s = s.replace(r"\leq", "<=").replace(r"\le", "<=").replace(r"\geq", ">=").replace(r"\ge", ">=")
    s = s.replace(r"\cdot", "*").replace(r"\times", "*")
    s = s.replace(r"\sqrt", "sqrt")
    s = s.replace(r"\overrightarrow", "vec").replace(r"\vec", "vec")
    s = s.replace(r"\{", "{").replace(r"\}", "}")
    s = s.replace("$", "").replace(r"\(", "").replace(r"\)", "")
    s = s.replace(r"\,", "").replace(r"\;", "").replace(r"\!", "").replace(r"\ ", " ")
    s = re.sub(r"\\frac\s*", "frac", s)
    s = s.replace("或", ",")
    return s.strip()


def _split_top(text: str, separators) -> list[str]:
    parts = []
    depth = 0
    start = 0
    index = 0
    while index < len(text):
        char = text[index]
        if char in "([{":
            depth += 1
        elif char in ")]}":
            depth -= 1
            if depth < 0:
                raise ParseError("unbalanced group")
        if depth == 0:
            matched = next((sep for sep in separators if text.startswith(sep, index)), None)
            if matched:
                parts.append(text[start:index])
                index += len(matched)
                start = index
                continue
        index += 1
    if depth != 0:
        raise ParseError("unbalanced group")
    parts.append(text[start:])
    return parts


class _Parser:
    def __init__(self, text: str, depth=0):
        if depth>MAX_DEPTH:
            raise ParseError("expression nesting too deep")
        self.depth=depth
        self.s = re.sub(r"\s+", "", text)
        self.i = 0

    def peek(self):
        return self.s[self.i] if self.i < len(self.s) else ""

    def parse(self):
        value = self.expr()
        if self.i != len(self.s):
            raise ParseError("unexpected trailing input")
        return value

    def expr(self):
        value = self.term()
        while self.peek() in ("+", "-") and self.peek():
            op = self.peek()
            self.i += 1
            right = self.term()
            value = _add(value, right if op == "+" else _neg(right))
        return value

    def term(self):
        value = self.unary()
        while True:
            if self.peek() == "*":
                self.i += 1
                value = _mul(value, self.unary())
            elif self.peek() == "/":
                self.i += 1
                value = _div(value, self.unary())
            elif self._starts_factor():
                value = _mul(value, self.unary())
            else:
                return value

    def _starts_factor(self):
        char = self.peek()
        if char in ("(",) or char.isdigit() or char == ".":
            return True
        return self.s.startswith("sqrt", self.i) or self.s.startswith("frac", self.i)

    def unary(self):
        negative=False
        while self.peek() in ("+","-"):
            if self.peek()=="-":
                negative=not negative
            self.i+=1
        value=self.atom()
        return _neg(value) if negative else value

    def group(self, opener, closer):
        if self.peek() != opener:
            raise ParseError("expected group")
        self.i += 1
        start = self.i
        depth = 1
        while self.i < len(self.s):
            char = self.s[self.i]
            if char == opener:
                depth += 1
            elif char == closer:
                depth -= 1
                if depth == 0:
                    content = self.s[start:self.i]
                    self.i += 1
                    return content
            self.i += 1
        raise ParseError("unclosed group")

    def atom(self):
        if self.s.startswith("frac", self.i):
            self.i += 4
            numerator = self.group("{", "}")
            denominator = self.group("{", "}")
            return _div(_Parser(numerator,self.depth+1).parse(), _Parser(denominator,self.depth+1).parse())
        if self.s.startswith("sqrt", self.i):
            self.i += 4
            if self.peek() == "{":
                content = self.group("{", "}")
            elif self.peek() == "(":
                content = self.group("(", ")")
            else:
                match = re.match(r"\d+", self.s[self.i:])
                if not match:
                    raise ParseError("radical argument required")
                content = match.group(0)
                self.i += len(content)
            inner = _Parser(content,self.depth+1).parse()
            return _sqrt(inner)
        if self.peek() == "(":
            content = self.group("(", ")")
            return _Parser(content,self.depth+1).parse()
        if self.peek() == "{":
            content = self.group("{", "}")
            return _Parser(content,self.depth+1).parse()
        match = re.match(r"(?:\d+(?:\.\d*)?|\.\d+)", self.s[self.i:])
        if not match:
            raise ParseError("number required")
        token = match.group(0)
        self.i += len(token)
        return _bounded((Fraction(token), {}))


# A value is (rational coefficient, {radicand: rational coefficient}).
def _bounded(value):
    constant,radicals=value
    if (len(radicals)>MAX_RADICAL_TERMS or
            any(max(abs(c.numerator).bit_length(),c.denominator.bit_length())>MAX_BITS
                for c in (constant,*radicals.values()))):
        raise ParseError("expression outside supported exact arithmetic bounds")
    return constant,radicals

def _add(left, right):
    rational = left[0] + right[0]
    radicals = dict(left[1])
    for key, value in right[1].items():
        radicals[key] = radicals.get(key, Fraction(0)) + value
        if radicals[key] == 0:
            del radicals[key]
    return _bounded((rational, radicals))


def _neg(value):
    return -value[0], {key: -coefficient for key, coefficient in value[1].items()}


def _mul(left, right):
    result=(left[0]*right[0], {})
    for root,coefficient in left[1].items():
        if right[0]:
            result=_add(result,(Fraction(0),{root:coefficient*right[0]}))
    for root,coefficient in right[1].items():
        if left[0]:
            result=_add(result,(Fraction(0),{root:coefficient*left[0]}))
    for left_root,left_coef in left[1].items():
        for right_root,right_coef in right[1].items():
            factor=gcd(left_root,right_root)
            radicand=(left_root//factor)*(right_root//factor)
            if radicand>MAX_RADICAND:
                raise ParseError("radical outside supported exact range")
            value=left_coef*right_coef*factor
            delta=(value,{}) if radicand==1 else (Fraction(0),{radicand:value})
            result=_add(result,delta)
    return _bounded(result)


def _div(left, right):
    if right[0] and not right[1]:
        return _bounded((left[0]/right[0],{key:coefficient/right[0] for key,coefficient in left[1].items()}))
    if not right[0] and len(right[1])==1:
        root,coefficient=next(iter(right[1].items()))
        return _mul(left,(Fraction(0),{root:1/(coefficient*root)}))
    raise ParseError("divisor must be a nonzero rational or one radical")


def _sqrt(value):
    if value[1] or value[0] < 0 or value[0].denominator != 1:
        raise ParseError("radical argument must be a nonnegative integer")
    number = value[0].numerator
    if number > MAX_RADICAND:
        raise ParseError("radical outside supported exact range")
    root=isqrt(number)
    if root*root==number:
        return Fraction(root), {}
    outside = 1
    inside = number
    factor = 2
    while factor * factor <= inside:
        while inside % (factor * factor) == 0:
            inside //= factor * factor
            outside *= factor
        factor += 1
    if inside == 1:
        return Fraction(outside), {}
    return Fraction(0), {inside: Fraction(outside)}


def parse_number(text) -> tuple[Fraction, dict]:
    if isinstance(text, bool) or text is None:
        raise ParseError("number required")
    if isinstance(text, (int, Fraction)):
        return _bounded((Fraction(text), {}))
    s = _normalize(str(text))
    s = re.sub(r"^[A-Za-z]\s*=\s*", "", s).strip()
    if not s or "=" in s:
        raise ParseError("single numeric value required")
    return _Parser(s).parse()


def numbers_equal(left, right) -> bool:
    a = parse_number(left) if not (isinstance(left, tuple) and len(left) == 2 and isinstance(left[0], Fraction)) else left
    b = parse_number(right) if not (isinstance(right, tuple) and len(right) == 2 and isinstance(right[0], Fraction)) else right
    return a == b


def scalar_equal(submitted, expected) -> bool:
    try:
        return numbers_equal(submitted, str(expected))
    except (ParseError, ValueError, ArithmeticError, TypeError):
        return False


def _strip_outer_pair(text: str) -> str:
    s = text.strip()
    if len(s) >= 2 and s[0] == "(" and s[-1] == ")":
        inner = s[1:-1]
        depth = 0
        for char in inner:
            if char == "(":
                depth += 1
            elif char == ")":
                depth -= 1
                if depth < 0:
                    return s
        if depth == 0:
            return inner
    return s


def parse_pair(submitted):
    if isinstance(submitted, dict):
        if set(submitted) != {"x", "y"} and set(submitted) != {"0", "1"}:
            raise ParseError("ordered pair fields required")
        if set(submitted) == {"x", "y"}:
            return parse_number(submitted["x"]), parse_number(submitted["y"])
        return parse_number(submitted["0"]), parse_number(submitted["1"])
    if isinstance(submitted, (list, tuple)):
        if len(submitted) != 2:
            raise ParseError("ordered pair needs two coordinates")
        return parse_number(submitted[0]), parse_number(submitted[1])
    s = _normalize(str(submitted))
    s = re.sub(r"^(?:\\?overrightarrow|vec)?\s*\{?[A-Za-z]{1,3}\}?\s*=\s*", "", s)
    s = re.sub(r"^[A-Za-z]\s*=\s*", "", s).strip()
    s = _strip_outer_pair(s)
    parts = _split_top(s, [",", ";"])
    if len(parts) != 2 or any(not part.strip() for part in parts):
        raise ParseError("ordered pair needs exactly two coordinates")
    return parse_number(parts[0]), parse_number(parts[1])


def pair_equal(submitted, expected) -> bool:
    try:
        got = parse_pair(submitted)
        want = parse_pair(expected)
        return got == want
    except (ParseError, ValueError, ArithmeticError, TypeError):
        return False


def _extract_pairs(text: str) -> list:
    s = _normalize(text)
    s = s.strip()
    if s.startswith("{") and s.endswith("}"):
        s = s[1:-1].strip()
    if not s:
        raise ParseError("empty set")
    pairs = []
    index = 0
    # Prefer parenthesized pairs so commas inside a pair remain coordinates.
    while index < len(s):
        while index < len(s) and s[index] in " ,;":
            index += 1
        if index >= len(s):
            break
        if s[index] != "(":
            raise ParseError("each point must be an ordered pair in parentheses")
        depth = 0
        start = index
        while index < len(s):
            if s[index] == "(":
                depth += 1
            elif s[index] == ")":
                depth -= 1
                if depth == 0:
                    index += 1
                    break
            index += 1
        if depth != 0:
            raise ParseError("unclosed point")
        pairs.append(parse_pair(s[start:index]))
        while index < len(s) and s[index] in " ":
            index += 1
        if index < len(s):
            if s[index] not in ",;":
                raise ParseError("points must be separated")
            index += 1
            rest = s[index:].strip(" ,;")
            if not rest:
                raise ParseError("trailing separator")
    return pairs


def point_set_equal(submitted, expected) -> bool:
    try:
        if isinstance(submitted, (list, tuple)):
            got = [parse_pair(item) for item in submitted]
        else:
            got = _extract_pairs(str(submitted))
        want = [parse_pair(item) for item in expected]
        if len(got) != len(want) or len(got) != 2:
            return False
        if got[0] == got[1] or want[0] == want[1]:
            return False
        return sorted(got, key=lambda item: (item[0][0], item[1][0], str(item))) == sorted(
            want, key=lambda item: (item[0][0], item[1][0], str(item))
        )
    except (ParseError, ValueError, ArithmeticError, TypeError):
        return False


_SYMBOL = re.compile(r"(?:vec\s*)?(?:\{([ab])\}|([ab]))")


def parse_linear_expression(text, symbols=("a", "b"), _depth=0):
    if _depth>MAX_DEPTH:
        raise ParseError("vector expression nesting too deep")
    if isinstance(text,dict):
        if not text or not set(text)<=set(symbols):
            raise ParseError("unexpected vector symbols")
        return {symbol:parse_number(text.get(symbol,0)) for symbol in symbols}
    if not isinstance(text,str):
        raise ParseError("expression text required")
    s = _normalize(text)
    s = re.sub(r"^(?:\\?overrightarrow|vec)?\s*\{?[A-Z]{1,3}\}?\s*=\s*", "", s)
    s = re.sub(r"\s+", "", s)
    if not s:
        raise ParseError("empty expression")
    if not any(symbol in s for symbol in symbols):
        raise ParseError("vector symbols required")
    # Insert separators before signed terms outside groups.
    terms = []
    depth = 0
    start = 0
    for index, char in enumerate(s):
        if char in "({":
            depth += 1
        elif char in ")}":
            depth -= 1
        elif char in "+-" and index > start and depth == 0 and s[index - 1] not in "+-*/^(":
            terms.append(s[start:index])
            start = index
    terms.append(s[start:])
    coefficients = {symbol: (Fraction(0), {}) for symbol in symbols}
    for term in terms:
        if not term:
            raise ParseError("empty term")
        token=term[1:] if term.startswith(("+","-")) else term
        sign=-1 if term.startswith("-") else 1
        if token.startswith(("frac{","(")):
            parser=_Parser(token)
            if token.startswith("frac{"):
                parser.i=4
                numerator=parser.group("{","}")
                denominator=parser.group("{","}")
                if parser.i!=len(token):
                    raise ParseError("unexpected input after vector fraction")
            else:
                numerator=parser.group("(",")")
                if parser.peek()!="/":
                    raise ParseError("grouped vector must be divided by a scalar")
                denominator=token[parser.i+1:]
            divisor=parse_number(denominator)
            if divisor[1] or divisor[0]==0:
                raise ParseError("vector denominator must be nonzero rational")
            grouped=parse_linear_expression(numerator,symbols,_depth+1)
            for symbol,value in grouped.items():
                coefficients[symbol]=_add(coefficients[symbol],_mul(value,(Fraction(sign)/divisor[0],{})))
            continue
        matches = list(_SYMBOL.finditer(term))
        if len(matches) != 1:
            raise ParseError("each term must contain exactly one vector symbol")
        match = matches[0]
        symbol = match.group(1) or match.group(2)
        if symbol not in coefficients:
            raise ParseError("unexpected vector symbol")
        before = term[:match.start()]
        after = term[match.end():]
        if before.startswith("vec"):
            before = before[3:]
        if before.endswith("*") and after.startswith("*"):
            raise ParseError("unexpected multiplication marks around vector")
        before,after=before.removesuffix("*"),after.removeprefix("*")
        if after.startswith("/") and before in ("","+","-"):
            before+="1"
        coefficient_text=before+after
        if coefficient_text in ("", "+"):
            coefficient = (Fraction(1), {})
        elif coefficient_text == "-":
            coefficient = (Fraction(-1), {})
        else:
            coefficient = _Parser(coefficient_text).parse()
        coefficients[symbol] = _add(coefficients[symbol], coefficient)
    return coefficients


def linear_expression_equal(submitted, expected, symbols=("a", "b")) -> bool:
    try:
        return parse_linear_expression(submitted, symbols) == parse_linear_expression(expected, symbols)
    except (ParseError, ValueError, ArithmeticError, TypeError):
        return False


def parse_ratio(submitted):
    if isinstance(submitted, (list, tuple)):
        if len(submitted) != 2:
            raise ParseError("ratio needs two parts")
        parts = list(submitted)
    else:
        s = _normalize(str(submitted))
        s = re.sub(r"^[^=]*=", "", s).strip() if s.count("=") == 1 else s
        parts = _split_top(s, [":"]) if ":" in s else _split_top(s, ["/"])
        if len(parts) != 2:
            raise ParseError("ratio needs two parts")
    values = [parse_number(part) for part in parts]
    if any(value[1] or value[0] <= 0 for value in values):
        raise ParseError("ratio parts must be positive rational numbers")
    return values[0][0], values[1][0]


def ratio_equal(submitted, expected) -> bool:
    try:
        left, right = parse_ratio(submitted)
        want_left, want_right = parse_ratio(expected)
        return left * want_right == right * want_left
    except (ParseError, ValueError, ArithmeticError, TypeError):
        return False


def _interval(text: str, variable: str):
    s = re.sub(r"\s+", "", _normalize(text))
    s = re.sub(rf"^{variable}(?:in|=|:)", "", s)
    if len(s) >= 3 and s[0] in "[(" and s[-1] in "])":
        parts = _split_top(s[1:-1], [",", ";"])
        if len(parts) != 2:
            raise ParseError("interval needs two endpoints")
        low = parse_number(parts[0])
        high = parse_number(parts[1])
        if low[1] or high[1] or low[0] > high[0]:
            raise ParseError("invalid interval")
        return low[0], s[0] == "[", high[0], s[-1] == "]"
    relation = re.fullmatch(
        rf"(.+?)(<=|<){variable}(<=|<)(.+)", s
    )
    if relation:
        low = parse_number(relation.group(1))
        high = parse_number(relation.group(4))
        return low[0], relation.group(2) == "<=", high[0], relation.group(3) == "<="
    relation = re.fullmatch(rf"{variable}(>=|>)(.+)", s)
    if relation:
        raise ParseError("one-sided range is incomplete")
    raise ParseError("closed interval or inequality required")


def interval_equal(submitted, expected, variable="x") -> bool:
    try:
        return _interval(str(submitted), variable) == _interval(str(expected), variable)
    except (ParseError, ValueError, ArithmeticError, TypeError):
        return False


def _choice_tokens(value) -> list[str]:
    if isinstance(value, (list, tuple, set)):
        raw = [normalize("NFKC", str(item)).strip() for item in value]
    else:
        text = normalize("NFKC", str(value)).strip()
        if not text:
            return []
        token = r"(?:\([1-5]\)|[1-5]|[①②③④⑤])"
        if not re.fullmatch(rf"{token}(?:(?:[\s,;、，和與及]+{token})|(?<=\))\([1-5]\))*", text):
            return []
        raw = re.findall(token, text)
    circled = {"①": "1", "②": "2", "③": "3", "④": "4", "⑤": "5"}
    tokens = []
    for item in raw:
        item = circled.get(item, item).strip("()")
        if not re.fullmatch(r"[1-5]", item):
            return []
        tokens.append(item)
    return tokens


def multi_choice_equal(submitted, expected) -> bool:
    tokens = _choice_tokens(submitted)
    if not tokens or len(tokens) != len(set(tokens)):
        return False
    return sorted(tokens) == sorted(str(item) for item in expected)


def true_false_equal(submitted, expected: str) -> bool:
    text = normalize("NFKC", str(submitted)).strip()
    if expected == "○":
        return text in {"○", "O", "o", "〇", "◯", "對", "正確", "true", "True"}
    if expected == "×":
        return text in {"×", "X", "x", "╳", "✕", "✖", "錯", "錯誤", "false", "False"}
    return False


def yes_no_equal(submitted, expected: str) -> bool:
    text = normalize("NFKC", str(submitted)).strip()
    if expected == "是":
        return text in {"是", "是的", "yes", "Yes", "YES", "平行"}
    if expected == "否":
        return text in {"否", "不是", "no", "No", "NO", "不平行"}
    return False


def check_part(kind: str, submitted, expected, part: dict | None = None) -> bool:
    part = part or {}
    if kind in {"manual_drawing", "manual_proof"}:
        return False
    if submitted is None or (isinstance(submitted, str) and not submitted.strip()):
        return False
    if kind == "scalar":
        return scalar_equal(submitted, expected)
    if kind in {"vector", "coordinate"}:
        return pair_equal(submitted, expected)
    if kind == "point_set":
        return point_set_equal(submitted, expected)
    if kind == "linear_expression":
        return linear_expression_equal(submitted, expected, tuple(part.get("symbols", ("a", "b"))))
    if kind == "ratio":
        return ratio_equal(submitted, expected)
    if kind == "interval":
        return interval_equal(submitted, expected, part.get("variable", "x"))
    if kind == "multi_choice":
        return multi_choice_equal(submitted, expected)
    if kind == "true_false":
        return true_false_equal(submitted, expected)
    if kind == "yes_no":
        return yes_no_equal(submitted, expected)
    raise ParseError(f"unknown checker {kind}")


def _submitted_map(parts, submitted):
    if isinstance(submitted, dict):
        return dict(submitted)
    if isinstance(submitted, (list, tuple)) and len(submitted) == len(parts):
        return {part["key"]: value for part, value in zip(parts, submitted)}
    if len(parts) == 1:
        return {parts[0]["key"]: submitted}
    return None


def grade_details(payload, submitted):
    parts = payload["answer_contract"]["parts"]
    if payload.get("grading_mode") == "manual_reference":
        return False, [
            {"key": part["key"], "label": part["label"], "correct": False, "reason": "manual_reference", "scored": False}
            for part in parts
        ]
    submitted_map = _submitted_map(parts, submitted)
    if submitted_map is None or len(str(submitted)) > 3000:
        return False, []
    scored_parts = [part for part in parts if part.get("scored", True) and part["checker"] not in {"manual_drawing", "manual_proof"}]
    unscored_keys = {part["key"] for part in parts if part not in scored_parts}
    expected_keys = {part["key"] for part in scored_parts}
    verdicts = []
    for part in parts:
        key = part["key"]
        if key in unscored_keys:
            verdicts.append({"key": key, "label": part["label"], "correct": False, "reason": "not_scored", "scored": False})
            continue
        value = submitted_map.get(key)
        reason = "incorrect"
        if key not in submitted_map or value is None or (isinstance(value, str) and not value.strip()) or value in ([], (), {}):
            reason = "missing_part"
        else:
            try:
                if check_part(part["checker"], value, payload["answer"][key], part):
                    reason = "correct"
            except (ParseError, ArithmeticError, ValueError, TypeError, KeyError, ZeroDivisionError, OverflowError):
                reason = "incorrect"
        verdicts.append({"key": key, "label": part["label"], "correct": reason == "correct", "reason": reason, "scored": True})
    supplied = set(submitted_map) - unscored_keys
    complete = supplied == expected_keys
    return bool(scored_parts) and complete and all(item["correct"] for item in verdicts if item["scored"]), verdicts


def grade(payload, submitted) -> bool:
    return grade_details(payload, submitted)[0]

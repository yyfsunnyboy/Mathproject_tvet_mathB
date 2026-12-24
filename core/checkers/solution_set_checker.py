from __future__ import annotations

import re
from fractions import Fraction


def _parse_numeric_token(token: str) -> int | None:
    token = str(token).strip()
    if not token:
        return None
    try:
        num = float(token)
        return int(num) if num.is_integer() else int(num)
    except Exception:
        return None


def parse_solution_set_answer(text: object) -> set[int]:
    if isinstance(text, set):
        text = list(text)
    if isinstance(text, (list, tuple)):
        results: set[int] = set()
        for item in text:
            if isinstance(item, bool):
                continue
            if isinstance(item, int):
                results.add(item)
                continue
            if isinstance(item, float) and item.is_integer():
                results.add(int(item))
                continue
            parsed = _parse_numeric_token(str(item))
            if parsed is not None:
                results.add(parsed)
        if results:
            return results

    raw = str(text or "")
    if not raw.strip():
        return set()

    from core.checkers.math_input_normalization import latex_to_plain

    normalized = latex_to_plain(raw)
    normalized = normalized.replace("，", ",").replace("；", ";").replace("、", ",")
    normalized = re.sub(r"\bor\b", ",", normalized, flags=re.IGNORECASE)
    normalized = normalized.replace("或是", ",").replace("或", ",")
    normalized = normalized.replace("＝", "=")
    normalized = re.sub(r"\s+", "", normalized)
    normalized = re.sub(r"[kK]\s*=", "", normalized)
    normalized = re.sub(r"[xX]\s*=", "", normalized)
    normalized = normalized.replace("{", "").replace("}", "")

    results: set[int] = set()
    for pm in re.finditer(r"(?:±|\+\-)\s*([+-]?\d+)", normalized):
        n = abs(int(pm.group(1)))
        results.add(n)
        results.add(-n)
    normalized = re.sub(r"(?:±|\+\-)\s*[+-]?\d+", "", normalized)

    for num in re.findall(r"[+-]?\d+", normalized):
        results.add(int(num))
    return results


EXACT_RATIONAL_MEMBERS = "exact_rational"
_EMPTY_SET_TOKENS = frozenset({"無解", "空集合", "∅", "{}", "沒有解", "emptyset"})


def parse_exact_solution_set(
    text: object, *, expected_variable: str = '', reject_duplicate_members: bool = False
) -> frozenset[Fraction] | None:
    """Parse `x=1/3 或 x=-1`, `-1, \\frac{1}{3}`, `無解` into exact rational members; None if unreadable."""
    from core.checkers.math_input_normalization import latex_to_plain, parse_exact_number

    items = list(text) if isinstance(text, (list, tuple, set, frozenset)) else None
    if items is None:
        raw = latex_to_plain(str(text or ""))
        raw = raw.replace("＝", "=").replace("，", ",").replace("；", ",").replace(";", ",").replace("、", ",")
        raw = re.sub(r"\bor\b", ",", raw, flags=re.IGNORECASE)
        raw = raw.strip()
        if not raw:
            return None
        if raw in _EMPTY_SET_TOKENS:
            return frozenset()
        raw = raw.replace("或是", ",").replace("或", ",")
        raw = re.sub(r"^\{(.*)\}$", r"\1", raw)
        items = raw.split(",")
    elif not items:
        return frozenset()
    members: set[Fraction] = set()
    for item in items:
        if isinstance(item, bool):
            return None
        token = str(item).strip()
        assignment = re.fullmatch(r"([A-Za-z])\s*=\s*(.+)", token)
        if assignment:
            if expected_variable and assignment[1].lower() != expected_variable.lower():
                return None
            token = assignment[2].strip()
        signed_pair = re.fullmatch(r"(?:±|\+\-)(.+)", token)
        number = signed_pair[1] if signed_pair else token
        # A signed mixed number means sign * (whole + proper fraction), not concatenation.
        plain = latex_to_plain(number)
        mixed = re.fullmatch(r"([+-]?)(\d+)\s+(\d+)\s*/\s*(\d+)", plain)
        if not mixed:
            mixed = re.fullmatch(r"([+-]?)(\d+)\s*\(\((\d+)\)/\((\d+)\)\)", plain)
        if mixed:
            sign, whole, numerator, denominator = mixed.groups()
            n, d = int(numerator), int(denominator)
            if not 0 < n < d:
                return None
            value = (int(whole) + Fraction(n, d)) * (-1 if sign == "-" else 1)
        else:
            value = parse_exact_number(number)
        if value is None:
            return None
        incoming = {value, -value} if signed_pair else {value}
        if reject_duplicate_members and members.intersection(incoming):
            return None
        members.update(incoming)
    return frozenset(members) if members else None


def _parse_fixed_binary_set(value: object, width: int) -> frozenset[str] | None:
    if not 1 <= width <= 20:
        return None
    if isinstance(value, (list, tuple)):
        parts = [str(part).strip() for part in value]
    elif isinstance(value, str):
        from core.checkers.math_input_normalization import latex_to_plain

        raw = latex_to_plain(value).strip().replace("\uFF0C", ",").replace("\u3001", ",")
        raw = raw.replace("\uFF5B", "{").replace("\uFF5D", "}")
        if raw.startswith("{") and raw.endswith("}"):
            raw = raw[1:-1].strip()
        if not raw:
            return frozenset() if "{" in value else None
        parts = [part.strip() for part in raw.split(",")]
    else:
        return None
    members = frozenset(parts)
    if len(members) != len(parts) or any(not re.fullmatch("[01]{" + str(width) + "}", part) for part in members):
        return None
    return members


def _parse_numbered_selection(value: object, count: int) -> frozenset[int] | None:
    """Accept only actual option numbers, not arithmetic, decimals, or duplicates."""
    from unicodedata import normalize

    if isinstance(value, (list, tuple)):
        if any(type(item) not in (str, int) for item in value):
            return None
        parts = [normalize("NFKC", str(item)).strip() for item in value]
    elif isinstance(value, str):
        raw = normalize("NFKC", value).strip()
        if raw.startswith("{") and raw.endswith("}"):
            raw = raw[1:-1]
        parts = [part.strip() for part in re.split(r"[,\u3001]", raw)]
    else:
        return None
    allowed = {str(i) for i in range(1, count + 1)}
    if not parts or any(part not in allowed for part in parts) or len(parts) != len(set(parts)):
        return None
    return frozenset(map(int, parts))


def check_solution_set_answer(
    user_answer: object, correct_answer: object, *, answer_contract: dict | None = None
) -> bool:
    if isinstance(answer_contract, dict) and answer_contract.get("solution_members") == "numbered_selection":
        count = answer_contract.get("selection_count")
        if type(count) is not int or not 1 <= count <= 20:
            return False
        actual = _parse_numbered_selection(user_answer, count)
        expected = _parse_numbered_selection(correct_answer, count)
        return actual is not None and expected is not None and actual == expected
    if isinstance(answer_contract, dict) and answer_contract.get("solution_members") == "fixed_binary":
        width = answer_contract.get("binary_width")
        if type(width) is not int:
            return False
        actual = _parse_fixed_binary_set(user_answer, width)
        expected = _parse_fixed_binary_set(correct_answer, width)
        return actual is not None and expected is not None and actual == expected
    if isinstance(answer_contract, dict) and answer_contract.get("solution_members") == EXACT_RATIONAL_MEMBERS:
        expected_variable = str(answer_contract.get("expected_variable") or "")
        user_exact = parse_exact_solution_set(
            user_answer, expected_variable=expected_variable,
            reject_duplicate_members=answer_contract.get("reject_duplicate_members") is True,
        )
        correct_exact = parse_exact_solution_set(correct_answer, expected_variable=expected_variable)
        return user_exact is not None and correct_exact is not None and user_exact == correct_exact
    user_set = parse_solution_set_answer(user_answer)
    correct_set = parse_solution_set_answer(correct_answer)
    if not user_set or not correct_set:
        return False
    return user_set == correct_set


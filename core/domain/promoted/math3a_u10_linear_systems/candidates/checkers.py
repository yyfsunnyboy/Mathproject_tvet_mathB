"""Objective grading for the isolated Unit 10 candidate."""
from __future__ import annotations

from fractions import Fraction
import re

from . import domain as dm


def _normalize_text(value) -> str:
    if not isinstance(value, str):
        return ""
    return (
        value.strip()
        .replace(" ", "")
        .replace("　", "")
        .replace("．", "")
        .replace("。", "")
    )


def check_number(response, expected) -> bool:
    try:
        return dm.parse_number(response) == dm.parse_number(str(expected))
    except (dm.ParseError, ValueError, ZeroDivisionError, TypeError):
        return False


def check_area(response, expected) -> bool:
    try:
        value = dm.parse_number(response)
        target = dm.parse_number(str(expected))
    except (dm.ParseError, ValueError, ZeroDivisionError, TypeError):
        return False
    return value >= 0 and value == target


def check_true_false(response, expected) -> bool:
    text = _normalize_text(response).upper()
    true_marks = {"○", "〇", "◯", "O", "對", "正確", "TRUE", "T"}
    false_marks = {"×", "╳", "✕", "✖", "X", "錯", "錯誤", "FALSE", "F"}
    if text in true_marks:
        answer = "○"
    elif text in false_marks:
        answer = "×"
    else:
        return False
    return answer == expected


def check_no_solution(response) -> bool:
    text = _normalize_text(response)
    text = text.replace(r"\(", "").replace(r"\)", "")
    return text in {"無解", "沒有解", "無實數解", "解集合為空集合", "空集合", "∅", r"\emptyset", r"\varnothing"}


def _split_list(text: str):
    text = text.strip()
    text = text.replace(r"\left", "").replace(r"\right", "")
    text = text.strip()
    if text.startswith(r"\{") and text.endswith(r"\}"):
        text = text[2:-2]
    elif (text.startswith("{") and text.endswith("}")) or (text.startswith("[") and text.endswith("]")):
        text = text[1:-1]
    text = text.replace("以及", ",").replace("和", ",").replace("或", ",")
    text = text.replace("、", ",").replace("，", ",").replace(";", ",").replace("；", ",")
    text = re.sub(r"(?<![A-Za-z])k\s*=", "", text)
    pieces = [piece.strip() for piece in text.split(",")]
    return [piece for piece in pieces if piece]


def check_unordered_numbers(response, expected) -> bool:
    if isinstance(response, (list, tuple)):
        pieces = [str(item) for item in response]
    elif isinstance(response, str):
        pieces = _split_list(response)
    else:
        return False
    try:
        values = [dm.parse_number(piece) for piece in pieces]
        targets = [dm.parse_number(str(item)) for item in expected]
    except (dm.ParseError, ValueError, ZeroDivisionError, TypeError):
        return False
    if len(values) != len(set(values)):
        return False
    return len(values) == len(targets) and set(values) == set(targets)


def _parse_excluded_values(response):
    if isinstance(response, (list, tuple)):
        values = []
        for item in response:
            values.append(dm.parse_number(str(item)))
        return values
    if not isinstance(response, str):
        raise dm.ParseError("range must be text")
    text = response.strip().replace(r"\(", "").replace(r"\)", "").replace("$", "")
    text = text.replace(r"\left", "").replace(r"\right", "")
    text = text.replace("≠", r"\ne").replace("!=", r"\ne").replace(r"\neq", r"\ne")
    text = text.replace("∉", r"\notin").replace("∈", r"\in")
    text = text.replace("且", ",").replace("及", ",").replace("和", ",").replace("並且", ",")

    set_match = re.fullmatch(r"k\s*\\notin\s*\\?\{(.+?)\\?\}\s*", text)
    if set_match:
        return [dm.parse_number(piece) for piece in _split_list(set_match.group(1))]
    set_match = re.fullmatch(r"\\mathbb\s*\{?\s*R\s*\}?\s*\\setminus\s*\\?\{(.+?)\\?\}\s*", text)
    if set_match:
        return [dm.parse_number(piece) for piece in _split_list(set_match.group(1))]
    set_match = re.fullmatch(r"R\s*\\setminus\s*\\?\{(.+?)\\?\}\s*", text)
    if set_match:
        return [dm.parse_number(piece) for piece in _split_list(set_match.group(1))]

    inequalities = re.findall(r"k\s*\\ne\s*([^,，;；]+)", text)
    if inequalities:
        remainder = re.sub(r"k\s*\\ne\s*([^,，;；]+)", "", text)
        remainder = remainder.replace(r"\(", "").replace(r"\)", "").replace("$", "").strip()
        # ``k≠-1,2`` lists the second excluded value without repeating ``k≠``.
        trailing = [piece.strip() for piece in re.split(r"[,，;；]", remainder) if piece.strip()]
        if any(re.search(r"[A-Za-z\\]", piece) for piece in trailing):
            raise dm.ParseError("unrecognized range text")
        values = [dm.parse_number(piece.strip().strip("$").replace(r"\)", "")) for piece in inequalities]
        values.extend(dm.parse_number(piece) for piece in trailing)
        return values

    if re.fullmatch(r"\s*k\s*\\in\s*.+", text):
        raise dm.ParseError("membership does not state exclusions")
    pieces = _split_list(text.replace("k", ""))
    if not pieces:
        raise dm.ParseError("empty range")
    return [dm.parse_number(piece) for piece in pieces]


def check_exclusion_set(response, expected) -> bool:
    try:
        values = _parse_excluded_values(response)
        targets = [dm.parse_number(str(item)) for item in expected]
    except (dm.ParseError, ValueError, ZeroDivisionError, TypeError):
        return False
    if len(values) != len(set(values)):
        return False
    return set(values) == set(targets) and len(values) == len(targets)


def check_rational_k(response, expected, exclusions=None) -> bool:
    if not isinstance(response, str):
        return False
    coordinate = "x"
    stripped = response.strip()
    if re.match(r"^\s*y\b", stripped) or stripped.startswith("y"):
        coordinate = "y"
    try:
        actual = dm.parse_rational_k(response, coordinate)
        # Expected may belong to either coordinate; assignment prefix is optional.
        target_coordinate = "y" if str(expected).strip().startswith("y") else "x"
        target = dm.parse_rational_k(str(expected), target_coordinate)
    except (dm.ParseError, ValueError, ZeroDivisionError, TypeError):
        return False
    try:
        if exclusions is not None and not dm.denominator_covers_textbook_domain(
                actual, [dm.parse_number(str(value)) for value in exclusions]):
            return False
        return dm.rational_equal(actual, target)
    except (dm.ParseError, ValueError, ZeroDivisionError, TypeError):
        return False


def _family_equations(question, family):
    raw = question.get("parameters", {}).get("families", {}).get(family, {}).get("equations")
    if not raw:
        return None
    return [tuple(Fraction(value) for value in row) for row in raw]


def check_family(question, family, response) -> bool:
    equations = _family_equations(question, family)
    if equations is None or not isinstance(response, dict):
        return False
    x_key, y_key = f"{family}_x", f"{family}_y"
    x_value = response.get(x_key)
    y_value = response.get(y_key)
    if not isinstance(x_value, str) or not isinstance(y_value, str):
        return False
    if re.search(r"無窮|無限|無解", x_value + y_value):
        return False
    combined = None
    if ("y" in x_value and "=" in x_value) or ("x" in y_value and "=" in y_value and "y" in y_value):
        combined = dm.split_combined_family(x_value) or dm.split_combined_family(y_value)
        if combined is not None:
            other = y_value if dm.split_combined_family(x_value) else x_value
            if other.strip() and other.strip() not in {x_value.strip(), y_value.strip()} and dm.split_combined_family(other) is None:
                return False
            x_value, y_value = combined
    if re.match(r"^\s*y\s*(?:\([ts]\))?\s*=", x_value):
        return False
    if re.match(r"^\s*x\s*(?:\([ts]\))?\s*=", y_value):
        return False
    return dm.affine_family_matches(x_value, y_value, equations)


def _submitted_mapping(response):
    if isinstance(response, dict):
        return dict(response)
    return None


def grade_details(question, response):
    if question.get("auto_graded") is not True:
        return False, []
    parts = [part for part in question.get("answer_contract", {}).get("parts", []) if part.get("scored", True)]
    submitted = _submitted_mapping(response)
    if submitted is None:
        if len(parts)==1 and isinstance(response,(str,list,tuple)):
            submitted={parts[0]["key"]:response}
        else:
            submitted={}
    answer = question["answer"]
    expected_keys={part["key"] for part in parts}
    details=[]
    family_status={}
    for part in parts:
        key=part["key"]
        checker=part["checker"]
        value=submitted.get(key)
        reason="incorrect"
        if value in (None,[],{}) or (isinstance(value,str) and not value.strip()):
            reason="missing_part"
        elif checker in {"family_x","family_y"}:
            family=part["family"]
            if family not in family_status:
                paired_key=f"{family}_{'y' if checker=='family_x' else 'x'}"
                paired=submitted.get(paired_key)
                if paired is None or (isinstance(paired,str) and not paired.strip()):
                    family_status[family]="pending_family"
                else:
                    family_status[family]="correct" if check_family(question,family,submitted) else "incorrect_family"
            reason=family_status[family]
        else:
            rules={
                "number":lambda:check_number(value,answer[key]),
                "signed_number":lambda:check_number(value,answer[key]),
                "area":lambda:check_area(value,answer[key]),
                "true_false":lambda:check_true_false(value,answer[key]),
                "no_solution":lambda:check_no_solution(value),
                "unordered_numbers":lambda:check_unordered_numbers(value,answer[key]),
                "exclusion_set":lambda:check_exclusion_set(value,answer[key]),
                "rational_k":lambda:isinstance(value,str) and not re.match(rf"^\s*{'y' if key=='x' else 'x'}\s*=",value)
                          and isinstance(question.get("parameters",{}).get("excluded"),list)
                          and check_rational_k(value,answer[key],question["parameters"]["excluded"]),
            }
            if checker in rules and rules[checker]():
                reason="correct"
        details.append({"key":key,"label":part["label"],"correct":reason=="correct","reason":reason})
    return bool(details and set(submitted)==expected_keys and all(part["correct"] for part in details)),details


def grade(question,response) -> bool:
    return grade_details(question,response)[0]


def feedback_answer(question) -> str:
    return question["display_answer"]


def scalar_equal(left, right) -> bool:
    return check_number(str(left), str(right))

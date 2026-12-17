"""Exact, order-independent grading for explicitly reviewed select-all items."""
import re


def exact_choice_set_matches(submission, expected, choices):
    def labels(value):
        if isinstance(value, str):
            token = value.strip().upper()
            if not re.fullmatch(r"[A-Z](?:[,\uFF0C\u3001\s]+[A-Z])*", token):
                return None
            value = re.split(r"[,\uFF0C\u3001\s]+", token)
        if not isinstance(value, (list, tuple)) or not value:
            return None
        if not all(isinstance(item, str) and re.fullmatch(r"[A-Z]", item.strip().upper()) for item in value):
            return None
        result = {item.strip().upper() for item in value}
        return result if len(result) == len(value) else None

    if not isinstance(choices, list) or not choices or not all(isinstance(choice, dict) for choice in choices):
        return False
    issued = labels([choice.get("label") or choice.get("key") for choice in choices])
    required = labels(expected) if isinstance(expected, (list, tuple)) else None
    submitted = labels(submission)
    return bool(issued and required and required <= issued and submitted == required)

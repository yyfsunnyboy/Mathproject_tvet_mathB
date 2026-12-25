"""Predicate checker: the answer lists N distinct ordered pairs solving a*x+b*y=c.

The equation comes from the answer contract (``equation`` = {a, b, c}); a sample
answer is never used for equality.  Pairs are exact rationals written as
``(x, y)`` in any order, separated by commas, ideographic commas or spaces.
"""
from __future__ import annotations

from fractions import Fraction
from typing import Any

def parse_pairs(text: Any) -> list[tuple[Fraction, Fraction]] | None:
    from core.checkers.math_input_normalization import latex_to_plain, parse_exact_number
    if text is None or isinstance(text, bool):
        return None
    raw = latex_to_plain(text).translate(str.maketrans({"，": ",", "、": ",", "；": ";"}))
    pairs=[];i=0
    while i<len(raw):
        while i<len(raw) and raw[i] in " ,;\t\r\n":i+=1
        if i==len(raw):break
        if raw[i]!="(":return None
        i+=1;start=i;depth=1;commas=[]
        while i<len(raw) and depth:
            ch=raw[i]
            if ch=="(":depth+=1
            elif ch==")":depth-=1
            elif ch=="," and depth==1:commas.append(i)
            if depth:i+=1
        if depth or len(commas)!=1:return None
        x=parse_exact_number(raw[start:commas[0]]);y=parse_exact_number(raw[commas[0]+1:i])
        if x is None or y is None:return None
        pairs.append((x,y));i+=1
    return pairs or None


def check_linear_solution_pairs_answer(
    student_answer: Any,
    *,
    answer_contract: dict[str, Any] | None = None,
) -> dict[str, Any]:
    contract = answer_contract if isinstance(answer_contract, dict) else {}
    equation = contract.get("equation") if isinstance(contract.get("equation"), dict) else {}
    try:
        a, b, c = (Fraction(equation[k]) for k in ("a", "b", "c"))
        count = int(contract.get("count", 4))
    except (KeyError, TypeError, ValueError, ZeroDivisionError):
        return {"correct": False, "reason": "equation_contract_invalid", "system_error": True}
    if count < 1 or (a == 0 and b == 0):
        return {"correct": False, "reason": "equation_contract_invalid", "system_error": True}
    pairs = parse_pairs(student_answer)
    if pairs is None:
        return {"correct": False, "reason": "unparseable_pairs"}
    if len(pairs) != count:
        return {"correct": False, "reason": "wrong_pair_count"}
    if len(set(pairs)) != count:
        return {"correct": False, "reason": "duplicate_pairs"}
    if any(a * x + b * y != c for x, y in pairs):
        return {"correct": False, "reason": "not_a_solution"}
    return {"correct": True, "reason": "correct"}

"""Hints for the rational-expression coefficient-identity item."""
from __future__ import annotations


def get_hint(step: int, question_payload=None) -> str:
    return {
        1: "先找分母不能為零的值，注意右邊的分母怎麼因式分解。",
        2: "把左邊兩項通分成右邊的分母，再把分子展開、合併同類項。",
        3: "比較分子中 x 項的係數和常數項，分別求 a、b。",
    }.get(step, "")

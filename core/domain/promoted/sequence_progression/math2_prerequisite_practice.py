"""Separate Math 2 prerequisite prompts; never replace workbook positions."""
from random import Random

from core.gencode.registered_operation_dispatch import dispatch_registered_operation
from core.gencode.skill_fixed_domain_authority import resolve_domain_authority
from .sequence_progression_adapter import _parts_payload, _value_part

_RULES = {
    "arithmetic_reconstruct": ("gh_Sequence", 12667, "arithmetic_from_terms"),
    "first_negative": ("gh_Sequence", 12667, "arithmetic_from_terms"),
    "growth_threshold": ("gh_RecursiveRelation", 12687, "recurrence_from_process"),
    "positive_ratio": ("gh_Sequence", 12671, "progression_three_numbers"),
}


def build_prerequisite(task: str, skill: str, anchor: int, seed: int | None) -> dict:
    rule_skill, rule_anchor, operation = _RULES[task]
    if (skill, anchor) != (rule_skill, rule_anchor):
        raise ValueError("unexpected Math2 prerequisite source")
    domain = resolve_domain_authority(skill, selected_operation=operation)
    if (domain.binding_status, domain.fixed_domain_key, domain.selected_operation) != (
        "confirmed", "sequence.progression", operation
    ):
        raise ValueError("unexpected Math2 prerequisite Domain")
    rng = Random(seed)
    a1, d = rng.randrange(12, 51), -rng.randrange(2, 8)
    i = rng.randrange(2, 7)
    j = i + rng.randrange(2, 7)
    if task in {"arithmetic_reconstruct", "first_negative"}:
        givens = {"m": i, "A": a1 + (i - 1) * d, "n": j, "B": a1 + (j - 1) * d}
    elif task == "growth_threshold":
        ratio = rng.randrange(2, 6)
        # Sometimes a previous day equals the threshold: 'exceeds' is strict.
        limit = ratio ** rng.randrange(3, 6) + rng.randrange(0, ratio)
        givens = {"kind": "subdivision", "shape": "square", "parts": ratio + 1, "removed": 1,
                  "a1": ratio, "ask": "threshold", "limit": limit}
    else:
        givens = {"kind": "geo_sum_relation", "c": rng.randrange(2, 19)}
    matrix, payload = dispatch_registered_operation(
        domain.fixed_domain_key, operation, seed=seed, constraints={**givens, "skill_id": skill},
    )
    answer = matrix["answer"]
    if task == "arithmetic_reconstruct":
        prompt = (f"等差數列中，已知 $a_{{{i}}}={givens['A']}$、$a_{{{j}}}={givens['B']}$。"
                  "求首項 $a_1$ 與公差 $d$。")
        payload = _parts_payload(
            matrix, question=prompt,
            parts=[_value_part(1, answer["a1"], "首項"), _value_part(2, answer["d"], "公差")],
            display_answer=f"首項 {answer['a1']}、公差 {answer['d']}",
            explanation_steps=payload["explanation_steps"][:1], shape="arithmetic_reconstruct",
        )
    elif task == "first_negative":
        prompt = "等差數列首項為 $%s$，公差為 $%s$。從第幾項起，項值第一次小於 $0$？" % (a1, d)
        n = answer["first_negative"]
        payload = _parts_payload(
            matrix, question=prompt, parts=[_value_part(1, str(n), "")],
            display_answer=str(n), shape="first_negative",
            explanation_steps=[
                rf"由 $a_n={a1}+(n-1)({d})$，解得 $n>1+\frac{{{a1}}}{{{-d}}}$。",
                f"取嚴格大於這個界線的最小正整數，得到第 {n} 項。",
            ],
        )
    elif task == "growth_threshold":
        prompt = ("一種菌落在第 1 天記錄到 $%s$ 群，以後每天是前一天的 $%s$ 倍。"
                  "求它的公比，以及第一次超過 $%s$ 群是第幾天。") % (ratio, ratio, givens["limit"])
        first = answer["first_n"]
        payload = _parts_payload(
            matrix, question=prompt,
            parts=[_value_part(1, str(ratio), "公比"), _value_part(2, str(first), "第幾天")],
            display_answer=f"公比 {ratio}、第 {first} 天", shape="geometric_growth_threshold",
            explanation_steps=[
                "每天乘 %s，因此第 $n$ 天有 $%s^n$ 群。" % (ratio, ratio),
                f"第 {first - 1} 天有 {ratio ** (first-1)} 群，未超過界線；"
                f"第 {first} 天有 {ratio ** first} 群，首次超過。",
            ],
        )
    # c != 1 keeps the standard positive-ratio adapter on abstract three numbers,
    # not the thumb-bone worksheet item.
    payload.update(component_id=f"src_{anchor}_{task}", skill_id=skill, textbook_example_id=anchor, seed=seed)
    return payload

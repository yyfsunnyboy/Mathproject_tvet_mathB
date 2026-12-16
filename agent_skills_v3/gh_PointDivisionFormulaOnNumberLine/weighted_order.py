"""Numerically generated practice for the ordering part; drawings are unchanged."""
from fractions import Fraction
from itertools import permutations
from random import Random
from core.domain.promoted.algebra_absolute_value_relations.absolute_value_relations_adapter import _choice_payload
from core.gencode.registered_operation_dispatch import dispatch_registered_operation

SKILL = "gh_PointDivisionFormulaOnNumberLine"
OPERATION = "select_extreme_weighted_point"


def generate_order(source, base, seed=None):
    rng = Random(seed)
    den = rng.randrange(5, 15)
    weights = list(base) if seed == 0 else [(den-q,q) for q in rng.sample(range(1,den),3)]
    matrix, _ = dispatch_registered_operation(
        "algebra.absolute_value_relations", OPERATION, seed=seed,
        constraints={"skill_id": SKILL, "options": [list(w) for w in weights], "order": "a<b"},
    )
    names = "PQR"
    positions = [Fraction(str(value)) for value in matrix["answer"]["positions"]]
    asc = tuple(sorted(range(3), key=positions.__getitem__))
    formulas = "、".join(
        rf"${name}=\frac{{{p}a+{q}b}}{{{p+q}}}$" for name,(p,q) in zip(names,weights)
    )
    orders = list(permutations(range(3)))
    rng.shuffle(orders)
    choices = [
        {"label": label, "text": "$" + "<".join(names[i] for i in order) + "$", "value": "".join(names[i] for i in order)}
        for label, order in zip("ABCDEF",orders)
    ]
    right = choices[orders.index(asc)]
    coeffs = "、".join(f"${name}$：${r}$" for name,r in zip(names,positions))
    out = _choice_payload(
        matrix, question=f"設 $a<b$，且 {formulas}。下列由小到大的排列何者正確？",
        choices=choices, answer=right["label"], display_answer=right["text"],
        explanation_steps=[
            r"各分點可寫成 $a+\frac{q}{p+q}(b-a)$。因為 $b-a>0$，只需比較 $\frac{q}{p+q}$。",
            f"三個分點的係數為 {coeffs}，所以 {right['text']}。",
        ],
    )
    out.update(skill_id=SKILL, textbook_example_id=source, component_id=f"src_{source}", seed=seed)
    return out

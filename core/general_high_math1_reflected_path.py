
"""Guided geometric modeling before the independent shortest-path assessment."""
import random

from core.gencode.registered_operation_dispatch import dispatch_registered_operation

SKILL = "gh_ParallelAndPerpendicularLines"
SOURCE = 12418
COMPONENT = "src_12418_reflection_path"
OPERATION = "solve_line_constructions"


def reflected_path_question(seed):
    rng = random.Random(seed)
    x, y = rng.randint(-6, 2), rng.randint(1, 5)
    z, v = x + rng.randint(2, 8), rng.randint(1, 5)
    stem = (
        f"已知 $A({x},{y})$、$B({z},{v})$，點 $P$ 在 $x$ 軸上。"
        "把 $A$ 對 $x$ 軸反射為 $A'$，則 $AP=A'P$。"
        "要讓 $AP+PB$ 最短，可先把折線 $A'PB$ 拉成直線。"
    )
    items = [
        {"kind": "reflect_point", "p": [x,y], "line": [0,1,0],
         "prompt": "求 $A'$ 的坐標。"},
        {"kind": "shortest_path_point_on_axis", "a": [x,y], "b": [z,v],
         "prompt": "求直線 $A'B$ 與 $x$ 軸的交點 $P$。"},
    ]
    _, payload = dispatch_registered_operation(
        "analytic_geometry.line_equations", OPERATION, seed=seed,
        constraints={"items": items, "stem": stem},
    )
    payload.update(skill_id=SKILL, component_id=COMPONENT, textbook_example_id=SOURCE, seed=seed)
    return payload

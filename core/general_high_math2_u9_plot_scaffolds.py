"""Exact, opt-in Unit 9 correlation source-shape preservation."""
from random import Random


def plot_scaffold_enabled(example_id):
    from core.general_high_practice_policy import _math2_middle_stage_enabled
    return example_id in {12951,12952,12953,12959} and _math2_middle_stage_enabled()


def materialize_perfect_correlation(example_id, seed, constraints):
    """Keep the sign and |r|=1 when the textbook taught perfect correlation."""
    if example_id not in {12951,12953}:
        return
    rng=Random(seed)
    x=sorted(rng.sample(range(2,17),5))
    # Leave enough free space above the grid for ink; no marks reveal the answer.
    # Integer affine maps retain exact linear dependence, no floating rounding needed.
    shift=rng.randint(0,4)
    y=[v+shift for v in x] if example_id==12951 else [21+shift-v for v in x]
    constraints.update(x=x,y=y,scene="plain")


def with_ungraded_scatter_plot(payload,matrix):
    points=list(zip(matrix["givens"]["x"],matrix["givens"]["y"]))
    stem=str(payload.get("question_text") or payload.get("question") or "")
    data,sep,calculation=stem.rpartition("\n")
    if not sep or not points:
        raise ValueError("scatter_draw_source_missing_data")
    prompt="(1) 請在手寫區把表中各組 (x, y) 標成散布圖，不必連線。作圖供自我檢查，不自動評分。"
    question=f"{data}\n{prompt}\n(2) {calculation}"
    payload.update(question_text=question,question=question)
    payload["diagram_spec"]={
        "version":1,"type":"gh_scatter_blank_grid",
        "x_max":max(x for x,_ in points)+1,"y_max":max(y for _,y in points)+1,
    }
    verify="、".join(f"({x}, {y})" for x,y in points)
    payload["explanation_steps"]=[f"作圖自我檢查：應標出 {verify}，不用連線。",*payload.get("explanation_steps",[])]
    return payload

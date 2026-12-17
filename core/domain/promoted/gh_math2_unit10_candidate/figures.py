"""Original-first diagram problems; each textbook figure carries fixed givens."""
from __future__ import annotations

import sympy as sp

DOMAIN_KEY = "general_high.math2_trig_source_figures"
OPERATIONS = {
    2101217: "gh_math2_trig_shared_diagonal",
    2101219: "gh_math2_trig_read_three_triangles",
    2101221: "gh_math2_trig_altitude_cosine_tangent",
    2101242: "gh_math2_trig_altitude_two_sines",
    2101243: "gh_math2_trig_angle_bisector_construction",
}

SPECS = {
    2101217: (
        r"如圖，三角形 \(ABD\)、\(BCD\) 的直角分別在 \(D\)、\(C\)。已知 \(AB=17\)、\(\theta=\angle BAD\)、\(\phi=\angle DBC\)，且 \(\sin\theta=15/17\)、\(\cos\phi=3/5\)。求 \(BD\)、\(BC\)、\(CD\)。",
        {"BD":"15","BC":"9","CD":"12"},
        [r"\(BD=17\sin\theta=15\)。",r"\(BC=BD\cos\phi=9\)。",r"\(CD=\sqrt{BD^2-BC^2}=12\)。"],
    ),
    2101219: (
        r"依序讀取圖中的三個直角三角形，各求 \(\sin A\)、\(\cos A\)、\(\tan A\)。",
        dict(zip((f"{i}_{f}" for i in range(1,4) for f in ("sin","cos","tan")),
                 ("3/5","4/5","3/4","4/5","3/5","4/3","8/17","15/17","8/15"))),
        [r"以 \(A\) 為參考角，對邊 \(BC\)，鄰股 \(AC\)，斜邊 \(AB\)。",
         r"三圖的 \((BC,AC,AB)\) 依序為 \((3,4,5),(8,6,10),(8,15,17)\)；第三圖先以畢氏定理求斜邊。"],
    ),
    2101221: (
        r"如圖，\(D\) 是 \(A\) 到 \(BC\) 的垂足，在 \(B\) 與 \(C\) 之間。已知 \(AB=40\)、\(\cos B=4/5\)、\(\tan C=24/7\)，求 \(BC\)。",
        {"BC":"39"}, [r"\(BD=AB\cos B=32\)，故 \(AD=\sqrt{40^2-32^2}=24\)。",r"\(DC=AD/\tan C=7\)，所以 \(BC=32+7=39\)。"],
    ),
    2101242: (
        r"如圖，\(D\) 是 \(A\) 到 \(BC\) 的垂足，在 \(B\) 與 \(C\) 之間。已知 \(AB=25\)、\(\sin B=3/5\)、\(\sin C=15/17\)，求 \(BC\)。",
        {"BC":"28"}, [r"\(AD=AB\sin B=15\)，所以 \(BD=20\)。",r"\(AC=AD/\sin C=17\)，所以 \(DC=8\)，合計 \(BC=28\)。"],
    ),
    2101243: (
        r"利用右圖求 \(\tan22.5^\circ\) 的值。",
        {"tan":"sqrt(2)-1"},
        [r"\(\angle C=90^\circ\)、\(\angle BDC=45^\circ\)，故 \(DC=BC\)，\(BD=\sqrt2\,BC\)。",
         r"\(\angle ADB=135^\circ\)，所以 \(\angle ABD=\angle BAD=22.5^\circ\)，故 \(AD=BD\)。",
         r"\(\tan22.5^\circ=\frac{BC}{AD+DC}=\frac1{\sqrt2+1}=\sqrt2-1\)。"],
    ),
}

def build_matrix(*, domain_operation, seed=None, **_):
    src = next(i for i, op in OPERATIONS.items() if op == domain_operation)
    return {"domain": DOMAIN_KEY, "domain_operation": domain_operation,
            "givens": {"source": src}, "answer": dict(SPECS[src][1]),
            "validation_facts": {"reuse_verified_source_figure": True, "fixed_source_values": True}}


def validate_matrix(matrix):
    try:
        src = matrix["givens"]["source"]
        return matrix["domain"] == DOMAIN_KEY and matrix["domain_operation"] == OPERATIONS[src] and matrix["answer"] == SPECS[src][1]
    except (KeyError, TypeError):
        return False


def adapt_matrix(matrix, *, domain_operation, **_):
    if not validate_matrix(matrix) or domain_operation != matrix["domain_operation"]:
        raise ValueError("invalid_source_figure_matrix")
    src = matrix["givens"]["source"]
    question, expected, steps = SPECS[src]
    answer = dict(expected)
    parts = []
    for key, value in answer.items():
        split = key.split("_")
        label = key if len(split) == 1 else f"({split[0]}) {split[1]} A"
        parts.append({"key":key,"label":label,"checker":"expression_checker","checker_key":"expression_checker",
                      "answer_type":"expression","equivalence_type":"algebraic_equivalent","expected_answer":value})
    contract = {"presentation_mode":"multiple_inputs","answer_type":"multi_part","checker":"multi_part_answer_checker",
                "checker_key":"multi_part_answer_checker","equivalence_type":"multi_part_answer","answer_shape":"multi_part",
                "parts":parts,"semantic_answer":answer}
    display = "；".join(r"\(" + p["label"] + "=" + sp.latex(sp.sympify(p["expected_answer"])) + r"\)" for p in parts)
    return {"question":question,"question_text":question,"answer":answer,"correct_answer":answer,"display_answer":display,
            "explanation_steps":list(steps),"presentation_mode":"multiple_inputs","answer_type":"multi_part",
            "answer_contract":contract,"semantic_answer":answer,"problem_type_id":domain_operation,
            "domain_operation":domain_operation,"fixed_domain_key":DOMAIN_KEY,"reuse_textbook_image":True,
            "choices":[],"options":[],"visual_spec":{"kind":"none"},
            "math_core":{"givens":matrix["givens"],"target":answer,"validation_facts":matrix["validation_facts"]}}

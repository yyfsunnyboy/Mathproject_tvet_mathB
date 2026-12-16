"""Graded prerequisite checks paired with U5 drawing sources; not drawing grades."""
import random

from core.domain.promoted.analytic_geometry_lines.line_equations_domain import graph_inequality_system

SOURCES = (12425, 12426, 12428, 12429)
OPERATION = "graph_inequality_system"


def foundation_question(source, seed):
    rng = random.Random(seed)
    h, k = rng.randint(-4, 4), rng.randint(-4, 4)
    single = source in (12425, 12428)
    # Translate the intersection; alternate sides and strictness independently.
    signs = [rng.choice((1, -1)), rng.choice((1, -1))]
    strict = [bool((seed or 0) % 2), not bool((seed or 0) % 2)]
    if single:
        if source == 12428 and (seed or 0) % 3 == 0:
            names = [f"x{-h:+d}"]
            base = [[1, 0, -h]]
            points = [(h, k), (h + 1, k), (h - 1, k)]
        else:
            names = [f"2x-y{-2*h+k:+d}"]
            base = [[2, -1, -2*h+k]]
            points = [(h, k), (h, k - 1), (h, k + 1)]
    else:
        names = [f"x-y{-h+k:+d}", f"x+y{-h-k:+d}"]
        base = [[1, -1, -h+k], [1, 1, -h-k]]
        s, t = signs
        # Inverse linear transform from signed distances to the two boundaries.
        points = [(h, k), (h + s + t, k + t - s), (h + s - t, k - t - s)]
        points.extend([(h + t, k + t), (h + s, k - s)])
    bound = [
        (">" if s == 1 else "<") + ("" if strict[i] else "=")
        for i,s in enumerate(signs[:len(names)])
    ]
    relations = [{"coefficients": c, "op": op} for c, op in zip(base, bound)]
    verified = graph_inequality_system(relations, [-12, 12, -12, 12])["relations"]
    def contains(point):
        return all(
            (a*point[0]+b*point[1]+c > 0 if r["op"] == ">" else a*point[0]+b*point[1]+c >= 0)
            for r in verified for a,b,c in (r["line"],)
        )
    latex_ops = {">=": r"\ge", "<=": r"\le", ">": ">", "<": "<"}
    statements = "、".join(f"{e} {latex_ops[op]} 0" for e,op in zip(names,bound))
    stem = rf"已知 \({statements}\)。" if single else rf"下列條件須同時成立：\({statements}\)。"
    stem += "邊界包含請填 1，不包含請填 0；下列點符合條件請填 1，不符合請填 0。"
    values = [int(not s) for s in strict[:len(names)]] + [int(contains(p)) for p in points]
    labels = [f"邊界 {i}" if not single else "邊界" for i in range(1,len(names)+1)]
    labels += [f"點 {point}" for point in points]
    fields = [{
        "key": f"part_{i}", "label": label, "expected_answer": str(value),
        "answer_type": "rational", "checker": "rational_checker",
        "checker_key": "rational_checker", "equivalence_type": "rational_equivalent",
    } for i,(label,value) in enumerate(zip(labels,values),1)]
    actual = {field["key"]:field["expected_answer"] for field in fields}
    return {
        "question_text": stem, "answer": actual, "correct_answer": actual,
        "presentation_mode": "multiple_inputs", "answer_type": "multi_part",
        "answer_contract": {"answer_type":"multi_part", "checker_key":"multi_part_answer_checker",
                            "checker":"multi_part_answer_checker","parts":fields},
        "problem_type_id": OPERATION, "domain_operation": OPERATION,
        "component_id": f"src_{source}_foundation", "textbook_example_id": source,
        "skill_id": "gh_LinearInequalityInTwoVariables", "seed": seed,
        "explanation": "有等號才包含邊界。逐點代入；聯立不等式要同時符合每一條式子。\n"
                       + "；".join(f"{label}：{value}" for label,value in zip(labels, values)),
    }

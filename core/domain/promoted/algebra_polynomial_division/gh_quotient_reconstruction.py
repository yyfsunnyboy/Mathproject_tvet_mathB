"""Scaffold the quotient method without reusing a worksheet problem."""
import random

from .polynomial_division_domain import solve_polynomial_from_remainder_congruences

COMPONENT = "src_12539_reconstruction"
OPERATION = "solve_polynomial_from_remainder_congruences"


def _linear(m, b):
    coefficient = "" if m == 1 else "-" if m == -1 else str(m)
    return coefficient + "x" + (f"{b:+d}" if b else "")


def guided_question(seed):
    rng = random.Random(seed)
    c = rng.choice((-4, -3, -2, -1, 0, 1))
    d, r, s = c + 1, c + 2, c + 3
    m = rng.choice((-3, -2, -1, 1, 2, 3))
    b, u, v = rng.randint(-4, 4), rng.choice((-2, -1, 1, 2)), rng.randint(-5, 5)

    def at(x):
        return (x-r)*(x-s)*(m*x+b)+u*x+v

    fc, fd = at(c), at(d)
    # Same confirmed Domain operation; use two given point values instead
    # of the worksheet's second quadratic remainder.
    result = solve_polynomial_from_remainder_congruences(3, [
        {"divisor":[1,-(r+s),r*s], "remainder":[u,v]},
        {"divisor":[1,-c], "remainder":[fc]},
        {"divisor":[1,-d], "remainder":[fd]},
    ])

    def factor(root):
        return f"(x{-root:+d})" if root else "x"

    q, rem = factor(r)+factor(s), _linear(u,v)
    qc, qd = m*c+b, m*d+b
    labels = [f"商式在 x={c} 時的值", f"商式在 x={d} 時的值", "商式的 x 係數 a", "商式的常數項 b"]
    fields = [{
        "key":f"part_{i}", "label":label, "expected_answer":str(value),
        "answer_type":"rational", "checker":"rational_checker",
        "checker_key":"rational_checker", "equivalence_type":"rational_equivalent",
    } for i,(label,value) in enumerate(zip(labels,(qc,qd,m,b)),1)]
    answers = {field["key"]:field["expected_answer"] for field in fields}
    return {
        "question_text": (
            rf"三次多項式 \(f(x)\) 除以 \({q}\)，餘式是 \({rem}\)。"
            rf"另知 \(f({c})={fc}\)、\(f({d})={fd}\)。"
            "\n"
            rf"商式設為 \(ax+b\)。先用 \(f(x)={q}(ax+b)+({rem})\) 算出商式在兩點的值，再求 \(a,b\)。"
        ),
        "correct_answer":answers, "answer":answers,
        "answer_type":"multi_part", "presentation_mode":"multiple_inputs",
        "answer_contract":{"answer_type":"multi_part", "checker":"multi_part_answer_checker",
                           "checker_key":"multi_part_answer_checker", "parts":fields},
        "problem_type_id":OPERATION, "domain_operation":OPERATION, "component_id":COMPONENT,
        "textbook_example_id":12539, "skill_id":"gh_RemainderTheorem", "seed":seed,
        "explanation": (
            rf"商式的值＝（\(f(x)\) 減餘式的值）÷ 除式的值。"
            rf"代入 \(x={c},{d}\)，商式的值分別是 \({qc},{qd}\)。"
            rf"兩個 \(x\) 相差 1，所以 \(a={qd}-({qc})={m}\)，再代回求得 \(b={b}\)。"
            rf"乘回除式加上餘式，可得 \(f(x)={result['f']['latex']}\)。"
            "若另一個條件改給可分解且有兩相異根的二次除式與餘式，先將那兩根代入該餘式，就能得到相應的兩個函數值。"
        ),
    }

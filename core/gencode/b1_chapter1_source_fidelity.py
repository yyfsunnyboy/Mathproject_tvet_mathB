"""Source-specific B1 chapter 1 variants with distinct mathematical tasks."""

import random


def _payload(stem, answer, explanation, answer_type, choices=None, labels=()):
    checker = {"interval": "interval_checker", "integer": "integer_checker",
               "multi_part": "multi_part_answer_checker", "single_choice": "choice_label_checker"}[answer_type]
    mode = "single_choice" if choices else "short_answer"
    contract = {"answer_type": answer_type, "checker": checker, "checker_key": checker,
                "presentation_mode": mode, "suppress_answer_format_example": True}
    if labels:
        answer = {f"part_{i}": v for i, v in enumerate(answer, 1)}
        contract.update(answer_shape="multi_part", parts=[
            {"key": key, "label": label, "checker": "rational_checker"}
            for key, label in zip(answer, labels)
        ])
    return {"question_text": stem, "question": stem, "answer_type": answer_type,
            "answer": answer, "correct_answer": answer, "choices": choices or [],
            "presentation_mode": mode, "checker": checker, "checker_key": checker,
            "checker_type": checker, "answer_contract": contract, "explanation": explanation}


def _choice(rng, stem, answer, others, explanation):
    options = [answer, *others]
    if len(set(options)) != 4:
        raise ValueError("source variant needs four distinct options")
    rng.shuffle(options)
    choices = [{"label": label, "text": text} for label, text in zip("ABCD", options)]
    return _payload(stem, "ABCD"[options.index(answer)], explanation, "single_choice", choices)


def generate_source_variant(skill_id, source_id, problem_type_id, seed):
    rng = random.Random(f"{seed}|b1-chapter-1|{source_id}")
    if source_id == 4459:
        a, h, launch = rng.randint(1, 4), rng.randint(2, 6), rng.randint(2, 10)
        top = launch + a*h*h
        q = _payload(
            f"一顆高爾夫球在擊出 $t$ 秒後，高度為 $y=-{a}t^2+{2*a*h}t+{launch}$ 公尺。"
            "試求：(1) 幾秒後到達最高點？(2) 最高點的高度是多少公尺？",
            (h, top), f"配方得 $y=-{a}(t-{h})^2+{top}$，所以 {h} 秒後最高，為 {top} 公尺。",
            "multi_part", labels=("(1) 時間（秒）", "(2) 高度（公尺）"),
        )
    elif source_id == 4502:
        a, h, c = rng.randint(2, 4), rng.choice([12, 15, 20, 24, 25]), rng.choice([120, 150, 180, 200])
        option = lambda n, v: f"{n} 個，{v} 元"
        q = _choice(
            rng, f"某蛋糕店每天製作 $x$ 個蛋糕時，每個蛋糕的平均成本為 "
            f"$y={a}x^2-{2*a*h}x+{a*h*h+c}$ 元。請問每天做幾個蛋糕時平均成本最低？最低是多少元？",
            option(h,c), [option(h+5,c), option(h,c+20), option(h-5,c+25*a)],
            f"配方得 $y={a}(x-{h})^2+{c}$，每天製作 {h} 個時平均成本最低為 {c} 元。",
        )
    elif source_id in {4454, 4455, 4463, 4469, 4460, 4466, 4451}:
        h = rng.choice([-4,-3,-2,2,3,4])
        k = rng.choice([-6,-4,-2,2,4,6])
        a = rng.choice([-3,-2,2,3])
        if source_id in {4460,4466,4451}:
            op = "-" if h > 0 else "+"
            dx, dy = ("右" if h > 0 else "左"), ("上" if k > 0 else "下")
            q = _payload(
                f"把 $y={a}x^2$ 平移得到 $y={a}(x{op}{abs(h)})^2{k:+}$。試求：(1) 水平平移的有號單位數；"
                "(2) 鉛直平移的有號單位數；(3) 對稱軸的 x 值；(4) 頂點坐標。"
                "向右、向上記為正，向左、向下記為負。",
                (h,k,h,f"({h},{k})"),
                f"向{dx} {abs(h)}、向{dy} {abs(k)}；對稱軸 $x={h}$，頂點 $({h},{k})$。",
                "multi_part", labels=("水平位移","鉛直位移","對稱軸 x 值","頂點 (x,y)"),
            )
            q["answer_contract"]["parts"][-1]["checker"] = "coordinate_pair_checker"
        else:
            b, c = -2*a*h, a*h*h+k
            direction = "向上" if a > 0 else "向下"
            kind = "最小" if a > 0 else "最大"
            q = _payload(
                f"已知 $f(x)={a}x^2{b:+}x{c:+}$，試求：(1) 開口方向；(2) 頂點坐標；"
                "(3) 對稱軸的 x 值；(4) 最大值（開口向下）或最小值（開口向上）。",
                (direction, f"({h},{k})", h, k),
                f"二次項係數為 {a}，所以開口{direction}，且頂點是 $({h},{k})$，故{kind}值為 {k}。",
                "multi_part", labels=("開口方向","頂點 (x,y)","對稱軸 x 值","極值"),
            )
            q["answer_contract"]["parts"][0]["checker"] = "text_short_checker"
            q["answer_contract"]["parts"][1]["checker"] = "coordinate_pair_checker"
    elif source_id in {4458,4464,4470,4472}:
        h = rng.randint(2,6)
        if source_id == 4458:
            a = -rng.randint(1,4)
            c = rng.randint(1,7)
            k = c-a*h*h
            q = _payload(
                f"二次函數 $f(x)=ax^2+bx+{c}$ 在 $x={h}$ 時有最大值 {k}。求 $f(1)$。",
                a*(1-h)**2+k,
                f"寫成 $f(x)=a(x-{h})^2+{k}$，代入 $f(0)={c}$ 得 $a={a}$，再代入 $x=1$。",
                "integer",
            )
        elif source_id in {4464,4470}:
            a = -rng.randint(1,4) if source_id == 4464 else rng.randint(1,4)
            k = rng.randint(-5,9)
            b,c = -2*a*h,a*h*h+k
            stem = f"已知 $f(x)={a}x^2+bx+c$ 的頂點為 $({h},{k})$。"
            explain = f"展開頂點式 $f(x)={a}(x-{h})^2{k:+}$，得 $b={b}$、$c={c}$。"
            q = (_payload(stem+"試求：(1) $b$；(2) $c$。",(b,c),explain,"multi_part",labels=("(1) b","(2) c"))
                 if source_id==4464 else _payload(stem+"求 $b-c$。",b-c,explain,"integer"))
        else:
            c = rng.randint(2,9)
            k = c-h*h
            q = _choice(rng, f"若 $f(x)=x^2+ax+{c}$ 的圖形頂點的 x 坐標為 {h}，求 $f(x)$ 的最小值。",
                        str(k), [str(k-2),str(k+1),str(k+3)],
                        f"頂點式為 $f(x)=(x-{h})^2{k:+}$，因此最小值為 {k}。")
    elif source_id in {4505,4506,4491}:
        u,v=rng.randint(1,6),rng.randint(1,6)
        b,c=u-v,-u*v
        linear=f"{b:+}x" if b else ""
        expr=f"x^2{linear}{c}"
        inner=f"{-u}≤x≤{v}"
        strict_inner=f"{-u}<x<{v}"
        outer=f"x<{-u} 或 x>{v}"
        closed_outer=f"x≤{-u} 或 x≥{v}"
        if source_id == 4491:
            q = _choice(rng, f"若不等式的解在數線上為含兩端點的區間 $[{ -u},{v}]$，下列何者符合？",
                        expr+"≤0", [expr+"<0",expr+">0",expr+"≥0"],
                        "兩端點是零點，二次項係數為正，兩根之間小於 0；含端點時用 ≤。")
        else:
            op, solution = (">",outer) if source_id==4505 else ("≤",inner)
            q = _choice(rng, f"解不等式 "+expr+op+"0。",solution,
                        [x for x in [outer,closed_outer,inner,strict_inner] if x!=solution],
                        f"因式分解為 $(x+{u})(x-{v})$；依不等號決定兩根之間或外側，並檢查端點。")
    elif source_id in {4477, 4485, 4496, 4508}:
        h, a = rng.randint(1, 6), rng.randint(1, 4)
        expr = f"{a}x^2-{2*a*h}x+{a*h*h}"
        op = ">" if source_id == 4508 else rng.choice([">", "≥", "<", "≤"])
        solutions = {">": f"x≠{h}", "≥": "任意實數", "<": "無解", "≤": f"x={h}"}
        answer = solutions[op]
        stem = f"解不等式 ${expr}{op}0$。"
        explanation = f"左式為 ${a}(x-{h})^2$，恆不小於 0，且只在 $x={h}$ 時為 0。"
        q = (_choice(rng, stem, answer, [v for v in solutions.values() if v != answer], explanation)
             if source_id == 4508 else _payload(stem, answer, explanation, "interval"))
    elif source_id in {4478, 4486, 4497}:
        h, a, d = rng.randint(1, 5), rng.randint(1, 4), rng.randint(1, 7)
        op = rng.choice([">", "≥", "<", "≤"])
        q = _payload(f"解不等式 ${a}x^2-{2*a*h}x+{a*h*h+d}{op}0$。",
                     "任意實數" if op in {">", "≥"} else "無解",
                     f"左式為 ${a}(x-{h})^2+{d}$，對所有實數都大於 0。", "interval")
    elif source_id == 4518:
        a, h = rng.randint(2, 5), rng.randint(1, 3)
        boundary = a*h*h
        op = f"k>{boundary}"
        q = _choice(rng, f"若 $f(x)={a}x^2+{2*a*h}x+k$ 對任意實數 $x$ 恆為正數，求 $k$ 的範圍。",
                    op, [f"k≥{boundary}", f"k<{boundary}", f"k>{boundary+1}"],
                    f"$f(x)={a}(x+{h})^2+k-{boundary}$，最低點也必須大於 0，故 ${op}$。")
    elif source_id in {4475, 4483, 4489, 4494}:
        u, v, a = rng.randint(1, 7), rng.randint(1, 7), rng.randint(2, 5)
        b, c = a*(u-v), -a*u*v
        strict = source_id in {4483, 4494}
        left_op, right_op = ("<", ">") if strict else ("≤", "≥")
        q = _payload(
            f"若不等式 $ax^2+bx{c}{right_op}0$ 的解為 $x{left_op}{-u}$ 或 $x{right_op}{v}$，"
            "試求：(1) $a$ 的值；(2) $b$ 的值。",
            (a, b), f"兩端點是零點，左式為 $a(x+{u})(x-{v})$。由常數項得 $a={a}$，再展開得 $b={b}$。",
            "multi_part", labels=("(1) a", "(2) b"),
        )
    elif source_id == 4507:
        u, v = rng.randint(2, 7), rng.randint(2, 7)
        a, b = u - v, u * v
        answer = a + b
        q = _choice(
            rng, f"已知不等式 $x^2+ax≤b$ 的解是 ${-u}≤x≤{v}$，求 $a+b$。",
            str(answer), [str(answer-3), str(answer+2), str(answer+5)],
            f"兩個端點是方程式的根。由 $(x+{u})(x-{v})=x^2+({a})x-{b}$，"
            f"可知 $a={a}$、$b={b}$，所以 $a+b={answer}$。",
        )
    elif source_id == 4517:
        d, upper = rng.choice((2, 4, 6, 8)), 2*rng.randint(2, 5)
        area = upper*(upper+d)//2
        q = _choice(
            rng, f"某直角三角形的高度 $h$ 公分比底邊短 {d} 公分，"
            f"且面積不大於 ${area}$ 平方公分；求 $h$ 的範圍。",
            f"0<h≤{upper}", [f"0≤h≤{upper}", f"0<h<{upper}", f"0<h≤{upper+2}"],
            f"底邊為 $h+{d}$，由 $h(h+{d})≤{upper*(upper+d)}$ 且 $h>0$，解得 $0<h≤{upper}$。",
        )
    elif source_id == 4495:
        h, c = rng.randint(5, 19), rng.randint(2, 14)
        b = c-h
        linear = f"{b:+}x" if b else ""
        q = _payload(
            f"售出 $x$ 件商品時，利潤為 $P(x)=x^2{linear}-{h*c}$ 元。至少賣出幾件才會開始賺錢？",
            h+1, f"$P(x)=(x-{h})(x+{c})$；件數為正整數，故至少售出 {h+1} 件。", "integer",
        )
    else:
        raise ValueError(f"unsupported B1 chapter 1 source: {source_id}")
    q.update(skill_id=skill_id, component_id=f"src_{source_id}", textbook_example_id=source_id,
             problem_type_id=problem_type_id, seed=seed, source="b1_chapter1_source_fidelity")
    return q
